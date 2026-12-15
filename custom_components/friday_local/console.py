"""Server-scoped personal controls and an independently authorized policy preview."""

from copy import copy
from hashlib import sha256
from secrets import token_urlsafe
from time import monotonic, time

import probatio as vol
from homeassistant.components import websocket_api as ws
from homeassistant.core import Context
from homeassistant.helpers import entity_registry as er

from . import correlation, habits, memory, people, policy, relations
from .access import check_actor, identify, permitted
from .const import DOMAIN
from .delivery import authorized_scope, job_rights
from .durations import countdown_seconds
from .intents import search_items
from .model import Rejected
from .personality import STYLE_KEYS

FILTERS = (
    "blocked_users",
    "blocked_groups",
    "blocked_devices",
    "blocked_entities",
    "blocked_domains",
    "read_only",
    "no_control",
    "blocked_functions",
)
FLAGS = ("everyday", "wide_read", "household_read", "adopt_existing", "research_enabled")
FUNCTIONS = (
    "on",
    "off",
    "brightness",
    "color",
    "kelvin",
    "effect",
    "speed",
    "preset",
    "oscillate",
    "volume",
    "step",
    "play",
    "pause",
    "mute",
    "source",
    "next",
    "previous",
)


def _view(rt):
    return (
        f"{rt.settings_epoch}-{rt.rights_revision}-{rt.catalog.selection_version}"
        f"-{rt.db.revision}-{rt.settings_revision}"
    )


def version(rt):
    return f"{_view(rt)}-{rt.journal.data['revision']}"


def _save_style(rt, user, msg):
    """Persist the complete, global presentation settings. No model or policy changes."""
    changes = msg.get("changes")
    if (
        not user.is_admin
        or not user.is_active
        or not isinstance(changes, dict)
        or changes.keys() != set(STYLE_KEYS)
        or type(changes["formal"]) is not bool
        or any(
            type(changes[k]) is not int or changes[k] not in range(0, 101, 5)
            for k in ("humor", "length", "formality", "initiative")
        )
        or any(
            not isinstance(changes[k], str)
            or len(changes[k]) > 30
            or (changes[k] and not changes[k].isprintable())
            for k in ("profile_name", "honorific")
        )
    ):
        raise Rejected("denied")
    if rt.closed or rt.entry.runtime_data is not rt or msg.get("revision") != version(rt):
        raise Rejected("conflict")
    # Keep check, merge and HA's synchronous config entry update in one event loop turn.
    options = {**rt.entry.options, **changes}
    if options != rt.entry.options:
        if not rt.hass.config_entries.async_update_entry(rt.entry, options=options):
            raise Rejected("conflict")
        rt.settings.update(changes)
        rt.settings_revision += 1
    return {"saved": True, "version": version(rt)}


def editable(rt):
    return {k: rt.settings.get(k, False if k in FLAGS else []) for k in FLAGS + FILTERS}


def reminder_rows(rt, actor):
    result = []
    for key, j in rt.db.jobs.items():
        if j["owner"] != actor.key:
            continue
        try:
            scope = authorized_scope(rt, actor, j["kind"])
        except Rejected:
            continue
        if scope != j.get("scope", "owner"):
            continue
        result.append(
            dict(
                id=key,
                kind=j["kind"],
                name=j["name"],
                status=j["status"],
                due=j.get("due"),
                remaining=countdown_seconds(rt.scheduler.remaining(key, j))
                if j["status"] in {"active", "paused"}
                else None,
                destination=j.get("delivery_via", "unknown")
                if "ended" in j
                else "local"
                if j.get("local_only")
                else "speaker"
                if j.get("voice")
                else "private",
                origin="speaker" if j["origin"].startswith("sat:") else "assist",
                reason=j.get("delivery_reason", ""),
                overdue=bool("ended" in j and j.get("due") and j["ended"] - j["due"] > 60),
            )
        )
    for key, j in rt.planner.tasks.items():
        if j["owner"] != actor.key:
            continue
        item = rt.catalog.live(j["entity"])
        if item and item.identity == j["identity"] and permitted(rt, actor, item, 1):
            result.append(
                dict(
                    id=key,
                    kind="plan",
                    name=item.name,
                    status=j["status"],
                    due=j["due"],
                    action=j["action"],
                )
            )
    for key, j in rt.journal.data["receipts"].items():
        if actor.key == j["owner"] and j["ended"] > time() - 604800:
            result.append(dict(id=key, kind=j["kind"], name="", status=j["status"], due=j["ended"]))
    return result


