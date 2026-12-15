"""Admin-only catalog and snapshot-bound, two-stage permission edits."""

import asyncio
from dataclasses import dataclass
from pathlib import Path
from secrets import token_urlsafe
from time import monotonic

import probatio as vol
from homeassistant.components import frontend, panel_custom
from homeassistant.components import websocket_api as ws
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import Context, callback

from . import policy
from .access import PURPOSES, edited_grant, identify
from .const import DOMAIN, MAX_INDEX, PANEL, ROLES
from .messages import Messages
from .metadata import display
from .model import Rejected
from .panel_tools import list_rows, ws_diagnosis, ws_mapping, ws_trace
from .personality import STYLE_KEYS, style_preview
from .profiles import member

MODES = (
    "read",
    "read_only",
    "inherit",
    "block",
    "control",
    "revoke",
    "unshare",
    "share_read",
    "share_control",
    "role",
    "classify",
)


@dataclass(slots=True)
class Plan:
    owner: str
    revision: int
    check_exposure: bool
    expires: float
    changes: dict
    snapshot: dict


def active(hass):
    for entry in hass.config_entries.async_entries(DOMAIN):
        rt = getattr(entry, "runtime_data", None)
        if rt and not rt.closed:
            return rt
    raise Rejected("offline")


def describe(rt, item, known=None):
    from .policy import effective

    g = effective(rt, item)
    valid = g and g.identity == item.identity
    return {
        "id": item.entity_id,
        "identity": item.identity,
        "name": item.name,
        "aliases": item.aliases,
        **display(rt, item, g, known),
        "device": item.device,
        "device_id": item.device_id,
        "protected": item.restricted,
        "stale_grant": bool(g and not valid),
        "block_bulk": bool(g and g.block_bulk),
        "rule": (rt.db.grants[item.entity_id].rule or "legacy")
        if item.entity_id in rt.db.grants
        else "inherit",
        "platform": item.platform,
        "domain": item.domain,
        "kind": item.kind,
        "labels": ", ".join(item.labels),
        "assist": item.exposed,
        "bulk": item.bulk,
        "control": item.physical,
        "excluded": item.excluded,
        "level": g.level if valid else 0,
        "shared": g.shared if valid else 0,
        "role": g.role if valid else "",
        "ttl": g.fresh_minutes if valid else 30,
        "purpose": g.purpose if valid else "",
    }


@ws.websocket_command({vol.Required("type"): DOMAIN + "/list", vol.Optional("profile"): str})
@ws.require_admin
@ws.async_response
async def ws_list(hass, conn, msg):
    try:
        rt = active(hass)
        accounts = {
            u.id: u.name or u.id
            for u in await hass.auth.async_get_users()
            if u.is_active
            and not u.system_generated
            and (u.id == rt.entry.data["owner"] or member(rt.settings, u.id))
        }
        selected = msg.get("profile")
        if selected and selected not in accounts:
            raise Rejected("denied")
        actor = await identify(rt, Context(user_id=selected) if selected else conn.context(msg), None, None)
        rows = await list_rows(rt, describe, actor)
        conn.send_result(
            msg["id"],
            {
                "items": rows,
                "profiles": accounts,
                "profile": actor.key,
                "model_config": {
                    k: rt.settings[k] for k in ("local_model", "cold", "cold_timeout", "warm_timeout")
                },
                "stats": {**rt.report(), **rights_summary(rt, rows)},
                "trace_enabled": rt.settings["diagnostic_trace"],
                "roles": ROLES,
                "style": {k: rt.settings[k] for k in STYLE_KEYS if k in rt.settings},
                "limits": {"index": MAX_INDEX, "sessions": 64, "job_bytes": 8_000_000},
            },
        )
    except Rejected as err:
        conn.send_error(msg["id"], err.key, err.key)


def rights_summary(rt, rows):
    return {
        "readable_devices": len(
            {r.get("device_id") for r in rows if r.get("device_id") and r["effective"] >= 1}
        ),
        "unregistered_controls": sum(r["effective"] == 2 and not r.get("device_id") for r in rows),
        "controllable_devices": len(
            {r.get("device_id") for r in rows if r.get("device_id") and r["effective"] == 2}
        ),
        "devices": len({r["device_id"] for r in rows if r["device_id"]}),
        "auto_only": sum(bool(r["effective"] and r.get("id") not in rt.db.grants) for r in rows),
        "overlap": sum(
            bool(r["effective"] and r.get("id") in rt.db.grants and r.get("id") in rt.automatic)
            for r in rows
        ),
        "adoption": "inactive"
        if not rt.settings.get("everyday")
        else "pending"
        if not rt.settings.get("adopt_existing")
        else "active",
        "saved_read": sum(g.level >= 1 for g in rt.db.grants.values()),
        "effective_read": sum(r["effective"] >= 1 for r in rows),
        "effective_control": sum(r["effective"] == 2 for r in rows),
        "protected": sum(r["protected"] or r["excluded"] for r in rows),
        "invalid_grants": sum(r["stale_grant"] for r in rows)
        + len(rt.db.grants.keys() - rt.catalog.items.keys()),
        "ha_limited": sum(r["ha_limited"] for r in rows),
    }


