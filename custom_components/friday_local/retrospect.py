"""Bounded HA Recorder queries. No second database or persistent historic values."""

import asyncio
import re
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from time import monotonic

from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.recorder import get_instance
from homeassistant.util.dt import get_default_time_zone

from . import selection, trace_data
from .access import check_actor, require
from .durations import integer
from .intents import search_items
from .metadata import HOME, OUTDOOR, alternate_site, contains, description, known_rooms, subject, tags
from .model import Rejected, words
from .plans import civil
from .policy import effective
from .readings import numeric

HISTORY = re.compile(
    r"\b(?:war\w*|wurde\w*|gestern|vorgestern|yesterday|was|were|has been|did|durchschnitt\w*|mittlere\w*|average|mean|maximal\w*|minimal\w*|maximum|minimum|hoechst\w*|niedrigst\w*|highest|lowest|zuletzt|last|letzte\w*)\b"
)
OP = {
    "last": r"wann|zuletzt|when|last change",
    "duration": r"wie lange|wie lang|how long|dauer|duration",
    "min": r"minimal|mindestens|minimum|niedrigst|kaeltest|coldest|lowest",
    "max": r"maximal|maximum|hoechst|waermst|highest|warmest|hottest",
    "mean": r"durchschnitt|mittel|mean|average|waermer als|kaelter als|warmer than|colder than",
}
DAY = re.compile(
    r"\b(?:gestern|vorgestern|heute|yesterday|today|day before yesterday|letzte\w*|last|am \d+)\b"
)
POINT = re.compile(r"\b(?:um|at)\s+(\d{1,2}):(\d{2})(?:\s*Uhr)?\b", re.I)
DATE = re.compile(r"\b(?:(\d{4})-(\d{2})-(\d{2})|(\d{1,2})\.(\d{1,2})\.(\d{4}))\b")
HOURS = re.compile(
    r"\b(?:von|zwischen|from|between)\s+(\d{1,2}):(\d{2})\s+(?:bis|und|to|and)\s+(\d{1,2}):(\d{2})\b", re.I
)


def windows(raw, now, days, op, *, comparison=True):
    parts = re.split(
        r"\b(?:als|than|verglichen mit|im vergleich zu|compared to|compared with|versus|vs)\b",
        raw,
        flags=re.I,
    )
    if len(parts) != 1:
        if not comparison or len(parts) != 2 or op == "last":
            raise Rejected("history_limit")
        left, right = [windows(part, now, days, op, comparison=False)[0] for part in parts]
        # Use the same elapsed time on both sides, including on DST days.
        span = min(left[1] - left[0], right[1] - right[0])
        return [(a, a + span) for a, _ in (left, right)]
    zone = get_default_time_zone()
    today = datetime.fromtimestamp(now, zone).date()
    text = words(raw)
    if re.search(r"\b(?:morgen|tomorrow|naechste\w*|next|woche|monat|week|month)\b", text):
        raise Rejected("history_limit")
    if m := re.search(r"\b(?:letzte[nr]?|last) (\w+) (stunden?|hours?|tage?[n]?|days?)\b", text):
        count = integer(m[1])
        if not count:
            raise Rejected("history_limit")
        delta = count * (3600 if m[2].startswith(("stund", "hour")) else 86400)
        if delta > days * 86400:
            raise Rejected("history_limit")
        return [(now - delta, now)]
    day = today
    if m := DATE.search(raw):
        try:
            day = date(*map(int, m.groups()[:3] if m[1] else reversed(m.groups()[3:])))
        except ValueError as exc:
            raise Rejected("history_limit") from exc
    elif "gestern" in text or "yesterday" in text:
        day -= timedelta(days=2 if "vorgestern" in text or "day before yesterday" in text else 1)
    elif not re.search(r"\b(?:heute|today)\b", text) and not HOURS.search(raw):
        if op == "last":
            return [(now - days * 86400, now)]
        raise Rejected("history_limit")
    start, end = civil(day, 0, 0), civil(day + timedelta(days=1), 0, 0)
    if op == "point" and (point := POINT.search(raw)):
        start = civil(day, int(point[1]), int(point[2]))
        end = start + 0.000001
    elif clock := HOURS.search(raw):
        start, end = civil(day, int(clock[1]), int(clock[2])), civil(day, int(clock[3]), int(clock[4]))
    elif ":" in raw or len(DATE.findall(raw)) > 1:
        raise Rejected("history_limit")
    if day < today - timedelta(days=days) or start >= min(end, now):
        raise Rejected("history_limit")
    if re.search(r"\b(?:heute|today)\b", text) and re.search(r"\b(?:gestern|yesterday)\b", text):
        raise Rejected("history_limit")
    return [(start, min(end, now))]