async def dashboard(rt, actor, user):
    if user.is_admin:
        # A queued startup refresh can invalidate the first two edits even
        # when the user made no intervening change. Wait only on the read.
        await rt.catalog.wait_for_snapshot()
        if rt.closed or rt.catalog.closed:
            raise Rejected("offline")
    accounts = await rt.hass.auth.async_get_users() if user.is_admin else []
    await check_actor(rt, actor)
    devices, issues = (
        people.inspect_devices(
            rt, actor.key, user, accounts={u.id for u in accounts} if user.is_admin else None
        )
        if rt.settings.get("everyday")
        else ([], [])
    )
    out = {
        "name": user.name,
        "admin": user.is_admin,
        "owner": actor.owner,
        "version": version(rt),
        "facts": [
            {
                "id": r["id"],
                "type": r["type"],
                "text": memory.visible(rt, actor, r),
                "modified": r["modified"],
            }
            for r in memory.rows(rt, actor, True)
        ],
        "jobs": reminder_rows(rt, actor),
        "job_rights": job_rights(rt, actor),
        "settings": {k: memory.enabled(rt, actor, k) for k in ("memory_write", "memory_read")},
        "profiles": [],
        "automatic": bool(rt.settings.get("everyday")),
        "adopted": bool(rt.settings.get("adopt_existing")),
        "habit_settings": {
            "policy": rt.settings.get("analysis_scopes", []),
            "personal": sorted(habits.scopes(rt, actor.key)),
            "opt_in": bool(habits.own(rt, actor.key).get("habits_opt_in")),
            "excluded": habits.own(rt, actor.key).get("habit_exclusions", []),
            "categories": rt.settings.get("habit_categories", []),
            "rows": habits.visible(rt, actor),
            "can_forget": bool(habits.own(rt, actor.key).get("habits")),
        },
        "device_issues": issues,
        "devices": people.cards(rt, actor, devices),
    }
    if actor.owner:
        reason, suggestion = rt.presence.guidance()
        out["presence_help"] = {"reason": reason, "sources": list(suggestion)}
    if user.is_admin:
        accounts = [u for u in accounts if u.is_active and not u.system_generated]
        out.update(
            device_approvals=await people.approvals(rt, accounts),
            policy=editable(rt),
            maintenance=dict(rt.maintenance.status(), owner=user.is_owner),
            groups={g.id: g.name or g.id for u in accounts for g in u.groups},
            users={u.id: u.name or u.id for u in accounts},
            functions=FUNCTIONS,
            relations=relations.administrative_rows(rt),
            power_wait_seconds=rt.settings["power_wait_seconds"],
            model_mode=rt.settings["auto_model"],
            entry_id=rt.entry.entry_id,
        )
    return out


def level(view, actor, item):
    return 2 if permitted(view, actor, item, 2) else 1 if permitted(view, actor, item, 1) else 0


