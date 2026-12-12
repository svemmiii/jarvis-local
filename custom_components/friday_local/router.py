"""Route a single authorized conversation turn. All action targets stay local."""

import asyncio
import re
from time import monotonic, time

from homeassistant.auth.permissions.const import POLICY_CONTROL

from . import abilities, encyclopedia, equipment, habits, memory, people, relations, retrospect, trace_data
from .access import candidates, checked_search, permitted, require
from .actions import switch
from .bindings import bound
from .const import MAX_GROUP
from .control_proposal import alternative_command, propose
from .corrections import learned_targets, propose_correction, save
from .creative import CONTINUE, STORY_EDIT, explicit_request
from .creative import respond as creative_reply
from .history import PERSONAL, comparison_request, general_followup, local_general_answer
from .intents import (
    BLOCK,
    FOLLOW,
    GREETINGS,
    MULTI,
    QUESTION,
    STOP,
    VERB,
    clean,
    guard_exact,
    parse_command,
    read_target,
    target_matches,
)
from .local_facts import local_answer
from .metadata import subject
from .model import Rejected, Reply, words
from .plans import timed
from .policy import all_grants, effective
from .provider import quote
from .public_questions import eligible
from .queries import energy_history, query
from .readings import reading, sources, weather
from .schedule import is_job_followup, named_time_left
from .semantic import semantic_read
from .understanding import identity, knowledge, needs_live, self_reply, social

PRIVATE = re.compile(
    r"\b(?:hier|here|at home|licht\w*|lamp\w*|fenster|schalter|switch|sensor|tuer\w*|steckdose|wohnzimmer|kueche|bad|flur|thermostat|heizung|home assistant|device|entity|geraet\w*)\b|(?:sensor|light|switch|fan|script|automation)\."
)


def restore_items(rt, actor, saved, level=1):
    if not saved:
        raise Rejected("which_target")
    items = []
    for key, ident in saved:
        item = rt.catalog.items.get(key)
        if not item or item.identity != ident:
            raise Rejected("denied")
        require(rt, actor, item, level)
        items.append(item)
    return items


def refs(items):
    return tuple((i.entity_id, i.identity) for i in items)


async def operate(rt, actor, msg, sess, items, action, pct=None, *, retry=None):
    if not items:
        raise Rejected("no_target")
    if len(items) == 1 and (
        items[0].domain in {"media_player", "remote"} or items[0].domain == "fan" and action == "level"
    ):
        return await abilities.send(
            rt, actor, msg, sess, items[0], "brightness" if action == "level" else action, pct
        )
    if len([i.device_id for i in items if i.device_id]) != len({i.device_id for i in items if i.device_id}):
        raise Rejected("which_target")
    if len(items) > MAX_GROUP:
        raise Rejected("too_many")
    key = (refs(items), action)
    repeated = retry == key and len(items) == 1 and action in {"on", "off"} and pct is None
    ok, sent, errors = await switch(rt, actor, items, action, pct, repeat=repeated)
    if len(ok) != len(items):
        if len(items) > 1:
            return msg.reply("partial", success=len(ok), count=len(items))
        if sent and not errors:
            sess.kind, sess.ids, sess.action = "unconfirmed", refs(items), action
            sess.pending = {
                "type": "await_state",
                "metadata": items[0],
                "purpose": effective(rt, items[0]).purpose,
                "expires": monotonic() + min(30, rt.settings["context_ttl"]),
            }
        return msg.reply("failed" if errors or not sent else "unconfirmed")
    sess.kind, sess.ids, sess.action = "control", refs(items), action
    label = (
        ", ".join(i.name for i in items) if len(items) <= 3 else msg.say("target_count", count=len(items))
    )
    if not sent and action in {"on", "off"}:
        if len(items) == 1:
            sess.remember("already", key)
        return msg.reply("already_" + action, name=label)
    if action == "level" and pct == 0:
        return msg.reply("turned_off", name=label)
    if action == "level":
        return msg.reply("set_level", name=label, value=pct)
    return msg.reply("turned_" + action, name=label)


