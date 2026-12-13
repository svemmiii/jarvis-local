"""One missing or malformed unit. Never retain or replay the user's command."""

import re
from time import monotonic

from . import abilities, spoken, trace_data
from .access import check_actor, require
from .delivery import authorized_scope
from .durations import SMALL
from .durations import UNITS as TIME_WORDS
from .intents import BLOCK, MULTI, clean
from .model import Rejected, words
from .plans import TEMPORAL, stamp
from .schedule import job_binding, reminder_guard

# Only complete imperatives with one integer and one (possibly empty) unit.
_AMOUNT = r"(?P<count>[0-9]{1,6}|[a-z]+)(?: (?P<unit>[a-z]+(?: [a-z]+)?))?"
_TARGET = r"(?P<target>.+?)"
SETTING = re.compile(
    r"(?P<verb>stelle?|setze?|dimme?|mache?|set|dim) " + _TARGET + r" (?:auf|to) " + _AMOUNT
)
FINAL_SETTING = re.compile(_TARGET + r" auf " + _AMOUNT + r" (?P<verb>stellen|einstellen|setzen|dimmen)")
PROPERTY = re.compile(
    r"(?:(?:die|the) )?(?P<property>helligkeit|farbtemperatur|brightness|colou?r temperature) "
    r"(?:von|vom|of) (?P<name>.+)"
)
TIMER = re.compile(
    r"(?:(?:stelle?|starte?|setze?|set|start|create) (?:mir )?(?:einen |den |a |the )?)?"
    r"timer (?:fuer|auf|for) " + _AMOUNT
)
DELAY_DE = re.compile(
    r"(?:schalte?|mache?|knipse?) " + _TARGET + r" (?:in|nach) " + _AMOUNT + r" (?P<action>an|ein|aus)"
)
DELAY_EN = re.compile(r"(?:turn|switch) " + _TARGET + r" (?P<action>on|off) (?:in|after) " + _AMOUNT)
SECONDS = {
    word: factor
    for factor, labels in (
        (1, "sekunde sekunden second seconds"),
        (60, "minute minuten minutes"),
        (3600, "stunde stunden hour hours"),
        (86400, "tag tage tagen day days"),
    )
    for word in labels.split()
}
UNITS = {"brightness": {"prozent", "percent"}, "kelvin": {"kelvin", "k"}}
ANSWER = re.compile(r"(?:(?P<count>[0-9]{1,6}|[a-z]+) )?(?P<unit>[a-z]+)")


# Match the prefix on the original utterance so the payload retains spelling
# and case. A separate marker is mandatory when the unit is not yet known.
REMINDER = re.compile(
    r"(?:(?:hey\s+)?friday[,\s]+)?(?:(?:bitte|please)\s+)?"
    r"(?:(?P<de>erinnere?\s+mich|erinnerung)|remind\s+me|reminder)"
    r"\s+(?:(?:bitte|please)\s+)?in\s+(?P<count>[0-9]{1,6}|[a-zäöüß]+)"
    r"(?:\s+(?P<unit>[a-zäöüß]+(?:\s+[a-zäöüß]+)?))??"
    r"\s+(?P<marker>an|daran|to)\s+(?P<body>.+)",
    re.I,
)


def reminder(rt, actor, msg, sess, raw, s):
    if (
        not (actor.owner or actor.personal)
        or len(raw) > 360
        or "?" in raw
        or BLOCK.search(s)
        or MULTI.search(s)
    ):
        return None
    match = REMINDER.fullmatch(raw.strip())
    if not match or (match["marker"].lower() == "to") == bool(match["de"]):
        return None
    token = words(match["count"])
    value = amount(token)
    unit = words(match["unit"] or "")
    labels = spoken.unit_candidates(unit)
    if unit and (not labels or not labels <= SECONDS.keys()):
        return None
    if not value or not unit and token in {"a", "an", "ein", "eine", "einer", "einem", "einen"}:
        return None
    # Keep a time typo separate from a competing time, event or command.
    # An ambiguous remainder cannot be revived by a one-word correction.
    body = match["body"].strip(" ,.:")
    if (
        not words(body)
        or len(body.encode()) > 256
        or any(ord(c) < 32 for c in body)
        or TIME_WORDS.search(body)
        or TEMPORAL.search(words(body))
        or re.search(r"\b(?:in|after|nach|at|um|bis|timer|reminder|erinnerung)\b", words(body))
        or re.match(r"^(?:an|daran|to|statt|rather)\b", words(body))
        or spoken.uncertain_unit("in " + words(body), ())
    ):
        raise Rejected("unit_unclear")
    reminder_guard(raw)
    return open_slot(rt, actor, msg, sess, "reminder", value, bool(unit), body=body)


