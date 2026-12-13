"""Route a single authorized conversation turn. All action targets stay local."""

import asyncio
import re
from time import monotonic, time

from homeassistant.auth.permissions.const import POLICY_CONTROL

from . import (
    abilities,
    encyclopedia,
    equipment,
    habits,
    interpreter,
    light_phrases,
    live_questions,
    memory,
    people,
    relations,
    retrospect,
    spoken,
    trace_data,
    unit_dialog,
)
from .access import candidates, checked_search, permitted, require
from .actions import switch
from .bindings import bound
from .catalog import ROOM_METRICS
from .const import MAX_GROUP
from .control_proposal import alternative_command, light_wish, propose
from .corrections import learned_targets, propose_correction, save
from .creative import narrative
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
    invalid_ordinal,
    parse_command,
    read_target,
    search_items,
    target_matches,
)
from .language import inventory, uncertain_negation
from .local_facts import local_answer
from .metadata import description, subject
from .model import Rejected, Reply, words
from .plans import date_text, plan_stamp, resume_schedule, timed
from .policy import all_grants, effective
from .provider import quote
from .public_questions import eligible
from .queries import energy_history, query, valid_refs, where
from .readings import reading, sources, weather
from .schedule import conversational_job, is_job_followup, is_timer_withdrawal, named_time_left
from .semantic import semantic_read
from .understanding import identity, knowledge, needs_live, self_reply, social

# Keep punctuation available to all handlers, including confirmations that
# would otherwise only see the tokenized form. Preserve numbers and units.
QUESTION_MARKS = re.compile("[？﹖⁇⁈⁉‽⸮؟¿❓❔⸘︖]")
QUOTE = re.compile(r"""["'„“”‚‘’«»‹›`＂＇「『〝]""")
ADDRESS_WORDS = frozenset(
    "okay ok hey hallo hi hello friday so also bitte please und and jetzt now".split()
)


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


async def operate(rt, actor, msg, sess, items, action, pct=None, *, retry=None, decrease_only=False):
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
    repeated = retry == key and len(items) == 1 and action == "on" and pct is None
    ok, sent, errors = await switch(
        rt, actor, items, action, pct, repeat=repeated, decrease_only=decrease_only
    )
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
        "catalog": rt.catalog.selection_version,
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
    return Reply(text, completed_read="read")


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
    if read or act and equipment.plain_choice(raw):
        items = restore_items(rt, actor, plan["read_ids"] if read else plan["ids"], 1 if read else 2)
        if any(i.area != plan["area"] for i in items):
            raise Rejected("denied")
        if read:
            return sensor_reply(rt, actor, msg, sess, items, "")
        return await select_control(rt, actor, msg, sess, items, False, plan["action"], None)
    return room_prompt(msg, sess, plan)


AREA_NOUNS = frozenset(word for terms in equipment.VOCABULARY.values() for word in terms.split())


def area_read(text, term, known):
    """Use only the unambiguous single-room form of a state question."""
    if not text.startswith(("ist ", "sind ", "is ", "are ")):
        return False
    if term.partition(" ")[0] not in AREA_NOUNS or not re.fullmatch(
        r"\w+ (?:im|in der|in dem|in the|in) [\w ]{1,100}", term
    ):
        return False
    resolved = spoken.state_target(text, known) or read_target(text)
    return bool(resolved and re.sub(r"^(?:(?:den|dem|der|das|die|the) )+", "", words(resolved)) == term)


