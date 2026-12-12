"""Recheck explicit rights, registry identity and live HA policies before I/O."""

from dataclasses import dataclass

from homeassistant.auth.permissions.const import POLICY_CONTROL, POLICY_READ
from homeassistant.core import Context
from homeassistant.helpers import entity_registry as er

from . import equipment, policy
from .bindings import satellites
from .intents import search_items
from .metadata import BINARY, NUMERIC, supports_sensor_role
from .model import Grant, Item, Rejected
from .profiles import member

PURPOSES = {
    "light": ("lighting",),
    "media_player": ("media",),
    "remote": ("remote",),
    "fan": ("comfort_fan",),
    "switch": ("lighting", "comfort_fan", "decoration"),
}


def allows_purpose(item, purpose):
    return item.physical and (purpose or ("lighting" if item.domain == "light" else "")) in PURPOSES.get(
        item.domain, ()
    )


@dataclass(slots=True)
class Actor:
    key: str
    users: tuple
    owner: bool
    shared: bool
    context: Context
    channel: str
    local_voice: bool = False
    personal: bool = False


def profile_level(settings, uid):
    if (
        policy.general(settings, uid)
        and uid not in settings.get("profile_readers", ())
        and not settings.get("profiles", {}).get(uid, {}).get("jobs_only")
    ):
        return 2
    if uid == settings.get("guest_user") or uid not in settings.get("profile_readers", ()):
        return 0
    return 2 if uid in settings.get("profile_controllers", ()) else 1


async def identify(rt, context: Context, device_id: str | None, satellite_id: str | None) -> Actor:
    auth = rt.hass.auth
    user = await auth.async_get_user(context.user_id) if context.user_id else None
    if context.user_id and (not user or not user.is_active or policy.blocked(rt.settings, user)):
        raise Rejected("denied")
    registry = er.async_get(rt.hass)
    refs = satellites(rt.settings)
    matches_by_device = [eid for eid, ref in refs.items() if device_id and ref["device"] == device_id]
    bound = satellite_id or (matches_by_device[0] if len(matches_by_device) == 1 else "")
    ref = refs.get(bound, {})
    registered = registry.async_get(bound) if bound else None
    other_satellite = bool(
        device_id
        and any(
            entry.domain == "assist_satellite"
            for entry in er.async_entries_for_device(registry, device_id, include_disabled_entities=True)
        )
    )
    matches_device = bool(registered and registered.device_id and registered.device_id == device_id)
    if satellite_id or matches_device or other_satellite or (user and user.system_generated):
        key = satellite_id or device_id or "unknown"
        matches = registered and (satellite_id == bound or not satellite_id and matches_device)
        binding = rt.catalog.live(bound) if matches else None
        verified = bool(
            binding
            and not binding.excluded
            and binding.domain == "assist_satellite"
            and binding.identity == ref.get("identity")
            and registered.device_id
            and registered.device_id == ref.get("device")
        )
        if (
            verified
            and (matches_device or user and user.id == rt.settings["guest_user"] and not device_id)
            and rt.settings["guest_user"]
        ):
            guest = await auth.async_get_user(rt.settings["guest_user"])
            # Authenticated clients can supply device metadata in conversation.process.
            # Only the delegated HA account, or an internal HA-origin turn without
            # a user, may enter this shared profile. A system account can only use
            # the explicit device grant in intersection with its own HA permissions.
            authorized_origin = (
                user is None or user.id == rt.settings["guest_user"] or user.system_generated
            )
            if (
                authorized_origin
                and guest
                and guest.is_active
                and not guest.system_generated
                and not guest.is_admin
            ):
                subjects = (guest, user) if user and user.id != guest.id else (guest,)
                scoped = Context(user_id=guest.id, parent_id=context.id)
                return Actor(
                    "sat:" + bound,
                    subjects,
                    False,
                    True,
                    scoped,
                    "sat:" + bound,
                    bool(matches_device and (user is None or user.system_generated)),
                )
        return Actor("guest:" + key, (), False, False, context, "sat:" + key)
    if user and user.id == rt.entry.data["owner"] and user.is_owner and not user.system_generated:
        return Actor(user.id, (user,), True, False, context, "assist:" + (device_id or "text"))
    if user and member(rt.settings, user.id):
        return Actor(
            user.id, (user,), False, False, context, "assist:" + (device_id or "text"), personal=True
        )
    return Actor(
        user.id if user else "anonymous",
        (),
        False,
        False,
        context,
        "assist:" + (device_id or "text"),
    )


async def check_actor(rt, actor):
    """Catch HA account deletion or profile reassignment during multi-device dispatch."""
    if not actor.users:
        raise Rejected("denied")
    for previous in actor.users:
        current = await rt.hass.auth.async_get_user(previous.id)
        if (
            current is None
            or not current.is_active
            or current is not previous
            or policy.blocked(rt.settings, previous)
        ):
            raise Rejected("denied")
    if actor.owner and (not actor.users[0].is_owner or actor.key != rt.entry.data["owner"]):
        raise Rejected("denied")
    if actor.personal and not member(rt.settings, actor.key):
        raise Rejected("denied")
    if actor.shared:
        satellite = actor.key.removeprefix("sat:")
        ref = satellites(rt.settings).get(satellite, {})
        bound = rt.catalog.live(satellite) if satellite else None
        if (
            not bound
            or bound.excluded
            or bound.identity != ref.get("identity")
            or (
                actor.key != "sat:" + satellite
                or actor.users[0].is_admin
                or actor.users[0].id != rt.settings["guest_user"]
            )
        ):
            raise Rejected("denied")


