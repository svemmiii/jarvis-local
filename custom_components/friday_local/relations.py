"""Identity-bound light families and explicitly authorized power supplies."""

import asyncio
import re
from secrets import token_urlsafe
from time import monotonic, time
from uuid import uuid4

from homeassistant.core import callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_track_state_change_event

from . import abilities, trace_data
from .access import check_actor, require
from .actions import switch
from .context import Session
from .intents import BLOCK, guard_exact, invalid_setting, parse_command
from .model import Rejected, words
from .policy import effective


def graph(rt):
    if not hasattr(rt, "journal"):
        return {}
    return rt.journal.data["prefs"].get(rt.entry.data["owner"], {}).get("relations", {})


def leaves(table, refs, path=(), *, check_group=None):
    if len(path) > 3 or not 1 <= len(refs) <= 16:
        raise Rejected("relation_invalid")
    out = {}
    for ref in refs:
        if gid := ref.get("group"):
            group = table.get(gid, {})
            if gid in path or group.get("type") != "group":
                raise Rejected("relation_invalid")
            if check_group:
                check_group(group)
            nested = leaves(table, group["members"], (*path, gid), check_group=check_group)
            for r in nested:
                out[r["entity"]] = r
        elif ref.get("entity") and ref.get("identity"):
            out[ref["entity"]] = ref
        else:
            raise Rejected("relation_invalid")
    if len(out) > 16:
        raise Rejected("relation_invalid")
    return list(out.values())


def live(rt, actor, ref, domain, level=2):
    i = rt.catalog.live(ref["entity"])
    if not i or i.domain != domain or i.identity != ref["identity"]:
        raise Rejected("targets_changed")
    require(rt, actor, i, level)
    if domain == "switch" and effective(rt, i).purpose != "lighting":
        raise Rejected("denied")
    return i


def native_group(rt, actor, eid):
    item = rt.catalog.live(eid)
    if not item or item.platform != "group" or item.domain not in {"group", "light"}:
        raise Rejected("targets_changed")
    require(rt, actor, item, 1)
    state = rt.hass.states.get(eid)
    ids = state.attributes.get("entity_id") if state else None
    if (
        not isinstance(ids, (list, tuple))
        or not 1 <= len(ids) <= 16
        or not all(isinstance(e, str) for e in ids)
    ):
        raise Rejected("relation_invalid")
    if len(set(ids)) != len(ids):
        raise Rejected("relation_invalid")
    return {"entity": eid, "identity": item.identity, "members": sorted(ids)}


def validate(rt, actor, table, row):
    def verify_sources(group):
        for source in group.get("native_sources", ()):
            if native_group(rt, actor, source["entity"]) != source:
                raise Rejected("targets_changed")

    verify_sources(row)
    refs = leaves(table, row["members"], check_group=verify_sources)
    for ref in refs:
        live(rt, actor, ref, "light")
    if row["type"] == "requires_power":
        live(rt, actor, row["supply"], "switch")
    return refs


def plan(rt, actor, changes):
    if not actor.users or not actor.users[0].is_admin or actor.shared:
        raise Rejected("denied")
    table = graph(rt)
    kind = changes.get("type")
    key = changes.get("id", "")
    if kind in {"remove", "authorize", "disable"}:
        old = table.get(key)
        if not old or kind != "remove" and old["type"] != "requires_power":
            raise Rejected("relation_invalid")
        if kind == "remove":
            if any(any(ref.get("group") == key for ref in row["members"]) for row in table.values()):
                raise Rejected("relation_invalid")
            return key, None
        validate(rt, actor, table, old)
        return key, {**old, "auxiliary": kind == "authorize", "revision": uuid4().hex}
    if kind not in {"group", "requires_power"} or len(table) >= 100:
        raise Rejected("relation_invalid")
    label = changes.get("name")
    if not isinstance(label, str) or not re.fullmatch(r"[\w -]{2,64}", label) or not words(label):
        raise Rejected("relation_invalid")
    if words(label) in rt.catalog.exact_names or any(
        words(r["name"]) == words(label) for r in table.values()
    ):
        raise Rejected("relation_invalid")
    ids = changes.get("members")
    if not isinstance(ids, list) or not 1 <= len(ids) <= 16 or not all(isinstance(e, str) for e in ids):
        raise Rejected("relation_invalid")

    def pin(eid, domain):
        i = rt.catalog.live(eid)
        if not i or i.domain != domain:
            raise Rejected("relation_invalid")
        ref = {"entity": eid, "identity": i.identity}
        live(rt, actor, ref, domain)
        return ref

    members = []
    native_sources = []
    for eid in dict.fromkeys(ids):
        if eid in table and table[eid]["type"] == "group":
            members.append({"group": eid})
            continue
        item = rt.catalog.live(eid)
        if item and item.platform == "group":
            source = native_group(rt, actor, eid)
            members.extend(pin(member, "light") for member in source["members"])
            native_sources.append(source)
        else:
            members.append(pin(eid, "light"))
    if len(members) > 16:
        raise Rejected("relation_invalid")
    key = uuid4().hex
    row = {
        "type": kind,
        "name": label.strip(),
        "members": members,
        "revision": uuid4().hex,
        "auxiliary": False,
    }
    row.update(version=1, confirmed_by=actor.key, modified=time(), source="admin")
    if native_sources:
        row["native_sources"] = native_sources
    if kind == "requires_power":
        row["supply"] = pin(changes.get("supply", ""), "switch")
    refs = (
        leaves({**table, key: row}, [{"group": key}])
        if kind == "group"
        else validate(rt, actor, table, row)
    )
    if kind == "requires_power":
        targets = {r["entity"] for r in refs}
        if any(
            targets.intersection(r["entity"] for r in leaves(table, x["members"]))
            for x in table.values()
            if x["type"] == kind
        ):
            raise Rejected("relation_invalid")
    return key, row