async def scoped_items(rt, actor, text, raw, *, narrow=False):
    """Select a safe metadata subset. Authority is always evaluated for this request."""
    if rt.catalog.over_limit:
        raise Rejected("index_limit")
    started = monotonic()
    keys = None
    scope = "all"
    if narrow and not (
        rt.db.has_aliases
        or any(f["type"] == "alias" for f in memory.rows(rt, actor))
        or relations.graph(rt)
    ):
        command = parse_command(raw)
        target = command.target if command else read_target(text)
        if target:
            term = re.sub(r"^(?:(?:den|dem|der|das|die|the) )+", "", words(target))
            matches = rt.catalog.exact_names.get(term, ())
            if (
                matches
                and len(matches) <= 8
                and "." not in term
                and not re.search(r"\b(?:alle|beide|all|both)\b", term)
            ):
                guard_exact(rt, actor, term, 2 if command else 1)
                keys = tuple(sorted(matches))
                scope = "exact"
            elif not command and not matches and area_read(text, term, rt.catalog.exact_names):
                keys = rt.catalog.area_candidates(term)
                if keys is not None:
                    scope = "area"
        elif not command and eligible(raw) and not PRIVATE.search(text) and not subject(text):
            # Closed public-topic vocabulary only. Keep the ordinary downstream
            # identity, mobile-name, model, privacy and consent checks in place.
            keys = ()
            scope = "general"
        elif (
            not command
            and QUESTION.match(text)
            and not re.search(
                r"\b(?:geraete?|sensoren|entities|devices|sensors|gestern|heute|yesterday|today|war|waren|was|were|gewohnheit|timer|quelle|wetter|weather|fenster|offen|an|aus|on|off|verfuegbar)\b",
                text,
            )
            and (role := subject(text)) in ROOM_METRICS
        ):
            limit = len(rt.db.grants) + len(rt.automatic)
            index = rt.catalog.reading_ids
            # Keep the old search for a different inferred subject, a compound
            # question or an index being rebuilt. Never cache the actor or result.
            # With explicit grants only, diagnostics report the full set of
            # effective permissions. A subset cannot supply those counts.
            full_trace = trace_data.current.get() is not None and not rt.automatic
            if (
                not full_trace
                and not MULTI.search(text)
                and subject(spoken.measurement(text, rt.catalog.exact_names)) == role
            ):
                keys = rt.catalog.measurement_candidates(role, limit)
            if keys is not None:
                scope = "metric"
            elif index and len(index) < min(len(rt.catalog.items), limit):
                keys = index
                scope = "measurement"
    trace_data.record(target_index=scope, index_ms=round((monotonic() - started) * 1000, 3))
    before = monotonic()
    if keys is not None:

        async def collect():
            return [
                item
                async for key in search_items(keys)
                if (item := rt.catalog.items.get(key)) and permitted(rt, actor, item, 1)
            ]

        items = await checked_search(rt, actor, collect())
        if not items and scope in {"measurement", "metric"}:
            # Preserve the distinction between absent data and a missing permission.
            items = await candidates(rt, actor)
            scope = "all"
    else:
        items = await candidates(rt, actor)
    if trace_data.current.get() is not None:
        trace_data.record(
            rights_ms=round((monotonic() - before) * 1000, 3),
            authorized_candidates=len(items),
            target_index=scope,
        )
        if scope == "all":
            explicit = sum(i.entity_id in rt.db.grants for i in items)
            controls = sum(permitted(rt, actor, i, 2) for i in items if i.physical)
            trace_data.record(
                effective_read=len(items),
                automatic_read=len(items) - explicit,
                explicit_read=explicit,
                effective_control=controls,
                excluded={"permission": max(0, len(all_grants(rt)) - len(items))},
            )
    return items, scope