def amount(text):
    return int(text) if text.isascii() and text.isdecimal() else SMALL.get(text)


def target(rt, actor, term, old, ids):
    """Only one exact, independently granted address can remain live across turns."""
    from .memory import matching

    label = re.sub(r"^(?:die|das|der|den|the) ", "", term)
    exact = rt.catalog.exact_names.get(label, set())
    if term != label and rt.catalog.exact_names.get(term, set()) - exact:
        return None
    if label in {"it", "es", "sie", "ihn", "die", "das"}:
        if exact or old != "control" or len(ids) != 1:
            return None
        item = rt.catalog.items.get(ids[0][0])
        if not item or item.identity != ids[0][1]:
            raise Rejected("targets_changed")
    elif len(exact) == 1 and not re.search(r"\b(?:alle|beide|all|both|minus|plus|negative)\b", label):
        item = rt.catalog.items[next(iter(exact))]
    else:
        return None
    # A personal alias must not silently lose to an entity name or pronoun.
    matching(rt, actor, term, [item])
    require(rt, actor, item, 2)
    return item


def setting_target(rt, actor, match, op, old, ids):
    """An explicit property constrains the unit and never resolves a second name."""
    term = match["target"]
    if match["verb"].startswith("dim") and op != "brightness":
        return None
    if not (prop := PROPERTY.fullmatch(term)):
        return target(rt, actor, term, old, ids)
    brightness = prop["property"] in {"helligkeit", "brightness"}
    if brightness != (op == "brightness"):
        return None
    full = re.sub(r"^(?:die|the) ", "", term)
    if term in rt.catalog.exact_names or full in rt.catalog.exact_names:
        return None
    item = target(rt, actor, prop["name"], old, ids)
    if item:
        from .memory import matching

        matching(rt, actor, term, [item])
    return item


def question(msg, sess, slot):
    sess.pending = slot
    item = slot["item"]
    return msg.reply("unit_" + slot["op"], ask=True, name=item.name if item else "", value=slot["value"])


def begin(rt, actor, msg, sess, raw, s, old, ids, typo):
    if (
        len(raw) > 250
        or not (actor.owner or actor.personal)
        or not re.fullmatch(r"[a-zA-ZäöüÄÖÜß0-9\s]+[.!]?", raw.strip())
        or BLOCK.search(s)
        or MULTI.search(s)
    ):
        return None
    setting = (SETTING.fullmatch(s) or FINAL_SETTING.fullmatch(s)) if typo else None
    timer = TIMER.fullmatch(s)
    match = setting or timer or DELAY_DE.fullmatch(s) or DELAY_EN.fullmatch(s)
    if not match or bool(match["unit"]) != typo:
        return None
    value = amount(match["count"])
    if value is None:
        return None
    labels = spoken.unit_candidates(match["unit"]) if typo else set()
    if typo and not labels:
        return None
    item = None
    if timer or not setting:
        if not labels <= SECONDS.keys() or not value:
            return None
        if timer:
            authorized_scope(rt, actor, "timer")
            op = "timer"
        else:
            op = "off" if match["action"] in {"aus", "off"} else "on"
    elif labels <= {"prozent", "percent", "percentage"} and 0 <= value <= 100:
        op = "brightness"
    elif labels == {"kelvin"}:
        op = "kelvin"
    else:
        return None
    if not timer:
        item = (
            setting_target(rt, actor, match, op, old, ids)
            if setting
            else target(rt, actor, match["target"], old, ids)
        )
        if not item or item.domain not in ({"light"} if setting else {"light", "fan", "switch"}):
            return None
        try:
            abilities.build(rt, actor, item, op, value if setting else None)
        except Rejected as exc:
            if exc.key != "kelvin_bounds":
                raise
            attrs = rt.hass.states.get(item.entity_id).attributes
            return msg.reply(
                "kelvin_range", low=attrs["min_color_temp_kelvin"], high=attrs["max_color_temp_kelvin"]
            )
    if item and any(row["entity"] == item.entity_id for row in rt.planner.tasks.values()):
        raise Rejected("plan_conflict")
    return open_slot(rt, actor, msg, sess, op, value, typo, item=item)


