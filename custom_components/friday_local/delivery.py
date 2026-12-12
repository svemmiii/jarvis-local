"""One authorized delivery attempt per due job, scoped to its original destinations."""

from __future__ import annotations

import asyncio
import hashlib
import re
from time import time

from homeassistant.auth.permissions.const import POLICY_CONTROL, POLICY_READ
from homeassistant.components.assist_satellite.const import AssistSatelliteEntityFeature
from homeassistant.core import Context
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er

from .bindings import bound as bound_item
from .bindings import satellites
from .model import Rejected
from .policy import own_notify
from .profiles import enabled, owner_enabled, personal


def private_target(rt, uid=None):
    settings = personal(rt.settings, uid) if uid else rt.settings
    target = settings.get("private_notify", "")
    if target and rt.settings.get("everyday") and rt.settings.get("adopt_existing"):
        from homeassistant.util import slugify

        from .people import registrations

        accounts = rt.hass.config_entries.async_entries("mobile_app")
        matches = [
            e for e in accounts if "mobile_app_" + slugify(e.data.get("device_name") or "") == target
        ]
        devices = registrations(rt, uid or rt.entry.data["owner"])
        if len(matches) != 1 or not any(d["entry"].entry_id == matches[0].entry_id for d in devices):
            return None
    if not target and rt.settings.get("everyday"):
        return own_notify(rt, uid or rt.entry.data["owner"])
    return (
        target
        if re.fullmatch(r"mobile_app_[a-z0-9_]+", target) and rt.hass.services.has_service("notify", target)
        else None
    )


def _speaker(rt, eid=None):
    """The configured output permission is separate from rights to read satellite state."""
    eid = eid or rt.settings.get("satellite")
    ref = satellites(rt.settings).get(eid, {})
    if not eid or not eid.startswith("assist_satellite.") or rt.db.writing_grants or rt.catalog.over_limit:
        return None
    item = rt.catalog.live(eid)
    registry = er.async_get(rt.hass).async_get(eid)
    if (
        not registry
        or not registry.device_id
        or registry.device_id != ref.get("device")
        or not item
        or item.identity != ref.get("identity")
    ):
        return None
    grant = rt.db.grants.get(eid)
    if item.excluded or not grant or not grant.level or grant.identity != item.identity:
        return None
    return item


def _subject_ok(user, eid):
    return (
        user
        and user.is_active
        and user.permissions.check_entity(eid, POLICY_READ)
        and user.permissions.check_entity(eid, POLICY_CONTROL)
    )


LEVELS = (5, 10, 15, 20)


def _player(rt, users, sid=None):
    if sid and sid != rt.settings.get("satellite"):
        ref = rt.settings.get("extra_player_pins", {}).get(sid)
        item = bound_item(rt, ref, "media_player")
        if not item:
            return None
        eid, ident, device = (
            item.entity_id,
            item.identity,
            satellites(rt.settings).get(sid, {}).get("device"),
        )
    else:
        eid = rt.settings.get("quiet_player", "")
        ident = rt.settings.get("quiet_player_identity")
        device = rt.settings.get("satellite_device_id")
    if not eid.startswith("media_player."):
        return None
    item = rt.catalog.live(eid)
    entry = er.async_get(rt.hass).async_get(eid)
    g = rt.db.grants.get(eid)
    if (
        item
        and not item.excluded
        and item.identity == ident
        and g
        and g.level
        and g.identity == item.identity
        and entry
        and entry.device_id
        and entry.device_id == device
        and all(u.is_active and u.permissions.check_entity(eid, POLICY_READ) for u in users)
    ):
        return item
    return None


def _output_idle(rt, user, sid=None):
    """An unobserved, muted, or busy associated media player prevents announcements."""
    sid = sid or rt.settings.get("satellite")
    device = satellites(rt.settings).get(sid, {}).get("device")
    configured = (
        rt.settings.get("quiet_player", "")
        if sid == rt.settings.get("satellite")
        else rt.settings.get("extra_player_pins", {}).get(sid)
    )
    registered = {
        e.entity_id
        for e in er.async_entries_for_device(er.async_get(rt.hass), device)
        if e.domain == "media_player" and not e.disabled_by
    }
    if not registered and not configured:
        return True
    player = _player(rt, (user,), sid)
    if not player or registered != {player.entity_id}:
        return False
    state = rt.hass.states.get(player.entity_id)
    return bool(state and state.state in {"idle", "off"} and not state.attributes.get("is_volume_muted"))