async def route(rt, actor, msg, sess, raw):
    before = monotonic()
    if not raw.isascii():
        raw = QUESTION_MARKS.sub("?", raw)
    s = clean(raw)
    retry = sess.recall("already", 30)
    sess.refs.pop("already", None)
    trace_data.record(
        previous_topic=sess.kind or "none",
        context=sess.pending.get("type") or sess.kind or "none",
        normalize_ms=round((monotonic() - before) * 1000, 3),
    )
    if not s and raw.strip() == "%" and sess.pending.get("type") == "unit":
        s = "prozent"
    if not s:
        raise Rejected("unsupported")
    if sess.expired and s in {"ja", "yes", "nein", "no"}:
        if sess.expired == "paid":
            raise Rejected("denied")
        return msg.reply("research_expired" if sess.expired.startswith("public_") else "no_pending")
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
    # A named third-party registration must not reach the unscoped battery
    # search, private follow-up selection, or a model prompt. Public lookups
    # check *all* registrations again, including the owner's, before sending.
    if (
        people.CAPACITY.search(s)
        or people.PRIVATE_STATUS.search(s)
        or people.HANDSET.search(s)
        or people.POWERED.search(s)
        or old_kind == "mobile"
        or pending.get("type") in {"personal_device", "battery_source"}
    ) and people.companion_mentioned(
        rt, s, exclude_owner=actor.key, user=actor.users[0] if actor.users else None
    ):
        raise Rejected("mobile_private")
    if re.search(
        r"\b(?:homeassistant|script|automation|shell_command|python_script|rest_command)\.[a-z0-9_]+",
        raw,
        re.I,
    ):
        raise Rejected("unsupported")
    # Detect citations before an affirmative, a choice, or a command can be
    # consumed. The normalizer intentionally removes punctuation.
    if pending and s in {"ja", "yes", "ja bitte", "yes please", "ok", "okay"}:
        # A question, quotation or editing mark is not explicit consent. The
        # previous slot has already been detached, so no later "yes" can act.
        if not re.fullmatch(r"[a-zA-Z ,]+[.!]?", raw.strip()):
            trace_data.record(slot_event="cancelled", slot_reason="uncertain_consent")
            return msg.reply("uncertain_consent")
    if (mark := QUOTE.search(raw)) and all(
        part in ADDRESS_WORDS for part in words(raw[: mark.start()]).split()
    ):
        raise Rejected("unsupported")
    if pending and pending.get("type") != "unit" and invalid_ordinal(raw, s):
        sess.pending = pending
        return msg.reply("ordinal_format", ask=True)
    if uncertain_negation(s):
        trace_data.record(mapping="possible_negation")
        return msg.reply("uncertain_negation")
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
        "cancel_plan",
        "plan_intent",
        "unit",
        "timed",
        "job_choice",
        "timer_end",
    }:
        trace_data.record(slot_reason="cancelled")
        return msg.reply("cancelled")
    if pending.get("type") in {"job_choice", "timer_end"} or sess.expired == "timer_end":
        if answer := await rt.scheduler.resume(actor, msg, raw, s, sess, pending):
            return answer
    if pending.get("type") in {"unit", "timed"}:
        trace_data.record(slot_reason="topic_change")
    if answer := await resume_schedule(rt, actor, msg, sess, pending, raw, s):
        return answer
    if answer := await unit_dialog.resume(rt, actor, msg, sess, pending, raw, s):
        return answer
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
        items, _ = await scoped_items(rt, actor, s, raw)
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
    if answer := await interpreter.resume(rt, actor, msg, sess, pending, raw, s):
        return answer
    if answer := await relations.dialog(rt, actor, msg, sess, s, pending):
        return answer
    if old_kind == "routine" and (answer := await habits.detail_reply(rt, actor, msg, sess, s, pending)):
        return answer
    if (
        pending.get("type") == "habit_save"
        and s in {"ja", "nein", "yes", "no"}
        and (answer := await habits.handle(rt, actor, msg, sess, s, (), pending))
    ):
        return answer
    mobile = people.MobileQuery.parse(s)
    if mobile.foreign() and (
        mobile.kind
        or mobile.metric in {"battery", "charging", "dnd"}
        and re.search(r"\b(?:ladestand|ladezustand|akku\w*|batterie\w*|battery|charging|dnd)\b", s)
        or people.PRIVATE_STATUS.search(s)
    ):
        raise Rejected("mobile_private")
    if (mobile.local_only() or mobile.continues(sess)) and not re.search(
        r"\b(?:timer|erinnere|erinnerung|remind|reminder|zustellen|zustellung)\b", s
    ):
        rt.note("personal_device")
        if encyclopedia.SEARCH.fullmatch(s):
            return msg.reply("research_private")
        if mobile.foreign():
            raise Rejected("mobile_private")
        result = await people.answer(rt, actor, msg, sess, s, (), query=mobile)
        if result:
            return result
        if mobile.own and mobile.metric == "battery" and not mobile.foreign():
            # Only the existing identity-bound 0.1.x sensor mapping may handle this fallback.
            items, _ = await scoped_items(rt, actor, s, raw)
            mapped = (
                "mein " + ("tablet" if mobile.kind == "tablet" else "handy")
                if msg.lang == "de"
                else "my " + mobile.kind
            )
            return await checked_search(
                rt, actor, query(rt, actor, msg, sess, mapped + " battery", "battery", items)
            )
        raise Rejected("device_binding" if mobile.own else "mobile_private")
    if not pending and not mobile.kind and not mobile.metric and not mobile.own:
        if lamp := live_questions.named_light(rt, actor, raw, s):
            # The exact index contains inaccessible devices too. The read uses
            # require(fresh=True) and the standard account and revision check.
            async def exact_state():
                guard_exact(rt, actor, lamp.name, 1)
                return sensor_reply(rt, actor, msg, sess, [lamp], "")

            answer = await checked_search(rt, actor, exact_state())
            trace_data.record(authorized_candidates=1)
            rt.note("state", count=1)
            return answer
    if form := narrative(s, previous_creative):
        if PERSONAL.search(raw):
            raise Rejected("general_topic")
        return await creative_reply(rt, actor, msg, sess, raw, form, previous_creative)
    if answer := await encyclopedia.handle(rt, actor, msg, sess, raw, s, pending):
        return answer
    if answer := await habits.list_reply(rt, actor, msg, s):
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
    if pending.get("type") == "plan_intent" and s in {
        "nur den plan abbrechen",
        "nur abbrechen",
        "cancel only",
        "jetzt ausschalten",
        "sofort ausschalten",
        "switch off now",
    }:
        if not equipment.plain_choice(raw) or actor.shared:
            raise Rejected("denied")
        target = pending["target"]
        key = target[0]
        row = rt.planner.tasks.get(key)
        if not row or row["owner"] != actor.key or plan_stamp(key, row) != target:
            raise Rejected("targets_changed")
        (item,) = restore_items(rt, actor, [(row["entity"], row["identity"])], 2)
        await rt.planner.cancel(key, "cancelled", actor, expected=target, expires=pending["expires"])
        if s in {"jetzt ausschalten", "sofort ausschalten", "switch off now"}:
            return await operate(rt, actor, msg, sess, [item], "off")
        return msg.reply("plan_cancelled", name=item.name, when=date_text(row["due"]))
    # A missing device binding is not an invitation to guess the current
    # state in a model. Revocation also clears the conversation references.
    if not pending and (old_kind not in {"control", "read"} or previous):
        if abilities.level_question(s) in {"kelvin", "brightness", "volume"} or live_questions.light_metric(
            s, rt.catalog.exact_names
        ):
            raise Rejected("which_target")
    if (
        old_kind in {"general", "creative"}
        and not (VERB.match(s) or BLOCK.search(s) or PRIVATE.search(s))
        and any(
            o.intent in {interpreter.Goal.STORY, interpreter.Goal.FOLLOW}
            for o in interpreter.choices(s, old_kind)
        )
    ):
        if answer := await interpreter.interpret(rt, actor, msg, sess, raw, s, old_kind):
            return answer
    if (
        old_kind in {"control", "read"}
        and not previous
        and (
            metric := abilities.level_question(s)
            or (not pending and live_questions.light_metric(s, rt.catalog.exact_names))
        )
    ):
        if len(old_ids) != 1:
            raise Rejected("which_target")
        (item,) = restore_items(rt, actor, old_ids)
        if metric == "percentage":
            if old_action in {"level", "brightness", "brightness_kelvin"} or old_role == "brightness":
                metric = "brightness"
            elif old_action in {"volume", "step"} or old_role == "volume":
                metric = "volume"
            else:
                raise Rejected("which_target")
        rt.note("read", metric)
        trace_data.record(follow_up=old_kind, mapping="local", ability=metric)
        reply = abilities.live_level(msg, item, rt.hass.states.get(item.entity_id), metric)
        # Keep the verified device but no earlier action to repeat in a new room.
        sess.kind, sess.ids, sess.role = old_kind, old_ids, metric
        return reply
    if not pending and (request := live_questions.room_question(rt.hass, s, previous)):
        room, role, follow, wording = request
        if follow:
            valid_refs(rt, actor, previous)
        _, areas, floors = where(rt, actor, wording, ())
        if areas != {room} or floors:
            raise Rejected("ask_location")
        items, _ = await scoped_items(rt, actor, wording, wording, narrow=True)
        return await checked_search(rt, actor, query(rt, actor, msg, sess, wording, role, items, previous))
    if old_kind == "conversion" and re.match(
        r"^(?:und|and|mach das|das gleiche|dasselbe|do the same|wie |what )", s
    ):
        if result := local_answer(raw, msg, sess):
            rt.note("calculation_or_clock")
            return result
    if re.match(r"^(?:erinnere? mich|erinnerung|remind me|reminder) in ", s):
        if answer := unit_dialog.reminder(rt, actor, msg, sess, raw, s):
            return answer
    unit_typo = spoken.uncertain_unit(s, rt.catalog.exact_names)
    if unit_typo or re.search(
        r"\b(?:timer (?:fuer|for|auf)|in|nach|after) [a-z0-9]+(?: an| ein| aus)?$", s
    ):
        if answer := unit_dialog.begin(rt, actor, msg, sess, raw, s, old_kind, old_ids, unit_typo):
            return answer
    if unit_typo:
        raise Rejected("unit_unclear")
    if (
        not pending
        and old_kind == "job"
        and len(old_ids) == 1
        and (actor.owner or actor.personal)
        and not rt.catalog.over_limit
        and "timer" not in rt.catalog.exact_names
        and is_timer_withdrawal(raw, s)
    ):
        return await rt.scheduler.withdrawal_end(actor, msg, sess, old_ids[0])
    if variant := conversational_job(raw, s, old_kind == "job" and bool(old_ids), rt.catalog.exact_names):
        phrasing, request, bind_previous = variant
        if bind_previous and (
            old_kind != "job" or not old_ids or rt.db.jobs.get(old_ids[0], {}).get("kind") != "timer"
        ):
            raise Rejected("no_job")
        if phrasing != s or request != raw or bind_previous:
            rt.note("job")
            return await rt.scheduler.handle_request(
                actor, msg, request, phrasing, session=sess, reference=old_ids[0] if bind_previous else None
            )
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
    if s in GREETINGS:
        rt.note("greeting")
        return msg.read_reply("greeting")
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
    if pending.get("type") == "room_read" and ROOM_READ.fullmatch(s):
        read_items = restore_items(rt, actor, pending["read_ids"])
        if any(i.area != pending["area"] for i in read_items):
            raise Rejected("denied")
        return sensor_reply(rt, actor, msg, sess, read_items, "")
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
            # A device may keep its identity while a name, room or competing
            # alias changes. An old label must never bind to a new selection.
            if pending["action"] and pending.get("catalog") != rt.catalog.selection_version:
                raise Rejected("targets_changed")
            # Accept a courteous ending only for an exact, offered light area.
            # The entire room itself must be free of conditional/negative words.
            area = re.fullmatch(
                r"((?:die|das|die lampe|die leuchte|das licht) (?:im|in der|in dem) .+) haette ich gerne?",
                s,
            )
            choice = s
            if (
                area
                and pending["action"]
                and equipment.plain_choice(raw)
                and equipment.offered_light(pool, area[1])
                and spoken.preserved(s, area[1], rt.catalog.exact_names)
            ):
                choice = area[1]
            selected = equipment.choose(pool, choice, write=bool(pending["action"]), raw=raw)
            if selected and (not pending["action"] or "?" not in raw and not BLOCK.search(choice)):
                if pending["action"]:
                    return await operate(
                        rt, actor, msg, sess, [selected], pending["action"], pending["pct"]
                    )
                return sensor_reply(rt, actor, msg, sess, [selected], pending["role"])
            sess.pending = pending
            return msg.reply("choose", ask=True, names=equipment.source_labels(pool))
    manual = spoken.manual(
        raw, rt.catalog.exact_names, continuation=old_kind == "control" and len(old_ids) == 1
    )
    if not pending and old_kind not in {"plan", "unconfirmed"} and not rt.catalog.over_limit:
        previous_light = old_ids[0] if old_kind == "control" and len(old_ids) == 1 else None
        if (actor.owner or actor.personal) and (
            request := light_phrases.addressed_light(raw, s, rt.catalog, previous_light)
        ):
            target, action = request
            (item,) = restore_items(rt, actor, (target,), 2)
            rt.note("control", count=1)
            return await operate(rt, actor, msg, sess, [item], action, retry=retry)
        if value := light_phrases.lower_level(raw, s, rt.catalog, previous_light):
            (item,) = restore_items(rt, actor, old_ids, 2)
            rt.note("control", count=1)
            return await operate(rt, actor, msg, sess, [item], "level", value, decrease_only=True)
        if expanded := light_phrases.light_form(raw, s, rt.catalog, previous_light):
            manual = expanded
    if (m := FOLLOW.fullmatch(manual)) and "?" not in raw:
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
        if old_kind != "control":
            action = "on" if m[1] in {"on", "an", "ein"} else "off"
            allowed = await candidates(rt, actor, 2)
            if not allowed:
                return msg.reply("which_target", ask=True)
            return abilities.missing_target(rt, actor, msg, sess, allowed, action, None)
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
    if result := local_answer(raw, msg, sess):
        rt.note("calculation_or_clock")
        return result
    items, scope = await scoped_items(rt, actor, s, raw, narrow=not pending)
    if result := await habits.handle(rt, actor, msg, sess, s, items, pending):
        return result
    if result := await people.answer(rt, actor, msg, sess, s, items, pending, query=mobile):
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
            if memory.rows(rt, actor) or rt.db.has_aliases
            else []
        )
        if exact:
            return sensor_reply(rt, actor, msg, sess, exact, "")
    counted = inventory(s)
    if counted and counted.corrected:
        trace_data.record(mapping="local_count")
    count_follow = sess.recall("count") and re.fullmatch(
        r"(?:und |and )?(?:mit|inklusive|einschliesslich|including|with) (?:den |der |the )?(?:binaersensoren|binary sensors)",
        s,
    )
    control_count = bool(counted and re.search(r"steuer|bedien|schalt|control|operate", s))
    if (
        counted
        and counted.noun in {"entitaeten", "entities"}
        and not control_count
        and not counted.corrected
    ):
        counted = None  # The identity route also explains read access to known entities.
    if counted or count_follow:
        if not actor.users:
            raise Rejected("denied")
        rt.note("count")
        if count_follow or counted.noun in {"binaersensoren", "binary sensors"}:
            binary = sum(i.domain == "binary_sensor" for i in items)
            regular = sum(i.domain == "sensor" for i in items) if count_follow else 0
            sess.remember("count", "sensor")
            return msg.reply("count_binary", total=regular + binary, binary=binary)
        if counted.noun.startswith("sensor"):
            sess.remember("count", "sensor")
            regular = sum(i.domain == "sensor" for i in items)
            binary = sum(i.domain == "binary_sensor" for i in items)
            return msg.reply(
                "count_sensor_types",
                regular=msg.quantity("sensor", regular),
                binary=msg.quantity("binary", binary),
            )
        if counted.noun in {"entitaeten", "entities"} and not control_count:
            return self_reply(rt, actor, msg, "entities", items)
        if control_count:
            devices = [
                i
                for i in items
                if i.physical
                and permitted(rt, actor, i, 2)
                and abilities.inspect_state(i, rt.hass.states.get(i.entity_id))["abilities"]
            ]
            sess.remember("count", "control")
            if counted.noun in {"entitaeten", "entities"}:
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
    if result := await abilities.handle(
        rt, actor, msg, sess, raw, s, items, old_kind, old_ids, pending, form=manual
    ):
        return result
    if result := light_wish(rt, actor, msg, sess, raw, s):
        return result
    command = parse_command(raw, form=manual)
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
        allowed = (
            [i for i in items if permitted(rt, actor, i, 2)]
            if scope == "exact"
            else await candidates(rt, actor, 2)
        )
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
        allowed = await candidates(rt, actor, 2)
        named = re.sub(r"^(?:den|die|das|the) ", "", words(command.target))
        if named in rt.catalog.exact_names and not re.search(r"\b(?:alle|beide|all|both)\b", named):
            hits, _ = await checked_search(rt, actor, target_matches(named, allowed, all_grants(rt)))
            if hits and all(i.domain == "light" for i in hits):
                return await select_control(
                    rt, actor, msg, sess, hits, False, command.action, None, retry=retry
                )
        return await propose(rt, actor, msg, sess, command, allowed)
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
    if (
        VERB.match(s)
        or BLOCK.search(s)
        and not QUESTION.match(s)
        and not (
            "haette ich gern" in s
            and subject(spoken.measurement(s, rt.catalog.exact_names))
            in {"temperature", "humidity", "carbon_dioxide"}
        )
    ):
        raise Rejected("unsupported")
    if re.search(r"\b(gestern|yesterday|letzte woche|last week)\b", s) and subject(s) != "energy":
        raise Rejected("historical")
    if s.startswith(("warum ist", "wieso ist", "why is")) and re.search(r"\b(an|ein|on|off|aus)\b", s):
        if label := read_target(s.split(" ", 1)[1]):
            matches, _ = await checked_search(rt, actor, target_matches(label, items, all_grants(rt)))
            if len(matches) == 1:
                return Reply(reading(rt, actor, msg, matches[0], "") + " " + msg.say("no_cause"))
        return msg.reply("no_cause")
    target = spoken.state_target(s, rt.catalog.exact_names) or read_target(s)
    if target is not None:
        if (
            target in {"sie", "er", "die", "es", "das", "it", "ihn"}
            and old_kind in {"control", "read"}
            and len(old_ids) == 1
            and not rt.catalog.exact_names.get(target)
        ):
            prior = restore_items(rt, actor, old_ids)
            if prior[0].domain in {"light", "switch", "fan", "media_player"}:
                rt.note("state")
                return sensor_reply(rt, actor, msg, sess, prior, "")
        guard_exact(rt, actor, target, 1)
        pool, _ = await checked_search(rt, actor, target_matches(target, items, all_grants(rt)))
        learned = await checked_search(rt, actor, learned_targets(rt, actor, target, items))
        pool = list(dict.fromkeys((*pool, *learned)))
        rt.note("state", count=len(pool))
        return sensor_reply(rt, actor, msg, sess, pool, "")
    read_text = spoken.measurement(s, rt.catalog.exact_names)
    # Exact IDs are constraints. An unrecognized or revoked ID can never be
    # broadened into a whole-house measurement or passed to a model.
    if (
        re.search(r"\bsensor\.", raw, re.I)
        and not (msg.lang == "en" and re.search(r"\bwas\b", read_text))
        and not re.search(r"\b(?:gestern|heute|yesterday|today|wann|when|war|were|letzte\w*)\b", read_text)
    ):
        links = re.findall(r"(?<![\w.])sensor\.[a-z0-9_]+(?!\w)", raw, re.I)
        if len(links) != 1 or len(re.findall(r"\bsensor\.", raw, re.I)) != 1:
            raise Rejected("no_source")
        item = rt.catalog.live(links[0].lower())
        if not item or not permitted(rt, actor, item, 1, fresh=True):
            raise Rejected("read_grant_missing")
        info = description(item, effective(rt, item), rt.hass.states.get(item.entity_id))
        if info.role in {"temperature", "humidity", "carbon_dioxide"}:
            specified = subject(read_text.replace(words(item.entity_id), ""))
            if specified and specified != info.role:
                raise Rejected("no_source")
            return await checked_search(
                rt, actor, query(rt, actor, msg, sess, read_text, info.role, [item], previous)
            )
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
        role = subject(read_text)
        if (
            previous
            and not role
            and re.fullmatch(
                r"(?:derselbe (?:messwert|wert)(?: aber)?|was haben wir(?: dagegen)?|how about|what about) (?:im|in der|in the|in) (.+?)(?: instead)?",
                read_text,
            )
        ):
            if any(i.area and (" " + words(i.area) + " ") in " " + read_text + " " for i in items):
                role = previous[0]
        if re.search(r"nicht erreichbar|unavailable devices|devices.*offline|devices.*unreachable", s):
            role = "availability"
        if role or previous or re.fullmatch(r"(?:und )?um wie viel(?: grad)?", s):
            try:
                result = await checked_search(
                    rt, actor, query(rt, actor, msg, sess, read_text, role, items, previous)
                )
            except Rejected as err:
                if err.key != "ask_location":
                    raise
                sess.pending = {"type": "location", "role": role or previous[0]}
                return msg.reply("ask_location", ask=True)
            if result is not None:
                return result
    if people.companion_mentioned(
        rt, s, exclude_owner=actor.key, user=actor.users[0] if actor.users else None
    ):
        raise Rejected("mobile_private")
    if (
        re.search(r"\b(?:abbruch|stornierung|abbrechen|cancel|cancellation)\b", s)
        and re.search(r"\b(?:planung|plan|zeitauftrag|schaltung|schedule)\b", s)
        and ("?" in raw or QUESTION.match(s))
    ):
        return msg.reply("plan_cancel_help")
    # Keep unresolved household operations out of the free-form knowledge model.
    if re.search(
        r"\b(?:schalt\w*|einschalt\w*|ausschalt\w*|leiser|lauter|heller|dunkler|percent|prozent|turn|switch|quieter|louder|dimmer|brighter)\b|%",
        raw,
        re.I,
    ) and any(w in rt.catalog.exact_names for w in s.split()):
        return msg.reply("hypothetical")
    if old_kind == "mobile" and people.unresolved_follow(s, mobile.metric):
        raise Rejected("mobile_private")
    if result := await creative_reply(rt, actor, msg, sess, raw, s, previous_creative):
        return result
    if (intent := social(s)) and intent != "joke":
        rt.note("social")
        if intent == "greeting":
            return msg.read_reply("greeting")
        key = "social_" + intent
        if sess.sequence % 2 == 0 and key + "_alt" in msg.table:
            key += "_alt"
        return msg.read_reply(key)
    if (
        mobile.local_only()
        or (mobile.kind and not general)
        or people.PRIVATE_STATUS.search(s)
        and PERSONAL.search(raw)
    ):
        raise Rejected("mobile_private")
    if result := await interpreter.interpret(rt, actor, msg, sess, raw, s, old_kind):
        return result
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
            return Reply(text, ask, completed_read="local_model")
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