async def edit(rt, actor, op, changes, token, revision, channel="panel"):
    from .console import version

    await check_actor(rt, actor)
    if not actor.users[0].is_admin or actor.shared:
        raise Rejected("denied")
    scope = (actor.key, channel)
    async with rt.journal.lock:
        if op == "relation_preview":
            if revision != version(rt):
                raise Rejected("conflict")
            key, row = plan(rt, actor, changes)
            token = token_urlsafe(24)
            rt.relation_preview = {k: v for k, v in rt.relation_preview.items() if v[0] > monotonic()}
            if len(rt.relation_preview) >= 32 and scope not in rt.relation_preview:
                raise Rejected("busy")
            rt.relation_preview[scope] = (monotonic() + 60, token, revision, key, row, changes)
            return {"token": token, "relation": row, "id": key}
        prior = rt.relation_preview.pop(scope, None)
        if not prior or prior[0] < monotonic() or prior[1] != token or prior[2] != version(rt):
            raise Rejected("conflict")
        _, _, _, key, row, changes = prior
        table = dict(graph(rt))
        if row:
            validate(rt, actor, table, row)
            table[key] = row
        else:
            table.pop(key, None)
        uid = rt.entry.data["owner"]
        prefs = rt.journal.data["prefs"]
        await rt.journal.save(
            prefs={**prefs, uid: {**prefs.get(uid, {}), "owner": uid, "relations": table}}
        )
        return {"saved": True}