async def prepare(rt, uid, scope, mode, ids, role=None, minutes=None, purpose=None, identities=None):
    if rt.closed or rt.catalog.over_limit and scope != "revoke_all":
        raise Rejected("index_limit")
    rt.plans = {k: v for k, v in rt.plans.items() if v.expires > monotonic() and v.owner != uid}
    if len(rt.plans) >= 8:
        raise Rejected("busy")
    rev = rt.rights_revision
    # Catalog rebuilds replace the mapping; bind this preview to this exact set.
    items = rt.catalog.items
    if scope in {"all", "assist", "visible", "device"} and mode != "read":
        raise Rejected("denied")
    if scope == "revoke_all":
        mode = "revoke"
        ids = list(rt.db.grants)
        if getattr(rt, "settings", {}).get("household_read"):
            ids.extend(rt.automatic)
    elif scope in {"all", "assist"}:
        ids = [i.entity_id for i in items.values() if scope != "assist" or i.exposed]
    ids = list(dict.fromkeys(ids))
    if identities is not None and (
        len(identities) != len(ids)
        or any(key not in items or identities.get(key) != items[key].identity for key in ids)
    ):
        raise Rejected("targets_changed")
    changes, snapshot = {}, {}
    excluded_ids = []
    for pos, key in enumerate(ids):
        if pos and pos % 64 == 0:
            await asyncio.sleep(0)
        old = rt.db.grants.get(key)
        item = items.get(key)
        if (
            old
            and (scope != "selected" or len(ids) != 1)
            and mode != "revoke"
            and (old.block_bulk or item and old.identity != item.identity)
        ):
            excluded_ids.append(key)
            continue
        if mode == "inherit":
            if scope != "selected" or not item or len(ids) != 1:
                raise Rejected("denied")
            if old:
                changes[key], snapshot[key] = None, item
            continue
        if mode == "block" and scope == "selected" and item:
            new = edited_grant(item, old, mode)
            if new != old:
                changes[key], snapshot[key] = new, item
            continue
        if mode == "revoke" and item and policy.active(rt.settings):
            changes[key], snapshot[key] = edited_grant(item, old, "block"), item
            continue
        if mode == "revoke" and old:
            changes[key] = None
            continue
        # Explicit control uses the chosen IDs and the normal preview/confirmation.
        # A name collision must never add a light to an automatic read import.
        explicit_control = scope == "selected" and mode == "control" and item and item.selection_only
        if (
            not item
            or item.excluded
            or (not item.bulk and not explicit_control and (scope != "selected" or len(ids) != 1))
        ):
            excluded_ids.append(key)
            continue
        try:
            new = edited_grant(item, old, mode, role, minutes, purpose)
        except Rejected:
            if len(ids) == 1:
                raise
            excluded_ids.append(key)
            continue
        if new != old:
            changes[key] = new
            snapshot[key] = item
    if rt.closed or rev != rt.rights_revision:
        raise Rejected("conflict")
    key = token_urlsafe(24)
    rt.plans[key] = Plan(uid, rev, scope == "assist", monotonic() + 60, changes, snapshot)
    return {
        "token": key,
        "changed": len(changes),
        "excluded": len(excluded_ids),
        "unchanged": len(ids) - len(excluded_ids) - len(changes),
        "total": len(ids),
        "sample": list(changes)[:10],
        "mode": mode,
        "purposes": sorted(
            {g.purpose or g.function for g in changes.values() if g and (g.purpose or g.function)}
        ),
        "included_ids": list(changes),
        "excluded_ids": excluded_ids,
    }


