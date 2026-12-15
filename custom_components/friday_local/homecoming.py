"""Private questions about a particular civil day. Reuse the routine consent and job limits."""

import re
from datetime import datetime
from time import time

from homeassistant.util.dt import get_default_time_zone

from . import arrival, habits, retrospect, trace_data
from .model import Rejected, words

HOME = re.compile(
    r"\b(?:nach hause|nachhause|zu hause|zuhause|daheim|heim(?:gekommen|kehr)?|heimgekehrt|ankunft)\b"
)
DATE_WORD = re.compile(r"\b(?:gestern|heute|vorgestern)\b")
TERMS = frozenset(
    "wann um wie viel wieviel uhr welcher uhrzeit zu bin habe war kam ich an meine ankunft "
    "heimkehr nach hause nachhause zuhause daheim heim angekommen heimgekommen heimgekehrt gekommen "
    "gestern heute vorgestern am datum wieder zurueck zuletzt erste letzte ersten letzten mal "
    "denn genau sag sage mir weisst du kannst sagen koenntest noch bitte zurueckgekommen".split()
)


def dated(raw, text):
    if not HOME.search(text) or habits.ROUTINE.search(text):
        return False
    if not re.search(r"\b(?:wann|uhrzeit|uhr|ankunft|heimkehr)\b", text):
        return False
    if not (dates := DATE_WORD.findall(text)) and not retrospect.DATE.search(raw):
        return False
    if re.search(r"\b(?:timer|weck\w*|erinner\w*|benachrichtig\w*)\b", text):
        return False
    if not ({"ich", "meine"} & set(text.split())):
        raise Rejected("denied")
    if len(dates) + len(retrospect.DATE.findall(raw)) != 1 or retrospect.HOURS.search(raw):
        raise Rejected("history_limit")
    # Consume the entire subject. A second person's name, comparison, or an extra
    # device cannot be discarded just because the sentence also mentions "ich".
    tokens = words(retrospect.DATE.sub("datum", raw)).split()
    if any(w not in TERMS for w in tokens):
        raise Rejected("denied")
    return True


def fetch(hass, sources, start, end):
    """Only on the Recorder executor. A prior state alone can never prove a return."""
    from .recorder_rows import transitions

    count = 0
    evidence = []
    for key, created, platform, ttl in sources:
        rows = transitions(hass, key, created, start, end, 10000 // len(sources))
        count += len(rows)
        fixes = arrival.fixes(rows, platform, ttl)
        # Discard ancient prior observations. Do not silently bridge long recording gaps.
        validated = []
        previous = None
        for stamp, state, edge in fixes:
            valid_edge = bool(edge and previous is not None and 0 < stamp - previous <= ttl)
            validated.append((stamp, state, valid_edge))
            previous = stamp
        evidence.append((validated, ttl))
    if not count:
        raise Rejected("history_empty")
    events = arrival.transitions(evidence)
    moments = sorted({t for t, state in events if state == "home" and start <= t < end})
    if not moments:
        raise Rejected("arrival_no_edge")
    return {"moments": moments[:8], "truncated": len(moments) > 8, "row_count": count}


async def answer(rt, actor, msg, raw):
    if actor.shared or not (actor.owner or actor.personal):
        raise Rejected("denied")
    if "personal" not in habits.scopes(rt, actor.key):
        raise Rejected("habits_off")
    zone = get_default_time_zone()
    period = retrospect.windows(raw, time(), rt.settings["history_days"], "arrival", comparison=False)[0]
    day = datetime.fromtimestamp(period[0], zone).date()
    if day.isoformat() in habits.own(rt, actor.key).get("habit_exclusions", ()):
        raise Rejected("arrival_excluded")
    person, _ = arrival.binding(rt, actor)
    rt.note("history")
    data = await habits.estimate(rt, actor, person, "arrival", "", False, False, period=period)
    if "personal" not in habits.scopes(rt, actor.key) or zone != get_default_time_zone():
        raise Rejected("targets_changed")
    times = list(
        dict.fromkeys(datetime.fromtimestamp(t, zone).strftime("%H:%M %Z") for t in data["moments"])
    )
    trace_data.record(result_count=len(times))
    return msg.reply(
        "arrival_observed",
        day=day.strftime("%d.%m.%Y"),
        times=", ".join(times),
        more=msg.say("arrival_more") if data["truncated"] else "",
    )