@dataclass(frozen=True, slots=True)
class Result:
    value: float
    stamp: float | None
    coverage: float
    unit: str
    count: int
    suspect: bool = False


def aggregate(rows, start, end, op, unit, wanted, role=""):
    suspect = False
    covered = total = 0.0
    best = at = None
    for ix, (t, v, u) in enumerate(rows):
        if t >= end:
            break
        until = min(end, rows[ix + 1][0] if ix + 1 < len(rows) else end)
        span = max(0, until - max(start, t))
        if v in {"unknown", "unavailable", "", "None"} or not span:
            continue
        if op in {"duration", "last"}:
            if v not in {"on", "off", "open", "closed"}:
                continue
            covered += span
            if (v in ("on", "open")) == wanted:
                total += span
                if t >= start:
                    at = t
            continue
        x = numeric(v)
        if x is None or role in {"humidity", "battery"} and not 0 <= x <= 100:
            continue
        suspect |= role == "humidity" and x == 0
        if u != unit:
            raise Rejected("history_unit")
        covered += span
        total += span * x
        if best is None or op == "min" and x < best or op == "max" and x > best:
            best, at = x, t if t >= start else None
    if covered <= 0 or op == "last" and at is None:
        raise Rejected("history_empty")
    answer = total / covered if op == "mean" else total if op in {"duration", "last"} else best
    return Result(answer, at if op != "mean" else None, covered / (end - start), unit, len(rows), suspect)


def fetch(hass, eid, created, ranges, op, unit, wanted, role="", budget=10000):
    # All LazyState fields, including attributes, are materialized on the Recorder executor.
    from homeassistant.components.recorder.history import state_changes_during_period

    limit = budget // len(ranges)
    results = []
    for start, end in ranges:
        if created <= 0 or created >= end:
            raise Rejected("history_empty")
        begin = max(created, start)

        def read(a, b, cap, back=False):
            states = state_changes_during_period(
                hass,
                datetime.fromtimestamp(a, UTC),
                datetime.fromtimestamp(b, UTC),
                entity_id=eid,
                descending=back,
                limit=cap,
                include_start_time_state=False,
            )
            return [
                (row.last_updated.timestamp(), row.state, row.attributes.get("unit_of_measurement", ""))
                for row in states.get(eid, [])
            ]

        prior = read(max(created, start - 86400 * 30), start + 0.000001, 1, True) if created < start else []
        samples = read(begin, end, limit - 1)
        if len(samples) >= limit - 1:
            raise Rejected("history_limit")
        results.append(aggregate(prior + samples, start, end, op, unit, wanted, role))
    return results


class RecorderQueries:
    def __init__(self, rt):
        self.rt = rt
        self.jobs = set()

    def finished(self, task):
        self.jobs.discard(task)
        if not task.cancelled():
            task.exception()

    async def read(self, actor, item, ranges, op, wanted, *, budget=10000, role=""):
        rt = self.rt
        await check_actor(rt, actor)
        require(rt, actor, item)
        try:
            db = get_instance(rt.hass)
        except KeyError as exc:
            raise Rejected("history_off") from exc
        if db.entity_filter is not None and not db.entity_filter(item.entity_id):
            raise Rejected("history_empty")
        if len(self.jobs) >= 2:
            raise Rejected("busy")
        reg = er.async_get(rt.hass).async_get(item.entity_id)
        if not reg:
            raise Rejected("denied")
        trace_data.record(stage="recorder", history_op=op, history_windows=len(ranges))
        began = monotonic()
        try:
            task = db.async_add_executor_job(
                fetch,
                rt.hass,
                item.entity_id,
                reg.created_at.timestamp(),
                ranges,
                op,
                item.unit,
                wanted,
                role or item.kind,
                budget,
            )
            self.jobs.add(task)
            task.add_done_callback(self.finished)
            async with asyncio.timeout(5):
                results = await asyncio.shield(task)
        except TimeoutError as exc:
            trace_data.record(timeout_kind="recorder")
            raise Rejected("history_limit") from exc
        except Rejected:
            raise
        except Exception as exc:
            raise Rejected("history_off") from exc
        finally:
            trace_data.record(recorder_ms=round((monotonic() - began) * 1000, 1))
        await check_actor(rt, actor)
        require(rt, actor, item)
        if er.async_get(rt.hass).async_get(item.entity_id) != reg:
            raise Rejected("targets_changed")
        trace_data.record(history_rows=sum(r.count for r in results))
        return results