async def apply(rt, uid, token):
    plan = rt.plans.get(token)
    if not plan or plan.owner != uid:
        raise Rejected("conflict")
    rt.plans.pop(token)
    async with rt.db.lock:
        if rt.closed or plan.expires <= monotonic() or plan.revision != rt.rights_revision:
            raise Rejected("conflict")
        for pos, (key, item) in enumerate(plan.snapshot.items()):
            if pos and pos % 64 == 0:
                await asyncio.sleep(0)
            current = rt.catalog.live(key)
            if current != item or plan.check_exposure and current.exposed != item.exposed:
                raise Rejected("conflict")
        if rt.closed or rt.catalog.over_limit and any(plan.changes.values()):
            raise Rejected("conflict")
        if plan.changes:
            new = dict(rt.db.grants)
            for key, grant in plan.changes.items():
                if grant is None:
                    new.pop(key, None)
                else:
                    new[key] = grant
            await rt.db.commit(grants=new)
            rt.rights_revision += 1
            for sess in rt.dialogs.sessions.values():
                sess.reset()
            rt.presence.bind()
            rt.changed()
    if getattr(rt, "planner", None) and rt.planner.tasks:
        await rt.planner.review()


@ws.websocket_command(
    {
        vol.Required("type"): DOMAIN + "/preview",
        vol.Required("scope"): vol.In(("all", "assist", "visible", "device", "selected", "revoke_all")),
        vol.Required("mode"): vol.In(MODES),
        vol.Optional("ids", default=list): vol.All(
            [vol.All(str, vol.Length(max=255))], vol.Length(max=MAX_INDEX)
        ),
        vol.Optional("identities"): vol.All({str: str}, vol.Length(max=MAX_INDEX)),
        vol.Optional("role"): vol.In(("", *ROLES)),
        vol.Optional("purpose"): vol.In({x for opts in PURPOSES.values() for x in opts}),
        vol.Optional("minutes"): vol.All(int, vol.Range(min=1, max=1440)),
    }
)
@ws.require_admin
@ws.async_response
async def ws_preview(hass, conn, msg):
    try:
        result = await prepare(
            active(hass),
            conn.user.id,
            msg["scope"],
            msg["mode"],
            msg["ids"],
            msg.get("role"),
            msg.get("minutes"),
            msg.get("purpose"),
            msg.get("identities"),
        )
        conn.send_result(msg["id"], result)
    except Rejected as err:
        conn.send_error(msg["id"], err.key, err.key)


@ws.websocket_command(
    {
        vol.Required("type"): DOMAIN + "/commit",
        vol.Required("token"): vol.All(str, vol.Length(max=100)),
    }
)
@ws.require_admin
@ws.async_response
async def ws_commit(hass, conn, msg):
    try:
        await apply(active(hass), conn.user.id, msg["token"])
        conn.send_result(msg["id"])
    except Rejected as err:
        conn.send_error(msg["id"], err.key, err.key)


@ws.websocket_command(
    {
        vol.Required("type"): DOMAIN + "/style_preview",
        vol.Required("language"): vol.In(("de", "en")),
        vol.Required("style"): {
            **{
                vol.Required(key): vol.In(tuple(range(0, 101, 5)))
                for key in ("humor", "length", "formality", "initiative")
            },
            vol.Required("formal"): bool,
            vol.Required("honorific"): vol.All(str, vol.Length(max=30)),
            vol.Required("profile_name"): vol.All(str, vol.Length(max=30)),
        },
    }
)
@ws.require_admin
@callback
def ws_style_preview(hass, conn, msg):
    try:
        rt = active(hass)
        lang = msg["language"]
        if any(type(msg["style"][k]) is not int for k in ("humor", "length", "formality", "initiative")):
            raise Rejected("unsupported")
        sample = style_preview(Messages(lang, rt.tables[lang], rt.settings), msg["style"])
        conn.send_result(msg["id"], {"sample": sample})
    except Rejected as err:
        conn.send_error(msg["id"], err.key, err.key)


async def setup_admin(hass):
    await hass.http.async_register_static_paths(
        [StaticPathConfig("/friday_local_assets", str(Path(__file__).parent / "www"), False)]
    )
    from .console import ws_personal

    for handler in (
        ws_personal,
        ws_list,
        ws_preview,
        ws_commit,
        ws_style_preview,
        ws_trace,
        ws_mapping,
        ws_diagnosis,
    ):
        ws.async_register_command(hass, handler)


async def add_panel(hass):
    await panel_custom.async_register_panel(
        hass,
        frontend_url_path=PANEL,
        webcomponent_name="friday-local-rights",
        sidebar_title="FRIDAY Local",
        sidebar_icon="mdi:account-key",
        module_url="/friday_local_assets/rights.js",
        require_admin=False,
    )


def remove_panel(hass):
    frontend.async_remove_panel(hass, PANEL)
