"""Additional admin-only panel operations, independent of entity permissions."""

import asyncio
from collections import deque
from time import monotonic

import probatio as vol
from homeassistant.auth.permissions.const import POLICY_CONTROL, POLICY_READ
from homeassistant.components import websocket_api as ws
from homeassistant.core import callback

from .access import permitted
from .const import DOMAIN
from .corrections import save
from .metadata import known_rooms
from .model import Rejected


async def list_rows(rt, describe, actor=None):
    revision, grants = rt.catalog.selection_version, rt.db.grants
    known = known_rooms(rt.hass)
    rows = []
    for position, item in enumerate(rt.catalog.items.values()):
        if position and position % 32 == 0:
            await asyncio.sleep(0)
        row = describe(rt, item, known)
        from .equipment import default_control, function

        grant = rt.db.grants.get(item.entity_id)
        row["function"] = function(item, grant)
        row["default_control"] = default_control(item) if item.physical else ""
        row["needs_review"] = bool(
            row.get("needs_review")
            or row.get("stale_grant")
            or item.domain == "switch"
            and item.physical
            and not row["function"]
            and not row.get("block_bulk")
        )
        row["function_basis"] = (
            ("confirmed" if item.domain == "switch" else "registry") if row["function"] else "unknown"
        )
        row["origin"] = (
            "both"
            if grant
            and grant.level
            and grant.identity == item.identity
            and item.entity_id in getattr(rt, "automatic", {})
            else "manual"
            if item.entity_id in rt.db.grants
            else "automatic"
            if item.entity_id in getattr(rt, "automatic", {})
            else "locked"
        )
        if hasattr(rt, "settings") and item.domain in {
            "light",
            "switch",
            "fan",
            "media_player",
            "remote",
            "climate",
            "cover",
            "number",
            "vacuum",
            "select",
        }:
            from .abilities import inspect_state

            row.update(inspect_state(item, rt.hass.states.get(item.entity_id)))
        if actor is not None:
            row["effective"] = (
                2 if permitted(rt, actor, item, 2) else 1 if permitted(rt, actor, item, 1) else 0
            )
            row["ha_limited"] = bool(
                row["level"]
                and actor.users
                and any(
                    not u.permissions.check_entity(item.entity_id, POLICY_READ)
                    or row["level"] == 2
                    and not u.permissions.check_entity(item.entity_id, POLICY_CONTROL)
                    for u in actor.users
                )
            )
        rows.append(row)
    if rt.closed or revision != rt.catalog.selection_version or grants is not rt.db.grants:
        raise Rejected("targets_changed")
    return rows


@ws.websocket_command({vol.Required("type"): DOMAIN + "/diagnosis"})
@ws.require_admin
@callback
def ws_diagnosis(hass, conn, msg):
    from .admin import active

    try:
        conn.send_result(msg["id"], {"stats": active(hass).report()})
    except Rejected as err:
        conn.send_error(msg["id"], err.key, err.key)


@ws.websocket_command(
    {
        vol.Required("type"): DOMAIN + "/trace",
        vol.Optional("enabled"): bool,
        vol.Optional("mode"): vol.In(("test", "clear", "stop")),
    }
)
@ws.require_admin
@callback
def ws_trace(hass, conn, msg):
    from .admin import active

    try:
        rt = active(hass)
        if mode := msg.get("mode"):
            if mode != "stop":
                rt.trace_dropped = 0
                rt.traces.clear()
                rt.trace_sizes.clear()
            if mode == "test":
                rt.traces = deque(maxlen=128)
                rt.trace_sizes = deque(maxlen=128)
            rt.trace_until = monotonic() + 3600 if mode == "test" else 0
            rt.trace_test_completed = mode != "clear"
            conn.send_result(msg["id"], {"enabled": rt.tracing()})
            return
        if "enabled" not in msg:
            raise Rejected("denied")
        enabled = msg["enabled"]
        rt.trace_test_completed = False
        rt.trace_until = 0
        hass.config_entries.async_update_entry(
            rt.entry, options={**rt.entry.options, "diagnostic_trace": enabled}
        )
        rt.settings["diagnostic_trace"] = enabled
        if not enabled:
            rt.trace_until = 0
            rt.trace_test_completed = False
            rt.traces.clear()
            rt.trace_sizes.clear()
        conn.send_result(msg["id"], {"enabled": enabled})
    except Rejected as err:
        conn.send_error(msg["id"], err.key, err.key)


@ws.websocket_command(
    {
        vol.Required("type"): DOMAIN + "/mapping",
        vol.Required("entity"): str,
        vol.Required("identity"): str,
        vol.Required("field"): vol.In(("alias", "room", "role", "mapping")),
        vol.Optional("room"): vol.All(str, vol.Length(max=64)),
        vol.Optional("revision"): vol.All(str, vol.Length(max=120)),
        vol.Required("value"): vol.All(str, vol.Length(max=64)),
    }
)
@ws.require_admin
@ws.async_response
async def ws_mapping(hass, conn, msg):
    from .admin import active

    try:
        rt = active(hass)
        item = rt.catalog.items.get(msg["entity"])
        if not item or item.identity != msg["identity"]:
            raise Rejected("targets_changed")
        await save(
            rt,
            item,
            msg["field"],
            msg["value"].strip(),
            room_value=msg["room"].strip() if "room" in msg else None,
            revision=msg.get("revision"),
        )
        conn.send_result(msg["id"])
    except Rejected as err:
        conn.send_error(msg["id"], err.key, err.key)