async def dialog(rt, actor, msg, sess, text, pending):
    from .console import version

    if pending.get("type") in {"relation_save", "shared_supply_off"} and text in {
        "ja",
        "yes",
        "nein",
        "no",
    }:
        if text in {"nein", "no"}:
            return msg.reply("cancelled")
        if pending["expires"] <= monotonic():
            raise Rejected("conflict")
        if pending["type"] == "relation_save":
            await edit(rt, actor, "relation_commit", {}, pending["token"], version(rt), str(id(sess)))
            return msg.reply("relation_saved")

        def unchanged():
            if graph(rt) is not pending["graph"]:
                raise Rejected("targets_changed")
            live(rt, actor, pending["ref"], "switch")

        unchanged()
        i = live(rt, actor, pending["ref"], "switch")
        ok, _, _ = await switch(rt, actor, [i], "off", None, guard=unchanged)
        return msg.reply("turned_off", name=i.name) if i.entity_id in ok else msg.reply("unconfirmed")
    declaration = re.fullmatch(
        r"(?:merke dir|merk dir|remember) (?:dass |that )?(.+?) (?:eingeschaltet sein muss|an sein muss|must be on) (?:damit|bevor|for|before) (.+)",
        text,
    )
    inverse = re.fullmatch(
        r"(?:merke dir|merk dir|remember) (?:dass |that )?(.+?) (?:nur funktionier\w* wenn|only works? (?:when|if)) (.+?) (?:eingeschaltet ist|an ist|is on)",
        text,
    )
    if not declaration and not inverse:
        return None
    if actor.shared or not (actor.owner or actor.personal) or not actor.users[0].is_admin:
        raise Rejected("denied")

    def label(s):
        return re.sub(r"^(?:(?:der|die|das|the) )+", "", s)

    target = label(
        inverse[1]
        if inverse
        else re.sub(r" (?:funktionier\w*|erreichbar (?:sind|ist)|can work|work).*$", "", declaration[2])
    )
    supplies = rt.catalog.exact_names.get(label(inverse[2] if inverse else declaration[1]), ())
    members = [
        key for key, row in graph(rt).items() if row["type"] == "group" and words(row["name"]) == target
    ]
    if not members:
        members = list(rt.catalog.exact_names.get(target, ()))
    if span := re.fullmatch(r"(.+?) (\d{1,2}) (?:bis|to) (\d{1,2})", target):
        lo, hi = int(span[2]), int(span[3])
        if not 1 <= hi - lo + 1 <= 16:
            raise Rejected("relation_invalid")
        members = []
        for n in range(lo, hi + 1):
            hits = rt.catalog.exact_names.get(f"{span[1]} {n}", ())
            if len(hits) != 1:
                return msg.reply("relation_clarify")
            members.extend(hits)
    elif len(members) != 1:
        return msg.reply("relation_clarify")
    if len(supplies) != 1:
        return msg.reply("relation_clarify")
    supply = next(iter(supplies))
    changes = {
        "type": "requires_power",
        "name": ("Versorgung " + target if msg.lang == "de" else "Supply " + target)[:64],
        "members": members,
        "supply": supply,
    }
    p = await edit(rt, actor, "relation_preview", changes, "", version(rt), str(id(sess)))
    sess.pending = {"type": "relation_save", "token": p["token"], "expires": monotonic() + 60}
    return msg.reply(
        "relation_save_ask",
        supply=rt.catalog.live(supply).name,
        target=", ".join(
            rt.catalog.live(m).name if m not in graph(rt) else graph(rt)[m]["name"] for m in members
        ),
        ask=True,
    )


def administrative_rows(rt):
    return [{"id": k, **v} for k, v in graph(rt).items()]