def open_slot(rt, actor, msg, sess, op, value, typo, *, item=None, body=None):
    rt.note("unit")
    trace_data.record(operation=op, parameter_check="unit_missing" if not typo else "unit_unclear")
    slot = {
        "type": "unit",
        "op": op,
        "value": value,
        "item": item,
        "expires": monotonic() + 30,
        "catalog": rt.catalog.selection_version if item else None,
        "stamp": stamp(rt.hass.states.get(item.entity_id)) if item else None,
    }
    if op in {"timer", "reminder"}:
        slot["delivery"] = job_binding(rt, actor, op)
    if op == "reminder":
        slot["body"] = body
    return question(msg, sess, slot)


async def resume(rt, actor, msg, sess, slot, raw, s):
    if slot.get("type") != "unit":
        return None
    again = s in {"ja", "yes", "ok", "okay"} or (s.isdecimal() and "%" not in raw)
    # Inspect the original spelling. Normalization alone would lose signs,
    # decimal marks, punctuation, and the % character.
    answer = clean(raw.replace("%", " prozent "))
    match = ANSWER.fullmatch(answer)
    label = match["unit"] if match else ""
    known = label in SECONDS or label in UNITS["brightness"] or label in UNITS["kelvin"]
    if BLOCK.search(s) or MULTI.search(s) or "?" in raw:
        if known or re.match(r"^(?:nicht|nein|no|not|doch nicht)\b", s):
            trace_data.record(slot_reason="cancelled")
            return msg.reply("cancelled")
        return None
    if not again and not known:
        if (
            match
            and (match["count"] is None or amount(match["count"]) is not None)
            and (spoken.unit_candidates(label) or amount(label) is not None)
        ):
            again = True
        else:
            return None
    op, item, value = slot["op"], slot["item"], slot["value"]

    def guard():
        if monotonic() >= slot["expires"]:
            raise Rejected("no_pending")
        if item:
            if rt.catalog.selection_version != slot["catalog"]:
                raise Rejected("targets_changed")
            require(rt, actor, item, 2)
            if slot["stamp"] != stamp(rt.hass.states.get(item.entity_id)):
                raise Rejected("targets_changed")
            if any(row["entity"] == item.entity_id for row in rt.planner.tasks.values()):
                raise Rejected("plan_conflict")
        else:
            authorized_scope(rt, actor, op)

    await check_actor(rt, actor)
    guard()
    rt.note("unit")
    if again:
        if not item and slot["delivery"] != job_binding(rt, actor, op):
            raise Rejected("job_route_changed")
        if s.isdecimal() and (amount(s) != value or not re.fullmatch(r"[0-9]+[.!]?", raw.strip())):
            raise Rejected("unit_unclear")
        return question(msg, sess, slot)
    if (
        not re.fullmatch(r"[a-zA-ZäöüÄÖÜß0-9%\s]+[.!]?", raw.strip())
        or match["count"]
        and amount(match["count"]) != value
        or label not in UNITS.get(op, SECONDS)
    ):
        raise Rejected("unit_unclear")
    trace_data.record(slot_reason="answered", selection="resumed", operation=op, parameter_check="valid")
    if op in UNITS:
        return await abilities.send(rt, actor, msg, sess, item, op, value, guard=guard)
    total = value * SECONDS[label]
    if op in {"timer", "reminder"}:
        return await rt.scheduler.create_after_unit(actor, msg, sess, slot, total, guard)
    return await rt.planner.add(actor, item, op, "delay", total, msg, sess, guard=guard)