async def todo(rt, actor, msg, s, items):
    if not actor.owner:
        raise Rejected("denied")
    pool = [i for i in items if effective(rt, i).role == "todo"]
    if len(pool) != 1:
        raise Rejected("ambiguous_source" if pool else "no_source")
    item = pool[0]
    require(rt, actor, item)
    add = re.fullmatch(
        r"(?:setze?|packe?|schreib(?:e)?|fuege) (.+?) (?:auf (?:die |meine )?einkaufsliste|zur einkaufsliste hinzu)",
        s,
    ) or re.fullmatch(r"add (.+) to (?:the |my )?shopping list", s)
    listing = re.fullmatch(
        r"(?:was steht auf (?:der|meiner) einkaufsliste|zeige (?:die |meine )?einkaufsliste|show (?:my |the )?shopping list|what is on (?:my |the )?shopping list)",
        s,
    )
    if not listing and (not add or BLOCK.search(s) or MULTI.search(s)):
        raise Rejected("unsupported")
    data = {"entity_id": item.entity_id}
    if add:
        if not rt.settings["todo_write"] or not all(
            u.permissions.check_entity(item.entity_id, POLICY_CONTROL) for u in actor.users
        ):
            raise Rejected("denied")
        if len(add[1].encode()) > 200:
            raise Rejected("too_long")
        data["item"] = add[1]
    async with asyncio.timeout(2):
        result = await rt.hass.services.async_call(
            "todo",
            "add_item" if add else "get_items",
            data,
            blocking=True,
            return_response=not add,
            context=actor.context,
        )
    require(rt, actor, item)
    if add:
        return msg.reply("todo_added")
    rows = (result or {}).get(item.entity_id, {}).get("items", [])
    entries = [str(v.get("summary", ""))[:100] for v in rows[:30] if v.get("status") != "completed"]
    return msg.reply("job_list", count=len(entries), names=", ".join(entries) or "–")


def choice(rt, actor, msg, sess, items, action, pct, role):
    if len(items) > 8:
        raise Rejected("too_many")
    for item in items:
        require(rt, actor, item, 2 if action else 1)
    sess.pending = {
        "type": "select",
        "expires": monotonic() + 120,
        "ids": refs(items),
        "action": action,
        "pct": pct,
        "role": role,
    }
    labels = equipment.source_labels(items)
    return msg.reply("choose", ask=True, names=labels)


async def select_control(rt, actor, msg, sess, pool, group, action, pct, *, retry=None):
    if len(pool) > 1 and not group:
        return choice(rt, actor, msg, sess, pool, action, pct, "")
    return await operate(rt, actor, msg, sess, pool, action, pct, retry=retry)


def sensor_reply(rt, actor, msg, sess, pool, role):
    if not pool:
        raise Rejected("no_sensor")
    if len(pool) > 1:
        return choice(rt, actor, msg, sess, pool, "", None, role)
    text = reading(rt, actor, msg, pool[0], role)
    sess.kind, sess.ids, sess.role = "read", refs(pool), role
    return Reply(text)


ROOM_READ = re.compile(
    r"(?:(?:nur )?(?:den )?(?:zustand|status)(?: (?:abfragen|wissen|anzeigen|lesen|pruefen))?|"
    r"(?:nur )?(?:nachsehen|nachschauen)|ist (?:es|sie|er) (?:an|aus|eingeschaltet|ausgeschaltet)|"
    r"(?:just )?(?:check|read)(?: (?:its |the )?(?:state|status))?|(?:just )?(?:the )?(?:state|status)|is it (?:on|off))"
)
ROOM_ACTION = {
    "on": re.compile(
        r"(?:(?:auch|ebenfalls) )?(?:einschalten|anschalten|anmachen)|(?:schalte?|mache?) (?:es |sie |ihn )?(?:dort )?(?:auch|ebenfalls) (?:ein|an)|(?:turn|switch) (?:it |them )?on(?: (?:too|as well))?"
    ),
    "off": re.compile(
        r"(?:(?:auch|ebenfalls) )?(?:ausschalten|ausmachen)|(?:schalte?|mache?) (?:es |sie |ihn )?(?:dort )?(?:auch|ebenfalls) aus|(?:turn|switch) (?:it |them )?off(?: (?:too|as well))?"
    ),
}


def room_prompt(msg, sess, plan):
    sess.pending = plan
    return msg.reply("room_follow", area=plan["area"], action=msg.say("room_" + plan["action"]), ask=True)


async def room_answer(rt, actor, msg, sess, raw, s, plan):
    read = ROOM_READ.fullmatch(s)
    act = ROOM_ACTION[plan["action"]].fullmatch(s)
    if not read and not act and s not in {"ja", "ja bitte", "yes", "yes please", "nein", "no"}:
        return None
    if plan["expires"] <= monotonic():
        return msg.reply("no_pending")
    if s in {"nein", "no"}:
        return msg.reply("cancelled")
    if read or act and "?" not in raw:
        items = restore_items(rt, actor, plan["read_ids"] if read else plan["ids"], 1 if read else 2)
        if any(i.area != plan["area"] for i in items):
            raise Rejected("denied")
        if read:
            return sensor_reply(rt, actor, msg, sess, items, "")
        return await select_control(rt, actor, msg, sess, items, False, plan["action"], None)
    return room_prompt(msg, sess, plan)