async def impact(rt, user, draft, cutoff, *, prepared=None):
    """Use the same grant and HA checks as a conversation without mutating live permissions."""
    actor = await identify(rt, Context(user_id=user.id), None, None)
    projected = copy(rt)
    projected.settings = {**rt.settings, **draft}
    projected.automatic = {} if prepared is None else prepared
    if rt.closed or rt.catalog.over_limit:
        raise Rejected("index_limit")
    counts = dict.fromkeys(
        (
            "added",
            "controls",
            "removed",
            "unchanged",
            "denied",
            "protected",
            "ambiguous",
            "readable",
            "controllable",
            "existing",
            "recent",
            "locked",
            "review",
        ),
        0,
    )
    registry = er.async_get(rt.hass)
    digest = sha256()
    rows = []
    async for item in search_items(rt.catalog.items.values()):
        eid = item.entity_id
        row = registry.async_get(eid)
        if not row:
            raise Rejected("conflict")
        saved = rt.db.grants.get(eid)
        auto = policy.derive(projected.settings, item, row, saved is not None)
        old = bool(cutoff and row.created_at.timestamp() <= cutoff)
        if (
            old
            and not saved
            and draft["everyday"]
            and policy.eligible(item, draft["wide_read"], draft["adopt_existing"], row)
        ):
            counts["ambiguous"] += 1
        if auto:
            projected.automatic[eid] = auto
        before = level(rt, actor, item)
        after = level(projected, actor, item)
        protected = item.restricted or item.excluded
        denied = bool(saved and (saved.rule == "read_only" or saved.block_bulk))
        locked = bool(
            denied
            or eid in draft["blocked_entities"]
            or item.domain in draft["blocked_domains"]
            or item.device_id in draft["blocked_devices"]
            or item.domain in draft["no_control"]
        )
        review = bool(
            (saved and saved.identity != item.identity)
            or (
                item.physical
                and not protected
                and not locked
                and after < 2
                and (item.domain == "switch" or auto and auto.level == 2)
            )
        )
        flags = {
            "added": after and not before,
            "controls": after == 2 and before != 2,
            "removed": before > after,
            "unchanged": before == after,
            "denied": denied,
            "protected": protected,
            "readable": after >= 1,
            "controllable": after == 2,
            "existing": auto and (old or not cutoff),
            "recent": auto and cutoff and not old,
            "locked": locked,
            "review": review,
        }
        tags = [key for key, active in flags.items() if active]
        for tag in tags:
            counts[tag] += 1
        rows.append((eid, before, after, tags))
        digest.update(repr((eid, item.identity, item.exposed, before, after, tags)).encode())
    return {**counts, "items": rows}, digest.digest()


async def prepare(rt, user, changes):
    old = editable(rt)
    if not changes or changes.keys() - old.keys():
        raise Rejected("denied")
    for k, v in changes.items():
        if k in FLAGS:
            if type(v) is not bool:
                raise Rejected("denied")
        elif (
            not isinstance(v, list)
            or len(v) > 10000
            or any(not isinstance(x, str) or not x or len(x) > 255 for x in v)
        ):
            raise Rejected("denied")
    if "household_read" in changes and (not user.is_owner or user.id != rt.entry.data["owner"]):
        raise Rejected("denied")
    draft = {**old, **changes}
    if not draft["everyday"]:
        draft["wide_read"] = False
    if user.id in draft["blocked_users"] or any(g.id in draft["blocked_groups"] for g in user.groups):
        raise Rejected("denied")
    revision = version(rt)
    cutoff = rt.settings.get("legacy_before", 0)
    if "policy_version" not in rt.entry.data and "policy_version" not in rt.entry.options:
        cutoff = time()
    adopt = draft["adopt_existing"] and draft["everyday"]
    draft.update(
        policy_version=2 if adopt else int(rt.settings.get("policy_version", 1)),
        legacy_before=0 if adopt else cutoff,
    )
    counts, fingerprint = await impact(rt, user, draft, cutoff)
    if revision != version(rt):
        raise Rejected("conflict")
    token = token_urlsafe(24)
    rt.consent = (user.id, revision, monotonic() + 60, token, draft, cutoff, fingerprint)
    return {**counts, "token": token, "policy": draft}