def clock(ts):
    return datetime.fromtimestamp(ts, get_default_time_zone()).strftime("%d.%m.%Y %H:%M %Z")


async def handle(rt, actor, msg, sess, raw, s, items, old, pending=None, selected=None):
    if pending and pending.get("type") == "history_source" and monotonic() < pending["expires"]:
        chosen = [
            i
            for i in items
            if (i.entity_id, i.identity) in pending["choices"] and s in {words(i.name), words(i.entity_id)}
        ]
        if len(chosen) == 1:
            return await handle(
                rt, actor, msg, sess, pending["raw"], pending["query"], items, "", selected=chosen[0]
            )
    prev = sess.recall("history") if old == "history" else None
    if prev and s in {"wann war das", "wann genau", "zu welcher uhrzeit", "when was that", "at what time"}:
        eid, identity, _ = prev[0]
        item = rt.catalog.live(eid)
        if not item or item.identity != identity:
            raise Rejected("denied")
        require(rt, actor, item)
        sess.kind, sess.ids, sess.action, sess.role = "history", *prev[:3]
        stamp = sess.recall("extreme_time")
        return msg.reply("history_at", time=clock(stamp)) if stamp else msg.reply("history_time_unknown")
    follow = prev and re.fullmatch(
        r"(?:und |and )?(?:gestern|heute|vorgestern|today|yesterday|day before yesterday|(?:die )?(?:letzten|last) \w+ \w+)",
        s,
    )
    op = next((k for k, pattern in OP.items() if re.search(pattern, s)), None)
    if not op and POINT.search(raw) and HISTORY.search(s):
        op = "point"
    if not follow and (
        not op
        or not HISTORY.search(s)
        or not (DAY.search(s) or DATE.search(raw) or HOURS.search(raw) or op == "last")
    ):
        return None
    if re.search(r"\b(?:timer|reminder|erinnerung|schalte|schalt|mach|turn|set)\b", s):
        return None
    role = subject(s)
    if not role and re.search("waermer|kaelter|warmer|colder", s):
        role = "temperature"
    binary = op in {"duration", "last"}
    if (
        not follow
        and not role
        and not (
            binary and re.search(r"licht|light|fenster|window|tuer|door|lampe|switch|\ban\b|\baus\b", s)
        )
    ):
        return None
    rt.note("history", role or "")
    if actor.shared or not (actor.owner or actor.personal):
        raise Rejected("denied")
    wanted = not re.search(r"\b(?:aus|off|closed|geschlossen|zu)\b", s)
    if follow:
        (eid, identity, wanted), op, role = prev[0], prev[1], prev[2]
        pool = [i for i in items if i.entity_id == eid and i.identity == identity]
    else:
        known = known_rooms(rt.hass)
        site = alternate_site(s)
        pool = []
        by_name = []
        scores = {}
        for_area = re.sub(r"\b(?:im durchschnitt|in den letzten|in the last|in der vergangenheit)\b", "", s)
        location = re.search(
            r"\b(?:im|in der|in the|in) (.+?)(?: gestern| heute| yesterday| today| von | zwischen | am |$)",
            for_area.strip(),
        )
        async for i in search_items(items):
            if (
                binary
                and i.domain not in {"light", "binary_sensor", "switch", "fan", "input_boolean"}
                or not binary
                and i.domain != "sensor"
            ):
                continue
            g = effective(rt, i)
            info = description(i, g, rt.hass.states.get(i.entity_id))
            area, names, place, all_names = tags(i, known, g)
            if (
                not selection.suitable(i, info, place, site or (place if contains(s, place) else ""))
                or place
                and not HOME.search(place)
                and not contains(s, place)
                or site
                and site != place
            ):
                continue
            if bool(OUTDOOR.search(all_names)) != bool(OUTDOOR.search(s)):
                continue
            if (
                re.search(r"\b(?:bei meinen|bei den|at my)\b", s)
                and not site
                and not (place and contains(s, place))
            ):
                continue
            if location and not (area and contains(s, area) or contains(all_names, location[1])):
                continue
            named = contains(s, i.name) or any(contains(s, a) for a in i.aliases)
            if binary:
                if not named and not (
                    role and info.role == role or i.domain == "light" and re.search("licht|lamp|light", s)
                ):
                    continue
            elif info.role != role or info.form != "current":
                continue
            if named:
                by_name.append(i)
            pool.append(i)
            scores[i.entity_id] = selection.rank(i, g, info.role, area, names, info)
        if selected:
            pool = [i for i in pool if i == selected]
        elif by_name:
            pool = by_name
        elif pool:
            best = max(scores.values())
            pool = [i for i in pool if scores[i.entity_id] == best]
    if not pool:
        raise Rejected("no_sensor")
    if len(pool) > 4:
        raise Rejected("ambiguous_source")
    ranges = windows(raw, datetime.now(UTC).timestamp(), rt.settings["history_days"], op)
    found = []
    try:
        async with asyncio.timeout(5):
            for source in pool:
                try:
                    result = await rt.recorder.read(
                        actor, source, ranges, op, wanted, budget=10000 // len(pool), role=role
                    )
                except Rejected as exc:
                    if exc.key != "history_empty":
                        raise
                else:
                    found.append((source, result))
    except TimeoutError as exc:
        raise Rejected("history_limit") from exc
    if not found:
        raise Rejected("history_empty")
    for source, _ in found:
        require(rt, actor, source)
    if len(found) > 1:
        sess.pending = {
            "type": "history_source",
            "choices": [(i.entity_id, i.identity) for i, _ in found],
            "raw": raw[:400],
            "query": s[:400],
            "expires": monotonic() + 60,
        }
        return msg.reply("history_choose", names=", ".join(source.name for source, _ in found), ask=True)
    item, results = found[0]
    if (op == "mean" or len(ranges) > 1) and min(r.coverage for r in results) < 0.5:
        return msg.reply("history_sparse", coverage=msg.number(100 * min(r.coverage for r in results)))
    lines = []
    for r, (a, b) in zip(results, ranges, strict=True):
        if op == "last":
            value = clock(r.stamp)
        elif op == "duration":
            value = msg.number(r.value) + " s"
        else:
            value = msg.number(r.value) + " " + r.unit
            if r.stamp is not None:
                value += " (" + clock(r.stamp) + ")"
        lines.append(
            msg.say(
                "history_line",
                op=msg.say("history_" + op),
                start=clock(a),
                end=clock(b),
                value=value,
                coverage=msg.number(100 * r.coverage),
            )
        )
    if len(results) == 2:
        if op == "last":
            raise Rejected("history_limit")
        lines.append(
            msg.say(
                "history_delta",
                value=msg.number(results[0].value - results[1].value),
                unit="s" if op == "duration" else item.unit,
            )
        )
    sess.kind, sess.ids, sess.action, sess.role = (
        "history",
        (item.entity_id, item.identity, wanted),
        op,
        role,
    )
    sess.remember(
        "extreme_time", results[0].stamp if len(results) == 1 and op in {"min", "max", "last"} else None
    )
    if len(pool) > 1:
        lines.append(msg.say("history_alternative"))
    if any(r.suspect for r in results):
        lines.append(msg.say("history_suspect"))
    return msg.reply("history_result", name=item.name, text=" ".join(lines))