async def checked_search(rt, actor, search):
    """Revalidate a completed search before any entity names or descriptors leave the router."""
    version, grants = rt.catalog.selection_version, rt.db.grants
    policy_version = getattr(rt, "rights_revision", 0)
    result = await search
    if actor.users:
        await check_actor(rt, actor)
    rt.check_request()
    if (
        rt.catalog.selection_version != version
        or rt.db.grants is not grants
        or rt.db.writing_grants
        or policy_version != getattr(rt, "rights_revision", 0)
    ):
        raise Rejected("targets_changed")
    return result


def permitted(rt, actor: Actor, item: Item, level: int, *, fresh=False) -> bool:
    if level not in (1, 2) or rt.closed or rt.catalog.over_limit or rt.db.writing_grants or not actor.users:
        return False
    if fresh:
        current = rt.catalog.live(item.entity_id)
        if not current or current != item:
            return False
    g = policy.effective(rt, item)
    if (
        not g
        or g.identity != item.identity
        or item.excluded
        or g.role
        and not valid_role(item, g.role)
        or not policy.allows(rt, actor, item, level, g)
    ):
        return False
    if actor.owner:
        effective = g.level
    elif actor.shared:
        effective = min(g.level, g.shared)
    elif actor.personal and (
        not item.restricted
        or rt.settings.get("adopt_existing")
        and policy.people.role(item, er.async_get(rt.hass).async_get(item.entity_id))
    ):
        effective = min(g.level, profile_level(rt.settings, actor.key))
    else:
        effective = 0
    if (
        effective < level
        or level == 2
        and not allows_purpose(item, g.purpose)
        or actor.shared
        and item.restricted
    ):
        return False
    return all(
        u.is_active
        and (not actor.shared or not actor.users[0].is_admin)
        and u.permissions.check_entity(item.entity_id, POLICY_READ)
        and (level < 2 or u.permissions.check_entity(item.entity_id, POLICY_CONTROL))
        for u in actor.users
    )


def require(rt, actor, item, level=1):
    if check := getattr(rt, "check_request", None):
        check()
    if not permitted(rt, actor, item, level, fresh=True):
        raise Rejected("denied")


async def candidates(rt, actor, level=1):
    if rt.catalog.over_limit:
        raise Rejected("index_limit")
    grants = policy.all_grants(rt)
    if len(grants) < 64:
        return [
            item
            for key in grants
            if (item := rt.catalog.items.get(key)) and permitted(rt, actor, item, level)
        ]

    async def collect():
        found = []
        async for key in search_items(grants):
            if (item := rt.catalog.items.get(key)) and permitted(rt, actor, item, level):
                found.append(item)
        return found

    return await checked_search(rt, actor, collect())


def valid_role(item: Item, role: str) -> bool:
    if not role:
        return True
    if role in NUMERIC | BINARY:
        return supports_sensor_role(item, role)
    return item.domain in {
        "weather": {"weather"},
        "todo": {"todo"},
        "ventilation": {"sensor"},
        "sleep": {"binary_sensor", "input_boolean"},
        "dnd": {"sensor", "binary_sensor", "input_boolean"},
        "gps": {"device_tracker", "person"},
        "router": {"device_tracker", "binary_sensor"},
    }.get(role, set())


def edited_grant(item, previous, mode, role=None, minutes=None, purpose=None):
    g = previous if previous and previous.identity == item.identity else Grant(item.identity)
    level, shared = g.level, g.shared
    category = g.purpose
    if mode == "classify":
        from dataclasses import replace

        if not (
            item.domain == "switch"
            and item.physical
            and g.level == 1
            and purpose in equipment.SWITCH_FUNCTIONS
        ):
            raise Rejected("denied")
        return replace(g, function=purpose)
    if purpose is not None and mode != "control":
        raise Rejected("denied")
    if mode in {"control", "share_control"} and not item.physical:
        raise Rejected("denied")
    if mode.startswith("share_") and item.restricted:
        raise Rejected("denied")
    if item.excluded and mode != "revoke":
        raise Rejected("denied")
    if mode == "block":
        return Grant(item.identity, block_bulk=True, rule="deny")
    if mode == "revoke":
        return None
    if mode == "read":
        level = max(1, level)
    elif mode == "read_only":
        level, shared, category = 1, min(shared, 1), ""
    elif mode == "control":
        category = purpose or equipment.default_control(item)
        if not allows_purpose(item, category):
            raise Rejected("denied")
        level = 2
    elif mode == "share_read" and level >= 1:
        shared = 1
    elif mode == "share_control" and level == 2 and allows_purpose(item, category):
        shared = 2
    elif mode == "unshare":
        shared = 0
    elif mode != "role":
        raise Rejected("denied")
    if role is not None and (level < 1 or not valid_role(item, role)):
        raise Rejected("role_invalid")
    if minutes is not None and (type(minutes) is not int or not 1 <= minutes <= 1440):
        raise Rejected("role_invalid")
    return Grant(
        item.identity,
        level,
        shared,
        g.role if role is None else role,
        g.fresh_minutes if minutes is None else minutes,
        category,
        g.alias,
        g.room,
        g.evidence,
        g.block_bulk and mode not in {"read", "read_only", "control"},
        "read_only"
        if mode == "read_only"
        else "allow"
        if mode in {"control", "read"} and (not g.rule or g.rule == "deny" or mode == "control")
        else g.rule,
        (category or g.function or g.purpose) if item.domain == "switch" and level else "",
    )