async def route(rt, actor, msg, sess, raw):
    s = clean(raw)
    retry = sess.recall("already", 30)
    sess.refs.pop("already", None)
    prechecked = None
    if trace_data.current.get() is not None and not rt.catalog.over_limit:
        prechecked = await candidates(rt, actor)
        trace_data.record(
            effective_read=len(prechecked),
            automatic_read=sum(i.entity_id not in rt.db.grants for i in prechecked),
            explicit_read=sum(i.entity_id in rt.db.grants for i in prechecked),
            effective_control=sum(permitted(rt, actor, i, 2) for i in prechecked if i.physical),
            previous_topic=sess.kind or "none",
            context=sess.pending.get("type") or sess.kind or "none",
        )
        trace_data.record(excluded={"permission": max(0, len(all_grants(rt)) - len(prechecked))})
    if not s:
        raise Rejected("unsupported")
    old_kind, old_ids, old_action, old_role, pending = (
        sess.kind,
        sess.ids,
        sess.action,
        sess.role,
        sess.pending,
    )
    previous = sess.measurement if old_kind == "read" else ()
    peer_pair = sess.pair if sess.from_peer else ()
    previous_creative = sess.creative if old_kind == "creative" else ()
    sess.reset(keep=True)
    if re.fullmatch(
        r"(?:(?:nein|no) )?(?:abbrechen|abbruch|stoppen|cancel|nein|no|vergiss es|never mind)", s
    ) and pending.get("type") in {
        "feature",
        "select",
        "history_source",
        "personal_device",
        "habit_source",
        "habit_day",
        "battery_source",
        "model_question",
    }:
        return msg.reply("cancelled")
    if pending.get("type") in {
        "feature",
        "history_source",
        "habit_source",
        "habit_day",
        "personal_device",
        "battery_source",
    } and equipment.fragment(s):
        if pending["expires"] <= monotonic():
            return msg.reply("no_pending")
        items = prechecked if prechecked is not None else await candidates(rt, actor)
        kind = pending["type"]
        rt.note(kind)
        trace_data.record(selection="resumed")
        if kind == "feature":
            if "?" in raw or BLOCK.search(s):
                raise Rejected("unsupported")
            return await abilities.handle(rt, actor, msg, sess, raw, s, items, old_kind, old_ids, pending)
        if kind == "history_source":
            return await retrospect.handle(rt, actor, msg, sess, raw, s, items, old_kind, pending)
        if kind.startswith("habit_"):
            return await habits.handle(rt, actor, msg, sess, s, items, pending)
        return await people.answer(rt, actor, msg, sess, s, items, pending)
    if answer := await relations.dialog(rt, actor, msg, sess, s, pending):
        return answer
    if pending.get("type") == "habit_save" and (
        answer := await habits.handle(rt, actor, msg, sess, s, (), pending)
    ):
        return answer
    mobile = people.MobileQuery.parse(s)
    if mobile.local_only() and not re.search(
        r"\b(?:timer|erinnere|erinnerung|remind|reminder|zustellen|zustellung)\b", s
    ):
        rt.note("personal_device")
        items = prechecked if prechecked is not None else await candidates(rt, actor)
        if encyclopedia.SEARCH.fullmatch(s):
            return msg.reply("research_private")
        if mobile.foreign():
            raise Rejected("mobile_private")
        result = await people.answer(rt, actor, msg, sess, s, items)
        if result:
            return result
        if mobile.own and mobile.metric == "battery" and not mobile.foreign():
            # Only the existing identity-bound 0.1.x sensor mapping may handle this fallback.
            mapped = (
                "mein " + ("tablet" if mobile.kind == "tablet" else "handy")
                if msg.lang == "de"
                else "my " + mobile.kind
            )
            return await checked_search(
                rt, actor, query(rt, actor, msg, sess, mapped + " battery", "battery", items)
            )
        raise Rejected("device_binding" if mobile.own else "mobile_private")
    if answer := await encyclopedia.handle(rt, actor, msg, sess, raw, s, pending):
        return answer
    if answer := await memory.recall(rt, actor, msg, sess, raw, s, pending):
        return answer
    if (
        re.fullmatch(
            r"(?:(?:ha(?:ha)+|ok(?:ay+)?|merci) )*(?:(?:da+n+(?:ke+|ek+))(?: ?schoen| dir| sehr)?|vielen dank|thank(?:s| you)(?: so much)?|(?:nice|cool|super|perfekt))",
            s,
        )
        and s not in STOP
    ):
        rt.note("social")
        return msg.reply("social_thanks_alt")
    if s in {"wieso", "warum", "weshalb", "warum nicht", "why", "why not"} and (
        reason := sess.recall("error", 120)
    ):
        return (
            msg.reply(reason)
            if reason in msg.table and "{" not in str(msg.table[reason])
            else msg.reply("denied")
        )
    if s in {"wieso", "warum", "why"} and pending.get("type") == "timed":
        sess.pending = pending
        return msg.reply("plan_time", ask=True)
    if (
        s not in STOP
        and re.fullmatch(
            r"(?:(?:ha(?:ha)+|ok(?:ay+)?|merci) )*(?:(?:vielen|besten|herzlichen|lieben) (?:lieben )?dank"
            r"|da+n+(?:ke+|ek+)(?: ?schoen| dir| sehr)?|(?:many )?thanks|thank you(?: so much)?)"
            r"(?: (?:fuer|for) (?:die |den |deine |the |your )?[\w ]+)?",
            s,
        )
        and not re.search(
            r"\b(?:schalt\w*|mach\w*|erinnere|setze|stell\w*|remind|turn|set|und|and|aber|then|but|wie)\b",
            s,
        )
    ):
        rt.note("social")
        return msg.reply("social_thanks")
    if (
        re.match(r"^(?:loesche?|delete|erase)\b", s)
        and equipment.requested(s) == "lighting"
        and not re.search(r"\b(?:timer|plan|erinnerung|reminder|memory|wissen|gedaechtnis)\b", s)
    ):
        return msg.reply("clarify_off")
    if result := await timed(rt, actor, msg, sess, raw, s, old_kind, old_ids, pending):
        return result
    if s in STOP:
        return msg.reply("stop")
    if (
        old_kind == "creative"
        and previous_creative
        and previous_creative[0] == "joke"
        and re.fullmatch(
            r"(?:warum|wieso|weshalb) (?:ist|war) (?:der|das|der witz|er|das denn) (?:lustig|witzig)|why (?:is|was) (?:it|that) funny|erklaer\w* (?:mir )?(?:den witz|die pointe)",
            s,
        )
    ):
        rt.note("explain")
        if previous_creative[2] in {"social_joke", "joke_second", "joke_third"}:
            return msg.reply("explain_" + previous_creative[2])
        if rt.settings["local_url"]:
            answer, ask = await local_general_answer(
                rt, actor, msg, sess, raw, previous_general=True, creative=True, continuation=True
            )
            return Reply(answer, ask)
        raise Rejected("offline")
    if (
        CONTINUE.fullmatch(s)
        or previous_creative
        and STORY_EDIT.fullmatch(s)
        or explicit_request(s)
        and not PERSONAL.search(raw)
    ):
        return await creative_reply(rt, actor, msg, sess, raw, s, previous_creative)
    if s in GREETINGS:
        rt.note("greeting")
        return msg.reply("greeting")
    if (
        pending.get("type") == "location"
        and s not in {"ja", "nein", "yes", "no"}
        and (
            s in {"zuhause", "wohnung", "daheim", "home", "zu hause"}
            or any(words(i.area) == s for i in await candidates(rt, actor))
        )
    ):
        return await checked_search(
            rt, actor, query(rt, actor, msg, sess, s, pending["role"], await candidates(rt, actor))
        )
    if pending.get("type") == "room_follow":
        if reply := await room_answer(rt, actor, msg, sess, raw, s, pending):
            return reply
    if pending.get("type") == "weather_place" and actor.owner:
        places = {"zu hause", "zuhause", "home"}
        places.update(
            words(place.name)
            for row in rt.settings["weather_locations"].values()
            if (place := bound(rt, row.get("zone"), "zone"))
        )
        if s in places:
            return await weather(rt, actor, msg, pending["query"] + " in " + s, await candidates(rt, actor))
    timer_context = re.fullmatch(
        r"(?:wie lange (?:laeuft|geht|braucht) er noch|wie lange noch|how much time is left|how long (?:does it have left|is left|left)|(?:mache? ihn|make it) .+ (?:laenger|kuerzer|longer|shorter)|lass(?:e)? ihn (?:von vorhin )?weiterlaufen)",
        s,
    )
    if timer_context or not old_kind and sess.recall("job") and is_job_followup(s):
        if BLOCK.search(s):
            raise Rejected("unsupported")
        rt.note("job")
        prev = sess.recall("job")
        key = old_ids[0] if old_kind == "job" and old_ids else prev[0][0] if not old_kind and prev else None
        return await rt.scheduler.handle_request(actor, msg, raw, s, session=sess, reference=key)
    if old_kind == "job" and is_job_followup(s):
        rt.note("job")
        return await rt.scheduler.handle_request(
            actor, msg, raw, s, session=sess, reference=old_ids[0] if old_ids else None
        )
    if pending.get("type") == "job_choice" and rt.scheduler.is_choice(s, pending):
        return await rt.scheduler.resolve_choice(actor, msg, raw, s, sess, pending)
    if s in {"ja", "ja bitte", "yes", "yes please", "nein", "no"}:
        if "?" in raw:
            return msg.reply("no_pending")
        if pending.get("type") == "learn":
            if s in {"nein", "no"}:
                return msg.reply("cancelled")
            if pending["expires"] <= monotonic():
                return msg.reply("no_pending")
            await save(rt, pending["item"], pending["field"], pending["value"], actor=actor)
            return msg.reply("mapping_saved")
        if pending.get("type") == "proposed_control":
            if s in {"nein", "no"}:
                return msg.reply("cancelled")
            if pending["expires"] <= monotonic():
                return msg.reply("no_pending")
            confirmed = restore_items(rt, actor, pending["ids"], 2)
            if confirmed != [pending["metadata"]] or (
                "purpose" in pending and effective(rt, confirmed[0]).purpose != pending["purpose"]
            ):
                raise Rejected("denied")
            return await operate(rt, actor, msg, sess, confirmed, pending["action"])
        if pending.get("type") != "paid":
            return msg.reply("no_pending")
        if s in {"nein", "no"}:
            return msg.reply("cancelled")
        if not actor.owner or actor.channel.startswith("sat:") or pending["expires"] <= monotonic():
            raise Rejected("denied")
        if quote(rt.settings) != pending["cost"] or rt.settings["paid_model"] != pending["model"]:
            raise Rejected("paid_disabled")
        if not eligible(pending["question"]):
            raise Rejected("cloud_private")
        text, ask = await rt.paid.answer(rt.settings, pending["question"], msg.lang, paid=True)
        return Reply(text, ask)
    if pending.get("type") == "meter":
        meters = restore_items(rt, actor, pending["ids"])
        chosen = [item for item in meters if s in {words(item.name), words(item.entity_id)}]
        if len(chosen) == 1:
            return await checked_search(rt, actor, energy_history(rt, actor, msg, chosen, pending["text"]))
    if pending.get("type") == "select" and pending.get("expires", float("inf")) > monotonic():
        pool = restore_items(rt, actor, pending["ids"], 2 if pending["action"] else 1)
        if equipment.fragment(s):
            selected = equipment.choose(pool, s, write=bool(pending["action"]))
            if selected and (not pending["action"] or "?" not in raw and not BLOCK.search(s)):
                if pending["action"]:
                    return await operate(
                        rt, actor, msg, sess, [selected], pending["action"], pending["pct"]
                    )
                return sensor_reply(rt, actor, msg, sess, [selected], pending["role"])
            sess.pending = pending
            return msg.reply("choose", ask=True, names=equipment.source_labels(pool))
    if (m := FOLLOW.fullmatch(s)) and "?" not in raw:
        trace_data.record(follow_up=old_kind or "none", mapping="local")
        if (
            old_kind == "unconfirmed"
            and pending.get("type") == "await_state"
            and monotonic() < pending["expires"]
        ):
            (item,) = restore_items(rt, actor, old_ids, 2)
            if item != pending["metadata"] or effective(rt, item).purpose != pending["purpose"]:
                raise Rejected("denied")
            action = "on" if m[1] in {"on", "an", "ein"} else "off"
            sess.pending = {**pending, "type": "proposed_control", "action": action, "ids": old_ids}
            return msg.reply("confirm_control_" + action, ask=True, name=item.name)
        if old_kind == "plan" and (planned_target := sess.recall("plan_target")):
            old_ids = planned_target
        elif old_kind != "control":
            return msg.reply("which_target", ask=True)
        return await operate(
            rt,
            actor,
            msg,
            sess,
            restore_items(rt, actor, old_ids, 2),
            "on" if m[1] in {"on", "an", "ein"} else "off",
        )
    if s in {
        "und in ppm",
        "in ppm",
        "and in ppm",
        "wie ist es dort",
        "wie ist er jetzt",
        "what about there",
    }:
        if old_kind != "read" or ("ppm" in s and old_role != "carbon_dioxide"):
            return msg.reply("which_source", ask=True)
        return sensor_reply(rt, actor, msg, sess, restore_items(rt, actor, old_ids), old_role)
    if (
        re.search(
            r"\b(?:berechtigungen|permissions|sicherheitsregeln|your code|deinen (?:eigenen )?(?:programm)?code|selbstmodifikation|self modification|system prompt)\b",
            s,
        )
        and not identity(s) == "permissions"
    ):
        raise Rejected("unsupported")
    if result := local_answer(raw, msg):
        rt.note("calculation_or_clock")
        return result
    items = prechecked if prechecked is not None else await candidates(rt, actor)
    if result := await habits.handle(rt, actor, msg, sess, s, items, pending):
        return result
    if result := await people.answer(rt, actor, msg, sess, s, items, pending):
        rt.note("personal_device")
        return result
    if result := await retrospect.handle(rt, actor, msg, sess, raw, s, items, old_kind, pending):
        return result
    if result := await propose_correction(rt, actor, msg, sess, raw, s, items):
        rt.note("learning")
        return result
    if (
        (actor.owner or actor.personal)
        and not parse_command(raw)
        and not BLOCK.search(s)
        and not VERB.match(s)
    ):
        exact = (
            await checked_search(rt, actor, learned_targets(rt, actor, s, items))
            if memory.rows(rt, actor) or any(g.alias for g in rt.db.grants.values())
            else []
        )
        if exact:
            return sensor_reply(rt, actor, msg, sess, exact, "")
    counted = re.search(
        r"\b(?:wie ?viele?|anzahl|how many|count)(?: der| meiner| of my| von)? (sensoren|sensors|binaersensoren|binary sensors|geraete|devices|entitaeten|entities)\b",
        s,
    )
    count_follow = sess.recall("count") and re.fullmatch(
        r"(?:und |and )?(?:mit|inklusive|einschliesslich|including|with) (?:den |der |the )?(?:binaersensoren|binary sensors)",
        s,
    )
    control_count = bool(counted and re.search(r"steuer|bedien|schalt|control|operate", s))
    if counted and counted[1] in {"entitaeten", "entities"} and not control_count:
        counted = None  # The identity route also explains read access to known entities.
    if counted or count_follow:
        if not actor.users:
            raise Rejected("denied")
        rt.note("count")
        if count_follow or counted[1] in {"binaersensoren", "binary sensors"}:
            binary = sum(i.domain == "binary_sensor" for i in items)
            regular = sum(i.domain == "sensor" for i in items) if count_follow else 0
            sess.remember("count", "sensor")
            return msg.reply("count_binary", total=regular + binary, binary=binary)
        if counted[1].startswith("sensor"):
            sess.remember("count", "sensor")
            regular = sum(i.domain == "sensor" for i in items)
            binary = sum(i.domain == "binary_sensor" for i in items)
            return msg.reply(
                "count_sensor_types",
                regular=msg.quantity("sensor", regular),
                binary=msg.quantity("binary", binary),
            )
        if control_count:
            devices = [
                i
                for i in items
                if i.physical
                and permitted(rt, actor, i, 2)
                and abilities.inspect_state(i, rt.hass.states.get(i.entity_id))["abilities"]
            ]
            sess.remember("count", "control")
            if counted[1] in {"entitaeten", "entities"}:
                return msg.reply("count_control_entities", entities=msg.quantity("entity", len(devices)))
            return msg.reply(
                "count_control",
                devices=msg.quantity("device", len({i.device_id for i in devices if i.device_id})),
                unbound=msg.quantity("entity", sum(not i.device_id for i in devices)),
            )
        sess.remember("count", "device")
        return msg.reply(
            "count_devices",
            count=len({i.device_id for i in items if i.device_id}),
            unbound=sum(not i.device_id for i in items),
        )
    if re.fullmatch(
        r"(?:ist (?:es|die lampe|das licht|sie|er) (?:jetzt |nun )?(?:an|ein|aus)|is (?:it|the light) (?:now )?(?:on|off)(?: now)?)",
        s,
    ) and (old_kind == "control" or not old_kind and sess.recall("control")):
        prior = restore_items(rt, actor, old_ids if old_kind == "control" else sess.recall("control")[0])
        if len(prior) == 1 and (
            not re.search("licht|lampe|light", s)
            or prior[0].domain == "light"
            or effective(rt, prior[0]).purpose == "lighting"
        ):
            return sensor_reply(rt, actor, msg, sess, prior, "")
    if (
        m := re.fullmatch(
            r"(?:(?:also )?hat |(?:also )?sind (?:es )?im |(?:so )?is (?:it )?(?:in )?)(?:(?:das|der|die|the) )?(.+?) (?:jetzt )?\d+(?: \d+)? (?:grad|degrees|c|celsius)(?: celsius)?",
            s,
        )
    ) and any(m[1] in {words(i.area), *(words(a) for a in i.area_aliases)} for i in items):
        rt.note("read", "temperature")
        return await checked_search(
            rt,
            actor,
            query(rt, actor, msg, sess, "wie warm ist es im " + m[1], "temperature", items, previous),
        )
    if intent := identity(s):
        rt.note("self")
        return self_reply(rt, actor, msg, intent, items)
    if (
        old_kind in {"control", "read"}
        and not previous
        and (
            area_match := re.fullmatch(
                r"(?:und (?:jetzt )?|and (?:now )?)(?:(?:die|der|das|the|in der|im|in the) )?(.+)", s
            )
        )
    ):
        names = {i.area for i in items if words(i.area) == area_match[1]}
        if len(names) == 1:
            prior = restore_items(rt, actor, old_ids, 2 if old_kind == "control" else 1)
            pool = [i for i in items if i.area in names and i.domain == prior[0].domain]
            if old_kind == "read":
                return sensor_reply(
                    rt, actor, msg, sess, sources(rt, pool, old_role) if old_role else pool, old_role
                )
            if old_action in {"on", "off"}:
                allowed = {i.entity_id for i in await candidates(rt, actor, 2)}
                controls = [i for i in pool if i.entity_id in allowed]
                if len(pool) > 8:
                    raise Rejected("too_many")
                if not controls:
                    return sensor_reply(rt, actor, msg, sess, pool, "")
                return room_prompt(
                    msg,
                    sess,
                    {
                        "type": "room_follow",
                        "area": pool[0].area,
                        "action": old_action,
                        "ids": refs(controls),
                        "read_ids": refs(pool),
                        "expires": monotonic() + min(30, rt.settings["context_ttl"]),
                    },
                )
    if re.search(
        r"\b(selbstmodifikation|self modification|deinen code|deine sicherheitsregeln|your code|your permissions|your system prompt)\b",
        s,
    ):
        raise Rejected("unsupported")
    if re.search(r"\b(einkaufsliste|shopping list)\b", s):
        if "?" in raw and not QUESTION.match(s):
            raise Rejected("unsupported")
        return await todo(rt, actor, msg, s, items)
    if named_time_left(s) or re.search(r"timer\b|\berinner\w*|\bremind\w*", s):
        if BLOCK.search(s) and not re.search(r"wenn ich nach hause komme|when i get home", s):
            raise Rejected("unsupported")
        rt.note("job")
        return await rt.scheduler.handle_request(actor, msg, raw, s, session=sess)
    if (
        s
        in {
            "ich bin zu hause",
            "ich bin zuhause",
            "ich bin abwesend",
            "i am home",
            "i am away",
            "anwesenheitskorrektur loeschen",
            "clear presence override",
        }
        and "?" not in raw
    ):
        if not actor.owner or not rt.settings.get("presence_enabled"):
            raise Rejected("denied")
        now = time()
        change = (
            {}
            if s in {"anwesenheitskorrektur loeschen", "clear presence override"}
            else {
                "since": now,
                "until": now + 4 * 3600,
                "state": "away" if s.endswith(("abwesend", "away")) else "present",
            }
        )
        await rt.presence.set_override(change)
        return msg.reply("presence_saved")
    if s in {
        "bin ich zuhause",
        "bin ich zu hause",
        "am i home",
        "wie ist mein ruhestatus",
        "what is my quiet status",
    }:
        if not actor.owner or not rt.settings.get("presence_enabled"):
            raise Rejected("denied")
        rt.presence.update()
        return msg.reply(
            "assessment",
            value=msg.say(
                "state_" + (rt.presence.rest if "ruhe" in s or "quiet" in s else rt.presence.state)
            ),
        )
    if result := await relations.handle(rt, actor, msg, sess, raw, s):
        return result
    if result := await abilities.handle(rt, actor, msg, sess, raw, s, items, old_kind, old_ids, pending):
        return result
    command = parse_command(raw)
    if command:
        guard_exact(rt, actor, command.target)
        if command.target in {"es", "ihn", "sie", "it", "them"} and not rt.catalog.exact_names.get(
            command.target
        ):
            if old_kind != "control" or not old_ids:
                return msg.reply("which_target", ask=True)
            selected = restore_items(rt, actor, old_ids, 2)
            if len(selected) != 1:
                return msg.reply("which_target", ask=True)
            rt.note("control", count=1)
            return await operate(rt, actor, msg, sess, selected, command.action, command.percent)
        allowed = await candidates(rt, actor, 2)
        trace_data.record(mapping="local")
        pool, group = await checked_search(
            rt, actor, target_matches(command.target, allowed, all_grants(rt))
        )
        learned = await checked_search(rt, actor, learned_targets(rt, actor, command.target, allowed))
        pool = list(dict.fromkeys((*pool, *learned)))
        rt.note("control", count=len(pool))
        if not pool:
            return await propose(rt, actor, msg, sess, command, allowed)
        pool = equipment.one_per_device(pool)
        return await select_control(
            rt, actor, msg, sess, pool, group, command.action, command.percent, retry=retry
        )
    if command := alternative_command(raw):
        guard_exact(rt, actor, command.target)
        return await propose(rt, actor, msg, sess, command, await candidates(rt, actor, 2))
    if (
        QUESTION.match(s)
        and BLOCK.search(s)
        and re.search(
            r"schalt|turn(?:s|ed)?\b.*\b(?:on|off)|switch|anmach|ausmach|(?:an|aus|ein)(?:geh|ging|gegang)|(?:on|off)$",
            s,
        )
    ):
        rt.note("hypothetical")
        return msg.reply("hypothetical")
    if VERB.match(s) or BLOCK.search(s) and not QUESTION.match(s):
        raise Rejected("unsupported")
    if not subject(s) == "energy" and re.search(r"\b(gestern|yesterday|letzte woche|last week)\b", s):
        raise Rejected("historical")
    if s.startswith(("warum ist", "wieso ist", "why is")) and re.search(r"\b(an|ein|on|off|aus)\b", s):
        if label := read_target(s.split(" ", 1)[1]):
            matches, _ = await checked_search(rt, actor, target_matches(label, items, all_grants(rt)))
            if len(matches) == 1:
                return Reply(reading(rt, actor, msg, matches[0], "") + " " + msg.say("no_cause"))
        return msg.reply("no_cause")
    if (target := read_target(s)) is not None:
        guard_exact(rt, actor, target, 1)
        pool, _ = await checked_search(rt, actor, target_matches(target, items, all_grants(rt)))
        learned = await checked_search(rt, actor, learned_targets(rt, actor, target, items))
        pool = list(dict.fromkeys((*pool, *learned)))
        rt.note("state", count=len(pool))
        return sensor_reply(rt, actor, msg, sess, pool, "")
    personal_read = bool(re.search(r"\b(?:im|in der|in the|wie hoch|messwert|wert|value|level)\b", s))
    general = eligible(raw) or knowledge(s) and not personal_read
    if not general and re.search(r"\b(wetter|wetterdatei|weather|regnet|regen|rain|forecast)\b", s):
        rt.note("weather")
        try:
            return await weather(rt, actor, msg, s, items)
        except Rejected as err:
            if err.key != "weather_where":
                raise
            sess.pending = {"type": "weather_place", "query": s[:240]}
            return msg.reply("weather_where", ask=True)
    clarify = bool(
        pending.get("type") == "model_question"
        and pending["expires"] > monotonic()
        and old_kind == "general"
        and equipment.fragment(s)
        and not PRIVATE.search(s)
        and not PERSONAL.search(raw)
        and not needs_live(s)
        and not subject(s)
        and not actor.shared
        and not any(word in rt.catalog.exact_names for word in s.split())
    )
    if old_kind == "general" and (general_followup(raw) or comparison_request(s) or clarify):
        general = True
    if not general:
        role = subject(s)
        if re.search(r"nicht erreichbar|unavailable devices|devices.*offline|devices.*unreachable", s):
            role = "availability"
        if role or previous or re.fullmatch(r"(?:und )?um wie viel(?: grad)?", s):
            try:
                result = await checked_search(
                    rt, actor, query(rt, actor, msg, sess, s, role, items, previous)
                )
            except Rejected as err:
                if err.key != "ask_location":
                    raise
                sess.pending = {"type": "location", "role": role or previous[0]}
                return msg.reply("ask_location", ask=True)
            if result is not None:
                return result
    if result := await creative_reply(rt, actor, msg, sess, raw, s, previous_creative):
        return result
    if (intent := social(s)) and intent != "joke":
        rt.note("social")
        if intent == "greeting":
            return msg.reply("greeting")
        key = "social_" + intent
        if sess.turns % 2 == 0 and key + "_alt" in msg.table:
            key += "_alt"
        return msg.reply(key)
    if (
        mobile.local_only()
        or (mobile.kind and not general)
        or people.PRIVATE_STATUS.search(s)
        and PERSONAL.search(raw)
    ):
        raise Rejected("mobile_private")
    if not general and not needs_live(s):
        semantic_reply = await semantic_read(rt, actor, msg, sess, raw, items)
        if semantic_reply is not None:
            return semantic_reply
    if (not general and PRIVATE.search(s)) or needs_live(s):
        raise Rejected("no_source")
    rt.note("knowledge")
    if not (
        QUESTION.match(s)
        or clarify
        or old_kind == "general"
        and comparison_request(s)
        or general_followup(raw)
        or raw.rstrip().endswith("?")
        or re.match(r"^(erklaere|erzaehle|nenne|beschreibe|explain|tell|describe|define)\b", s)
    ):
        raise Rejected("unsupported")
    if rt.settings["local_url"]:
        try:
            text, ask = await local_general_answer(
                rt,
                actor,
                msg,
                sess,
                raw,
                previous_general=old_kind == "general",
                peer_pair=peer_pair,
                clarification=clarify,
            )
            return Reply(text, ask)
        except Rejected as err:
            if err.key == "auth" and actor.owner:
                rt.entry.async_start_reauth(rt.hass)
            if (
                err.key not in {"offline", "timeout", "model_missing", "provider_error"}
                or not rt.settings["paid_model"]
            ):
                raise
    if rt.settings["paid_model"] and actor.owner:
        if general_followup(raw):
            return msg.reply("general_topic", ask=True)
        if not eligible(raw):
            raise Rejected("cloud_private")
        cost = quote(rt.settings)
        sess.pending = {
            "type": "paid",
            "question": raw,
            "expires": monotonic() + min(30, rt.settings["context_ttl"]),
            "cost": cost,
            "model": rt.settings["paid_model"],
        }
        return msg.reply("pay", ask=True, question=raw, model=rt.settings["paid_model"], cost=f"{cost:.6f}")
    raise Rejected("no_model")