async def handle(rt, actor, msg, sess, raw, text):
    if not (actor.owner or actor.personal) or not (table := graph(rt)) or BLOCK.search(text) or "?" in raw:
        return None
    ordinary = parse_command(raw)
    feature = abilities.adjustment(text, raw) or abilities.parse(text)
    if ordinary:
        target = ordinary.target
        op = "brightness" if ordinary.action == "level" else ordinary.action
        value = ordinary.percent
    elif feature and not invalid_setting(raw):
        target, op, value = feature
    else:
        return None
    label = re.sub(r"^(?:(?:den|dem|der|das|die|the) )+", "", words(target))
    groups = [
        (key, row) for key, row in table.items() if row["type"] == "group" and words(row["name"]) == label
    ]
    exact = rt.catalog.exact_names.get(label, ())
    if not groups and not exact:
        return None
    if not groups and not any(r["type"] == "requires_power" for r in table.values()):
        return None
    guard_exact(rt, actor, target)
    if (
        len(exact) == 1
        and op == "off"
        and any(r.get("supply", {}).get("entity") == next(iter(exact)) for r in table.values())
    ):
        item = rt.catalog.live(next(iter(exact)))
        ref = {"entity": item.entity_id, "identity": item.identity}
        live(rt, actor, ref, "switch")
        sess.pending = {
            "type": "shared_supply_off",
            "ref": ref,
            "graph": table,
            "expires": monotonic() + 30,
        }
        return msg.reply("shared_supply_off", ask=True)
    if groups and exact:
        raise Rejected("which_target")
    if groups:
        gid, row = groups[0]
        refs = validate(rt, actor, table, row)
    elif len(exact) == 1:
        item = rt.catalog.live(next(iter(exact)))
        if not item or item.domain != "light":
            return None
        refs = [{"entity": item.entity_id, "identity": item.identity}]
    else:
        return None
    ids = {r["entity"] for r in refs}
    powers = [
        r
        for r in table.values()
        if r["type"] == "requires_power"
        and ids.intersection(ref["entity"] for ref in leaves(table, r["members"]))
    ]
    if not groups and (not powers or op == "off" or op == "brightness" and value == 0):
        return None
    if len(powers) > 1 and op != "off":
        raise Rejected("relation_invalid")
    items = [live(rt, actor, r, "light") for r in refs]
    if op not in {"on", "off", "brightness", "kelvin", "color", "brightness_kelvin"}:
        raise Rejected("feature")
    power = powers[0] if powers and op != "off" and not (op == "brightness" and value == 0) else None
    supply = live(rt, actor, power["supply"], "switch") if power else None

    relative = (
        isinstance(value, abilities.Relative)
        or op == "brightness_kelvin"
        and isinstance(value[1], abilities.Relative)
    )

    def guard():
        if graph(rt) is not table:
            raise Rejected("targets_changed")
        rt.check_request()
        if groups:
            validate(rt, actor, table, groups[0][1])
        else:
            for ref in refs:
                live(rt, actor, ref, "light")
        if power:
            validate(rt, actor, table, power)
        if supply:
            live(rt, actor, power["supply"], "switch")

    def state(i):
        s = rt.hass.states.get(i.entity_id)
        return s.state if s else "unknown"

    # Bound every stage by the outer Assist deadline. Listen before sending any supply action.
    event = asyncio.Event()
    interrupted = False
    active_target = None
    energized = bool(supply and state(supply) == "on")

    @callback
    def changed(change):
        nonlocal interrupted, energized
        if supply and change.data["entity_id"] == supply.entity_id:
            cur = change.data.get("new_state")
            if cur and cur.state == "on":
                energized = True
            elif energized:
                interrupted = True
        elif change.data["entity_id"] in ids:
            old = change.data.get("old_state")
            cur = change.data.get("new_state")
            if (
                old
                and cur
                and old.state not in {"unknown", "unavailable"}
                and old != cur
                and change.data["entity_id"] != active_target
            ):
                interrupted = True
        event.set()

    watch = [*ids] + ([supply.entity_id] if supply else [])
    remove = async_track_state_change_event(rt.hass, watch, changed)

    def step():
        guard()
        if interrupted or energized and supply and state(supply) != "on":
            raise Rejected("relation_interrupted")

    try:
        step()
        if relative and (supply and state(supply) != "on" or any(state(i) != "on" for i in items)):
            raise Rejected("light_off")
        for item in items:
            if state(item) not in {"unknown", "unavailable"}:
                abilities.build(rt, actor, item, op, value)
            elif supply and state(supply) == "off" and op not in {"on", "off"}:
                row = er.async_get(rt.hass).async_get(item.entity_id)
                modes = set((row.capabilities or {}).get("supported_color_modes", ())) if row else set()
                if (
                    op in {"brightness", "brightness_kelvin"}
                    and not abilities.brightness_supported(modes)
                    or op in {"kelvin", "brightness_kelvin"}
                    and "color_temp" not in modes
                    or op == "color"
                    and not abilities.color_supported(modes)
                    or op in rt.settings.get("blocked_functions", ())
                    or op in rt.settings.get("disabled_actions", {}).get(item.entity_id, [])
                ):
                    raise Rejected("feature")
        if supply and state(supply) != "on":
            if state(supply) != "off" or not power.get("auxiliary"):
                raise Rejected("power_permission")
            ok, _, _ = await switch(rt, actor, [supply], "on", None, guard=step)
            if supply.entity_id not in ok:
                raise Rejected("relation_interrupted")
        if supply:
            end = monotonic() + min(30, max(5, rt.settings["power_wait_seconds"]))
            while any(state(i) in {"unknown", "unavailable"} for i in items):
                step()
                event.clear()
                try:
                    async with asyncio.timeout_at(end):
                        await event.wait()
                except TimeoutError:
                    break
        step()
        ready = [i for i in items if state(i) not in {"unknown", "unavailable"}]
        for i in ready:
            abilities.build(rt, actor, i, op, value)
        ok = []
        for i in ready:
            step()
            active_target = i.entity_id
            try:
                reply = await abilities.send(rt, actor, msg, Session(), i, op, value, guard=step)
            except Rejected as exc:
                if exc.key != "failed":
                    raise
            else:
                if reply.follow:
                    ok.append((i.entity_id, i.identity))
            finally:
                active_target = None
        step()
        trace_data.record(stage="relation", target_count=len(items), confirmed=len(ok))
        if len(ok) != len(items):
            return msg.reply("partial", success=len(ok), count=len(items))
        sess.kind, sess.ids, sess.action = "control", tuple(ok), op
        return msg.reply("family_done", count=len(ok))
    finally:
        remove()
