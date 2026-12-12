"""Server-scoped personal controls and an independently authorized policy preview."""

from secrets import token_urlsafe
from time import monotonic, time

import probatio as vol
from homeassistant.components import websocket_api as ws
from homeassistant.helpers import entity_registry as er

from . import correlation, habits, memory, people, policy, relations
from .access import check_actor, identify, permitted
from .const import DOMAIN
from .delivery import authorized_scope
from .intents import search_items
from .model import Rejected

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
FLAGS = ("everyday", "wide_read", "adopt_existing", "research_enabled")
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


def version(rt):
    return f"{rt.rights_revision}-{rt.catalog.selection_version}-{rt.journal.data['revision']}-{rt.db.revision}"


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
                remaining=round(rt.scheduler.remaining(key, j))
                if j["status"] in {"active", "paused"}
                else None,
                destination="local"
                if j.get("local_only")
                else "speaker"
                if j.get("speaker")
                else "private",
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
    await check_actor(rt, actor)
    out = {
        "name": user.name,
        "admin": user.is_admin,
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
        "settings": {k: memory.enabled(rt, actor, k) for k in ("memory_write", "memory_read")},
        "profiles": [],
        "habit_settings": {
            "opt_in": bool(habits.own(rt, actor.key).get("habits_opt_in")),
            "excluded": habits.own(rt, actor.key).get("habit_exclusions", []),
            "categories": rt.settings.get("habit_categories", []),
            "rows": habits.visible(rt, actor),
        },
        "devices": people.cards(rt, actor) if rt.settings.get("everyday") else [],
    }
    if user.is_admin:
        accounts = [
            u for u in await rt.hass.auth.async_get_users() if u.is_active and not u.system_generated
        ]
        out.update(
            policy=editable(rt),
            groups={g.id: g.name or g.id for u in accounts for g in u.groups},
            users={u.id: u.name or u.id for u in accounts},
            functions=FUNCTIONS,
            relations=relations.administrative_rows(rt),
            power_wait_seconds=rt.settings["power_wait_seconds"],
            model_mode=rt.settings["auto_model"],
            entry_id=rt.entry.entry_id,
        )
    return out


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
    counts = {
        "added": 0,
        "controls": 0,
        "removed": 0,
        "ambiguous": 0,
        "protected": 0,
        "unchanged": 0,
        "denied": 0,
    }
    registry = er.async_get(rt.hass)
    async for item in search_items(rt.catalog.items.values()):
        eid = item.entity_id
        if item.restricted:
            counts["protected"] += 1
        saved = rt.db.grants.get(eid)
        grant = (
            policy.eligible(
                item,
                draft["wide_read"],
                draft["adopt_existing"],
                er.async_get(rt.hass).async_get(item.entity_id) if item.platform == "mobile_app" else None,
            )
            if draft["everyday"]
            else None
        )
        row = registry.async_get(eid)
        if grant and cutoff and not saved and row and row.created_at.timestamp() <= cutoff:
            counts["ambiguous"] += 1
            if not adopt:
                grant = None
        before = policy.effective(rt, item)
        grant = policy.inherited(saved, grant, adopt)
        if saved and saved.identity != item.identity:
            grant = None
        elif saved and saved.rule == "read_only" or saved and saved.block_bulk:
            counts["denied"] += 1
        elif saved and saved.level == 1 and not saved.rule and grant and grant.level == 2:
            counts["ambiguous"] += 1
        if (
            eid in draft["blocked_entities"]
            or item.domain in draft["blocked_domains"]
            or item.device_id in draft["blocked_devices"]
        ):
            grant = None
        current_level = before.level if before and before.identity == item.identity else 0
        new_level = grant.level if grant else 0
        if new_level and not current_level:
            counts["added"] += 1
        if new_level == 2 and current_level < 2 and item.domain not in draft["no_control"]:
            counts["controls"] += 1
        if current_level and not new_level:
            counts["removed"] += 1
        if current_level == new_level:
            counts["unchanged"] += 1
    if revision != version(rt):
        raise Rejected("conflict")
    token = token_urlsafe(24)
    rt.consent = (user.id, revision, monotonic() + 60, token, draft)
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
        rt.hass.config_entries.async_update_entry(rt.entry, options={**rt.entry.options, **draft})
        rt.settings.update(draft)
        rt.rights_revision += 1
        rt.plans.clear()
        policy.rebuild(rt)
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
    if op == "relation_evidence":
        return await correlation.investigate(rt, actor, msg.get("changes", {}))
    if op == "habit_policy":
        changes = msg.get("changes", {})
        cats = changes.get("categories")
        if (
            not user.is_admin
            or msg.get("revision") != version(rt)
            or not isinstance(cats, list)
            or any(c not in habits.CATEGORIES for c in cats)
        ):
            raise Rejected("denied")
        cats = list(dict.fromkeys(cats))
        rt.hass.config_entries.async_update_entry(
            rt.entry, options={**rt.entry.options, "habit_categories": cats}
        )
        rt.settings["habit_categories"] = cats
        return {"saved": True}
    if op == "power_wait":
        delay = msg.get("changes", {}).get("seconds")
        if (
            not user.is_admin
            or type(delay) is not int
            or not 5 <= delay <= 30
            or msg.get("revision") != version(rt)
        ):
            raise Rejected("denied")
        rt.hass.config_entries.async_update_entry(
            rt.entry, options={**rt.entry.options, "power_wait_seconds": delay}
        )
        rt.settings["power_wait_seconds"] = delay
        return {"saved": True}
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
    if op == "personal_device":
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
            prefs = rt.journal.data["prefs"]
            await rt.journal.save(
                prefs={**prefs, actor.key: {**prefs.get(actor.key, {}), "owner": actor.key, **values}}
            )
            for k, session in rt.dialogs.sessions.items():
                if k[0] == actor.key:
                    session.reset()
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
            await rt.scheduler._operation(key, j, op, None, rt.messages("de"), None)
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