def authorized_scope(rt, actor, kind):
    if actor.personal:
        if (
            not actor.users
            or not actor.users[0].is_active
            or actor.users[0].id != actor.key
            or actor.users[0].system_generated
        ):
            raise Rejected("job_revoked")
        if enabled(rt.settings, actor.key, kind):
            return "personal"
        pref = personal(rt.settings, actor.key)
        raise Rejected("job_revoked" if pref.get(kind + "_revoked") else "job_" + kind + "_disabled")
    if not actor.users:
        uid = actor.context.user_id
        if uid and (
            personal(rt.settings, uid).get("revoked")
            or any(job["owner"] == uid for job in rt.db.jobs.values())
        ):
            raise Rejected("job_revoked")
        raise Rejected("job_unidentified")
    if (
        actor.owner
        and owner_enabled(rt.settings, kind)
        and actor.users
        and actor.users[0].is_owner
        and actor.users[0].id == actor.key == rt.entry.data["owner"]
        and all(u.is_active for u in actor.users)
    ):
        return "owner"
    sat = actor.key.removeprefix("sat:")
    if (
        kind == "timer"
        and actor.shared
        and rt.settings.get("shared_timers")
        and sat
        and actor.key == "sat:" + sat
        and actor.channel == actor.key
        and actor.users
        and actor.users[0].id == rt.settings.get("guest_user")
        and not actor.users[0].is_admin
        and not actor.users[0].system_generated
        and all(_subject_ok(u, sat) for u in actor.users)
        and _speaker(rt, sat)
    ):
        return "satellite"
    if actor.owner:
        raise Rejected("job_" + kind + "_disabled")
    raise Rejected("jobs_disabled")


def job_rights(rt, actor):
    result = {}
    for kind in ("timer", "reminder"):
        try:
            scope = authorized_scope(rt, actor, kind)
        except Rejected:
            result[kind] = result[kind + "_delivery"] = False
        else:
            result[kind] = True
            try:
                destinations(rt, actor, scope, kind)
                result[kind + "_delivery"] = True
            except Rejected:
                result[kind + "_delivery"] = False
    return result


def room_group(rt):
    refs = satellites(rt.settings)
    if not rt.settings.get("room_timers") or len(refs) < 2:
        return ""
    identities = [rt.settings.get("guest_user", ""), *(ref["identity"] for _, ref in sorted(refs.items()))]
    return hashlib.sha256("\0".join(identities).encode()).hexdigest()


def destinations(rt, actor, scope, kind):
    if scope == "personal":
        phone = private_target(rt, actor.key)
        if not phone:
            raise Rejected("job_no_destination")
        return {"scope": scope, "service_user": actor.key, "destination": phone}
    item = _speaker(rt, actor.key.removeprefix("sat:") if scope == "satellite" else None)
    if item and not all(_subject_ok(u, item.entity_id) for u in actor.users):
        item = None
    permitted = bool(
        rt.settings.get("voice_delivery") and (kind == "timer" or rt.settings.get("private_voice"))
    )
    phone = private_target(rt)
    if scope == "satellite" and not item:
        raise Rejected("jobs_disabled")
    if not phone and not (item and permitted):
        raise Rejected("no_notify")
    player = _player(rt, actor.users, item.entity_id) if permitted and item and kind == "timer" else None
    level = rt.settings.get("quiet_timer_level", 0)
    if player and level in LEVELS:
        level = int(level)
    else:
        player = None
        level = 0
    return {
        "scope": scope,
        **({"local_interaction": True} if scope == "satellite" and actor.local_voice else {}),
        **({"room_group": group} if scope == "satellite" and (group := room_group(rt)) else {}),
        "service_user": actor.users[0].id,
        "destination": phone or "",
        "speaker": item.entity_id if item and (permitted or scope == "satellite") else "",
        "speaker_identity": item.identity if item and (permitted or scope == "satellite") else "",
        "private_voice": bool(item and kind == "reminder" and permitted),
        "voice": bool(item and permitted),
        "quiet_level": level,
        "quiet_player": player.entity_id if player else "",
        "quiet_identity": player.identity if player else "",
        "area": item.area if item else "",
    }