async def apply(rt, user, token):
    async with rt.db.lock:
        preview = rt.consent
        if (
            not preview
            or preview[0] != user.id
            or not user.is_admin
            or preview[1] != version(rt)
            or monotonic() >= preview[2]
            or token != preview[3]
            or rt.closed
        ):
            raise Rejected("conflict")
        rt.consent = None
        draft = preview[4]
        prepared = {}
        _, fingerprint = await impact(rt, user, draft, preview[5], prepared=prepared)
        if (
            fingerprint != preview[6]
            or preview[1] != version(rt)
            or not user.is_admin
            or not user.is_active
            or rt.closed
            or monotonic() >= preview[2]
        ):
            raise Rejected("conflict")
        rt.hass.config_entries.async_update_entry(rt.entry, options={**rt.entry.options, **draft})
        rt.settings.update(draft)
        rt.rights_revision += 1
        rt.plans.clear()
        # The second, current preview was computed in slices under the database
        # lock. Its fingerprint and every revision were rechecked above.
        rt.automatic = prepared
        for sess in rt.dialogs.sessions.values():
            sess.reset()
        rt.changed()
    await rt.planner.review()


async def execute(rt, user, context, msg):
    if not user.is_active or user.system_generated or not context.user_id or context.user_id != user.id:
        raise Rejected("denied")
    actor = await identify(rt, context, None, None)
    if not (actor.owner or actor.personal):
        raise Rejected("denied")
    await check_actor(rt, actor)
    op = msg.get("op", "get")
    key = msg.get("key", "")
    if op == "get":
        return await dashboard(rt, actor, user)
    if op.startswith("maintenance_"):
        if msg.get("revision") != version(rt):
            raise Rejected("conflict")
        return await rt.maintenance.command(user, op, key, msg.get("changes", {}))
    if op == "relation_evidence":
        return await correlation.investigate(rt, actor, msg.get("changes", {}))
    if op == "analysis":
        await habits.configure(rt, actor, msg.get("changes", {}), msg.get("revision"))
        return {"saved": True}
    if op == "style_save":
        return _save_style(rt, user, msg)
    if op in {"habit_policy", "power_wait"}:
        # Validate privilege and input first. Only an authorized editor should
        # learn that their snapshot has gone stale. Never retry a write.
        changes = msg.get("changes", {})
        if not user.is_admin or not isinstance(changes, dict):
            raise Rejected("denied")
        if op == "habit_policy":
            categories = changes.get("categories")
            if not isinstance(categories, list) or any(c not in habits.CATEGORIES for c in categories):
                raise Rejected("denied")
            setting, value = "habit_categories", list(dict.fromkeys(categories))
        else:
            delay = changes.get("seconds")
            if type(delay) is not int or not 5 <= delay <= 30:
                raise Rejected("denied")
            setting, value = "power_wait_seconds", delay
        if msg.get("revision") != version(rt):
            raise Rejected("conflict")
        rt.hass.config_entries.async_update_entry(rt.entry, options={**rt.entry.options, setting: value})
        rt.settings[setting] = value
        if op == "habit_policy":
            rt.rights_revision += 1
        else:
            # Invalidate outstanding views without clearing unrelated dialog
            # context or treating a timeout preference as an ACL change.
            rt.settings_revision += 1
        return {"saved": True, "version": version(rt)}
    if op in {"relation_preview", "relation_commit"}:
        return await relations.edit(rt, actor, op, msg.get("changes", {}), key, msg.get("revision"))
    if op in ("preview", "commit"):
        if not user.is_admin:
            raise Rejected("denied")
        if op == "commit":
            await apply(rt, user, key)
            return {"saved": True}
        if msg.get("revision") != version(rt):
            raise Rejected("conflict")
        return await prepare(rt, user, msg.get("changes", {}))
    if msg.get("revision") != version(rt):
        raise Rejected("conflict")
    if op == "bind_device":
        await people.bind(rt, actor, key, msg.get("changes", {}), msg["revision"])
    elif op == "personal_device":
        if not rt.settings.get("everyday"):
            raise Rejected("denied")
        await people.choose(rt, actor, key, msg.get("changes", {}), msg["revision"])
    elif op in {"habit_options", "forget_habits"}:
        from datetime import date

        async with rt.journal.lock:
            if msg["revision"] != version(rt):
                raise Rejected("conflict")
            prefs = rt.journal.data["prefs"]
            p = habits.own(rt, actor.key)
            if op == "forget_habits":
                update = {"habits": {}}
            else:
                changes = msg.get("changes", {})
                excluded = changes.get("excluded")
                if (
                    type(changes.get("opt_in")) is not bool
                    or not isinstance(excluded, list)
                    or len(excluded) > 30
                ):
                    raise Rejected("denied")
                try:
                    excluded = [date.fromisoformat(x).isoformat() for x in excluded]
                except (TypeError, ValueError) as exc:
                    raise Rejected("denied") from exc
                update = {"habits_opt_in": changes["opt_in"], "habit_exclusions": excluded}
            await rt.journal.save(prefs={**prefs, actor.key: {**p, "owner": actor.key, **update}})
        habits.clear_pending(rt, actor.key)
    elif op == "preferences":
        values = msg.get("changes", {})
        if (
            not values
            or values.keys() - {"memory_read", "memory_write"}
            or not all(type(v) is bool for v in values.values())
        ):
            raise Rejected("denied")
        async with rt.journal.lock:
            if msg["revision"] != version(rt):
                raise Rejected("conflict")
            # A concurrent change outside this locked journal must still invalidate
            # any other drafts in the same browser.
            view = _view(rt)
            prefs = rt.journal.data["prefs"]
            await rt.journal.save(
                prefs={**prefs, actor.key: {**prefs.get(actor.key, {}), "owner": actor.key, **values}}
            )
            for k, session in rt.dialogs.sessions.items():
                if k[0] == actor.key:
                    session.reset()
            return {"saved": True, "version": f"{view}-{rt.journal.data['revision']}"}
    elif op in {"forget", "edit"}:
        row = rt.journal.data["facts"].get(key)
        if not row or row["owner"] != actor.key:
            raise Rejected("denied")
        item = rt.catalog.live(row["entity"]) if row.get("entity") else None
        if op == "edit" and (row["type"] == "short" or item and row["identity"] != item.identity):
            raise Rejected("denied")
        await memory.mutate(
            rt,
            actor,
            "delete" if op == "forget" else row["type"],
            msg.get("value", ""),
            key,
            item,
            rt.journal.data["revision"],
        )
    elif op == "cancel_plan":
        await rt.planner.cancel(key, "cancelled", actor)
    elif op in {"pause", "resume", "delete"}:
        async with rt.db.lock:
            j = rt.db.jobs.get(key)
            if (
                not j
                or j["owner"] != actor.key
                or j["status"] not in {"active", "paused", "arrival"}
                or authorized_scope(rt, actor, j["kind"]) != j.get("scope", "owner")
            ):
                raise Rejected("denied")
            if msg["revision"] != version(rt):
                raise Rejected("conflict")
            await rt.scheduler._operation(key, j, op, None, rt.messages("de"), None, actor=actor)
    else:
        raise Rejected("unsupported")
    return {"saved": True}


@ws.websocket_command(
    {
        vol.Required("type"): DOMAIN + "/personal",
        vol.Optional("op"): str,
        vol.Optional("revision"): str,
        vol.Optional("changes"): dict,
        vol.Optional("key"): str,
        vol.Optional("value"): str,
    }
)
@ws.async_response
async def ws_personal(hass, conn, msg):
    from .admin import active

    try:
        result = await execute(active(hass), conn.user, conn.context(msg), msg)
        conn.send_result(msg["id"], result)
    except Rejected as exc:
        conn.send_error(msg["id"], exc.key, exc.key)