async def deliver(rt, key, job):
    """Only fall back before dispatch; even a timeout can follow successful playback."""
    if job.get("local_only"):
        return "undelivered"
    shared = job.get("scope") == "satellite"
    private = job.get("scope") == "personal"
    user = await rt.hass.auth.async_get_user(job.get("service_user", job["owner"]))
    if (
        rt.closed
        or not user
        or not user.is_active
        or user.id in rt.settings.get("blocked_users", ())
        or any(g.id in rt.settings.get("blocked_groups", ()) for g in user.groups)
    ):
        return "undelivered"
    if shared:
        if not (
            rt.settings.get("shared_timers")
            and job["kind"] == "timer"
            and not user.is_admin
            and not user.system_generated
            and user.id == rt.settings.get("guest_user")
            and job["owner"] == "sat:" + job.get("speaker", "")
        ):
            return "undelivered"
    elif private:
        if (
            user.system_generated
            or user.id != job["owner"]
            or user.id == rt.entry.data["owner"]
            or not enabled(rt.settings, user.id, job["kind"])
        ):
            return "undelivered"
    elif (
        not owner_enabled(rt.settings, job["kind"])
        or not user.is_owner
        or job["owner"] != rt.entry.data["owner"]
        or user.id != job["owner"]
    ):
        return "undelivered"

    item = _speaker(rt, job.get("speaker")) if job.get("speaker") else None
    bound = bool(
        item
        and item.entity_id == job.get("speaker")
        and item.identity == job.get("speaker_identity")
        and _subject_ok(user, item.entity_id)
    )
    if shared and not bound:
        return "undelivered"
    allowed_audio = bool(
        bound
        and not private
        and job.get("voice", False)
        and rt.settings.get("voice_delivery")
        and (job["kind"] == "timer" or (rt.settings.get("private_voice") and job.get("private_voice")))
    )
    phone = private_target(rt, user.id) if private else private_target(rt)
    if not phone or phone != job.get("destination"):
        phone = None
    msg = rt.messages(job["language"])
    body = msg.say(
        "overdue" if time() - job["due"] > 60 else "due", name="Timer" if shared else job["name"]
    )
    context = Context(user_id=user.id)
    if allowed_audio:
        rt.presence.update()
        state = rt.hass.states.get(item.entity_id)
        features = state.attributes.get("supported_features") if state else None
        presence = rt.presence.state
        recent_origin = (
            shared
            and job.get("local_interaction")
            and job.get("origin") == job["owner"]
            and 0 <= time() - job.get("created", 0) <= 1800
        )
        timer_here = job["kind"] == "timer" and (
            presence == "probably_present"
            or presence == "unknown"
            and rt.presence.reason == "no_evidence"
            and recent_origin
        )
        audio = (
            state
            and state.state == "idle"
            and isinstance(features, int)
            and not isinstance(features, bool)
            and features & AssistSatelliteEntityFeature.ANNOUNCE
            and rt.hass.services.has_service("assist_satellite", "announce")
            and (presence == "present" or timer_here)
            and _output_idle(rt, user, item.entity_id)
        )
        data = None
        # A local user started this timer. Without a configured sleep source or quiet
        # window, a generic alert can be played even if the owner's rest is unknown.
        no_rest_policy = not any(g.role in {"sleep", "dnd"} for g in rt.db.grants.values()) and not (
            rt.settings.get("quiet_start") or rt.settings.get("quiet_end")
        )
        if audio and (
            rt.presence.rest == "awake"
            or rt.presence.rest == "unknown"
            and recent_origin
            and no_rest_policy
        ):
            spoken = (
                msg.say("overdue" if time() - job["due"] > 60 else "due", name="Timer")
                if timer_here
                else body
            )
            data = {"entity_id": item.entity_id, "message": spoken, "preannounce": False}
        elif audio and rt.presence.rest in {"quiet", "asleep"} and job["kind"] == "timer":
            player = _player(rt, (user,), item.entity_id)
            configured = rt.settings.get("quiet_timer_level", 0)
            pinned = job.get("quiet_level", 0)
            if (
                player
                and player.entity_id == job.get("quiet_player")
                and player.identity == job.get("quiet_identity")
                and configured in LEVELS
                and pinned in LEVELS
            ):
                level = int(min(configured, pinned))
                # Constant generic speech avoids private labels. PCM peak is capped in
                # the shipped WAV; the user's own output volume remains untouched.
                data = {
                    "entity_id": item.entity_id,
                    "media_id": f"/friday_local_assets/timers/{job['language']}-{level}.wav",
                    "preannounce": False,
                }
        if data:
            try:
                async with asyncio.timeout(8):
                    await rt.hass.services.async_call(
                        "assist_satellite",
                        "announce",
                        data,
                        blocking=True,
                        context=context,
                    )
                return "submitted"
            except TimeoutError, HomeAssistantError:
                return "uncertain"
    if not phone:
        return "undelivered"
    try:
        async with asyncio.timeout(3):
            await rt.hass.services.async_call(
                "notify",
                phone,
                {"title": "FRIDAY Local", "message": body, "data": {"tag": "friday-" + key}},
                blocking=True,
                context=context,
            )
        return "submitted"
    except TimeoutError, HomeAssistantError:
        return "uncertain"
