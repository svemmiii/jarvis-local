"""Bounded HA Recorder queries. No second database or persistent historic values."""

import asyncio
import re
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from time import monotonic

from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.recorder import get_instance
from homeassistant.util.dt import get_default_time_zone

from . import equipment, selection, trace_data
from .access import check_actor, require
from .durations import integer
from .intents import search_items
from .metadata import OUTDOOR, TECHNICAL, alternate_site, contains, known_rooms, subject
from .model import Rejected, words
from .plans import civil
from .policy import effective
from .readings import numeric

HISTORY = re.compile(
    r"\b(?:war|waren|lief|liefen|liefst|wurde\w*|gestern|vorgestern|yesterday|was|were|has been|did|durchschnitt\w*|mittlere\w*|average|mean|maximal\w*|minimal\w*|maximum|minimum|hoechst\w*|niedrigst\w*|highest|lowest|zuletzt|last|letzte\w*)\b"
)
OP = {
    "last": r"wann|zuletzt|when|last change",
    "duration": r"wie lange|wie lang|wie viele (?:minuten|stunden)|how long|dauer|duration",
    "min": r"minimal|mindestens|minimum|niedrigst|kaeltest|coldest|lowest",
    "max": r"maximal|maximum|hoechst|waermst|highest|warmest|hottest",
    "mean": r"durchschnitt|im schnitt|mittel|mean|average|waermer als|kaelter als|warmer than|colder than",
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
    transition: bool = False


def aggregate(rows, start, end, op, unit, wanted, role=""):
    suspect = transition = False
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
                    transition = bool(
                        ix and rows[ix - 1][1] in (("off", "closed") if wanted else ("on", "open"))
                    )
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
    if answer is None:
        raise Rejected("history_empty")
    return Result(
        answer, at if op != "mean" else None, covered / (end - start), unit, len(rows), suspect, transition
    )


def fetch(hass, eid, created, ranges, op, unit, wanted, role="", budget=10000):
    from .recorder_rows import transitions

    limit = budget // len(ranges)
    results = []
    for start, end in ranges:
        rows = [
            (
                row.last_updated.timestamp(),
                "unknown" if row.attributes.get("restored") else row.state,
                row.attributes.get("unit_of_measurement", ""),
            )
            for row in transitions(hass, eid, created, start, end, limit)
        ]
        if eid.startswith("media_player.") and op in {"duration", "last"}:
            rows = [(t, equipment.activity("media_player", v), u) for t, v, u in rows]
        results.append(aggregate(rows, start, end, op, unit, wanted, role))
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
            # A completed Future may still be waiting for its done callback.
            # Only free finished work, never a shielded query whose caller left.
            for job in tuple(self.jobs):
                if job.done():
                    self.jobs.discard(job)
            if len(self.jobs) >= 2:
                raise Rejected("busy", capacity="recorder")
        reg = er.async_get(rt.hass).async_get(item.entity_id)
        if not reg:
            raise Rejected("denied")
        trace_data.record(
            stage="recorder", recorder_called=True, history_op=op, history_windows=len(ranges)
        )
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
            async with asyncio.timeout(2):
                results = await asyncio.shield(task)
        except TimeoutError as exc:
            trace_data.record(timeout_kind="recorder")
            raise Rejected("history_timeout") from exc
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
        trace: dict[str, int] = trace_data.current.get() or {}
        trace_data.record(history_rows=trace.get("history_rows", 0) + sum(r.count for r in results))
        return results


def clock(ts):
    return datetime.fromtimestamp(ts, get_default_time_zone()).strftime("%d.%m.%Y %H:%M %Z")


@dataclass(frozen=True, slots=True)
class HistoryRequest:
    operation: str
    role: str
    wanted: bool
    periods: tuple
    text: str
    function: str


_AGGREGATE = re.compile(
    r"(?:und )?(?:(?:wie(?: hoch| niedrig)?|was|welcher) (?:war|ist) )?"
    r"(?:(?:der|das|den|im) )?"
    r"(?:(?P<max>maximum|hoechstwert|spitzenwert|hoechste[rn]? wert)"
    r"|(?P<min>minimum|tiefstwert|niedrigste[rn]? wert)"
    r"|(?P<mean>durchschnitt|mittelwert|schnitt))"
)


def _aggregation_only(rt, raw, text, prev):
    """A new statistic for one recent numeric measurement, with identical time bounds."""
    if not prev or prev[1] not in {"mean", "max", "min"} or prev[2] not in selection.CLIMATE:
        return None
    if len(raw) > 100 or not re.fullmatch(r"[a-zäöüß ,]+[.!?]?", raw.strip(), re.I):
        return None
    match = _AGGREGATE.fullmatch(text)
    if not match or not match.lastgroup:
        return None
    ranges = prev[3]
    if len(ranges) != 1 or rt.catalog.over_limit:
        raise Rejected("historical")
    # A name collision is not a request to silently use the previous device.
    parts = words(raw).split()
    if any(
        " ".join(parts[i:j]) in rt.catalog.exact_names
        for i in range(len(parts))
        for j in range(i + 1, len(parts) + 1)
    ):
        raise Rejected("historical")
    zone = get_default_time_zone()
    first = datetime.fromtimestamp(ranges[0][0], zone).date()
    if first < datetime.now(zone).date() - timedelta(days=rt.settings["history_days"]):
        raise Rejected("history_limit")
    return HistoryRequest(match.lastgroup, prev[2], prev[0][2], ranges, text, "")


def parse_request(rt, raw, text, prev, *, metric_answer=False):
    if re.search(r"\b(?:timer|reminder|erinnerung|schalte|schalt|mach|turn|set)\b", text):
        return None, None
    follow = bool(
        prev
        and re.fullmatch(
            r"(?:und |and )?(?:gestern|heute|vorgestern|today|yesterday|day before yesterday|(?:die )?(?:letzten|last) \w+ \w+)",
            text,
        )
    )
    operation = next((k for k, pattern in OP.items() if re.search(pattern, text)), None)
    if POINT.search(raw) and not operation:
        operation = "point"
    dated = bool(DAY.search(text) or DATE.search(raw) or HOURS.search(raw))
    # Reject non-history requests before consulting rooms or spelling.
    if not follow and not (dated or operation == "last"):
        return None, None
    if not follow and not HISTORY.search(text) and not (dated and (operation or metric_answer)):
        return None, None
    role = subject(text)
    function = equipment.requested(text, known_rooms(rt.hass))
    # Inherit a source only for a complete reference or a target-free elliptical
    # question. Unknown names, areas and attributes must never inherit a sensor.
    unbound = re.sub(
        r"\b(?:und|and|wie|hoch|niedrig|war|was|ist|welcher|der|das|den|die|von|vom|im|the|is|what|how|high|low|for|"
        r"gestern|heute|vorgestern|yesterday|today|durchschnitt|mittelwert|minimum|maximum|schnitt|hoechstwert|"
        r"tiefstwert|(?:hoechst|niedrigst)e[rns]?(?= wert\b)|wert|value|average|mean|lowest|highest|it|that|its|er|es|sie|dieser|davon|this)\b",
        "",
        text,
    ).strip()
    pronoun = bool(
        prev
        and dated
        and not role
        and not function
        and not unbound
        and (
            operation or re.search(r"\b(?:er|es|sie|dieser|davon|der wert|it|that|its|this value)\b", text)
        )
    )
    ref = None
    wanted = not re.search(r"\b(?:aus|ausgeschaltet|abgeschaltet|off|closed|geschlossen|zu)\b", text)
    if follow or pronoun:
        ref = prev[0][:2]
        role = prev[2]
        if follow:
            operation = prev[1]
            wanted = prev[0][2]
        elif not operation and role:
            operation = "mean"
    if not operation and role in selection.CLIMATE and dated:
        operation = "mean"
    if not operation or not (
        role
        or ref
        or operation in {"duration", "last"}
        and (
            function
            or re.search(
                r"licht|light|fenster|window|tuer|door|lampe|switch|\ban\b|\baus\b|(?:ein|an|aus|ab)geschaltet|lief|aktiv|running|\bon\b|\boff\b",
                text,
            )
        )
    ):
        return None, None
    if ref and (prev[1] in {"duration", "last"}) != (operation in {"duration", "last"}):
        raise Rejected("historical")
    ranges = windows(raw, datetime.now(UTC).timestamp(), rt.settings["history_days"], operation)
    return HistoryRequest(operation, role, wanted, tuple(ranges), text, function), ref


async def sources(rt, actor, items, request):
    text = request.text
    binary = request.operation in {"duration", "last"}
    known = known_rooms(rt.hass)
    site = alternate_site(text)
    scores = {}
    by_name = []
    pool = []
    requested_ids = equipment.guard_read(rt, actor, text)
    technical = TECHNICAL.search(text) if request.role == "temperature" else None
    location = equipment.rooms(text, known)
    for_area = re.sub(r"\b(?:im durchschnitt|in den letzten|in the last|in der vergangenheit)\b", "", text)
    unspecified = re.search(
        r"\b(?:im|in der|in the|in) (.+?)(?: gestern| heute| yesterday| today| von | zwischen | am |$)",
        for_area.strip(),
    )
    async for item in search_items(items):
        if requested_ids and item.entity_id not in requested_ids:
            continue
        if (
            binary
            and item.domain
            not in {"light", "binary_sensor", "switch", "fan", "input_boolean", "media_player"}
            or not binary
            and item.domain != "sensor"
        ):
            continue
        grant = effective(rt, item)
        require(rt, actor, item)
        src = equipment.source(item, grant, known, rt.hass.states.get(item.entity_id))
        if technical and not contains(src.labels, technical[0]):
            continue
        info = src.meaning
        if not selection.suitable(
            item, info, src.site, site or (src.site if contains(text, src.site) else "")
        ):
            trace_data.exclude("site_or_conflict")
            continue
        if bool(OUTDOOR.search(src.labels)) != bool(OUTDOOR.search(text)):
            continue
        if (
            re.search(r"\b(?:bei meinen|bei den|at my)\b", text)
            and not site
            and not (src.site and contains(text, src.site))
        ):
            continue
        if location and src.area not in location:
            continue
        if (
            unspecified
            and not location
            and not (src.area and contains(text, src.area) or contains(src.labels, unspecified[1]))
        ):
            continue
        named = src.named(text)
        if binary:
            if request.function and not src.matches(request.function):
                continue
            if not (named or request.function or request.role and info.role == request.role):
                continue
        elif info.role != request.role or (
            info.form != "current" and not (info.form == "equipment" and (technical or requested_ids))
        ):
            trace_data.exclude("measurement_kind")
            continue
        if named:
            by_name.append(item)
        pool.append(item)
        scores[item.entity_id] = selection.rank(item, grant, info.role, src.area, src.names, info)
    if binary:
        return equipment.operating_sources(rt, actor, by_name or pool, text, requested_ids)
    if by_name:
        return by_name
    if not pool:
        return []
    best = max(scores.values())
    return [i for i in pool if scores[i.entity_id] == best]


async def handle(
    rt, actor, msg, sess, raw, s, items, old, pending=None, selected=None, *, metric_answer=False
):
    # The latest successful measurement owns a bare date. Never reach through
    # a topic switch (including a failed read) for an earlier sensor.
    prev = sess.recall("history") if old == "history" else None
    if (
        old == "read"
        and (latest := sess.recall("read"))
        and len(latest[0]) == 1
        and latest[2] in selection.CLIMATE
    ):
        prev = ((*latest[0][0], True), "mean", latest[2])
    if (
        old == "history"
        and prev
        and re.fullmatch(
            r"(?:(?:und|and) )?(?:(?:wann|zu welcher uhrzeit) (?:genau )?(?:war|passierte) (?:das|es)(?: genau)?|wann genau|zu welcher uhrzeit|when (?:exactly )?was (?:that|it)|(?:at )?what time(?: (?:was|did) (?:that|it)(?: happen)?)?)",
            s,
        )
    ):
        eid, identity, _ = prev[0]
        item = rt.catalog.live(eid)
        if not item or item.identity != identity:
            raise Rejected("denied")
        require(rt, actor, item)
        sess.kind = "history"
        sess.ids, sess.action, sess.role = prev[:3]
        sess.measurement = prev[3]
        stamp = sess.recall("extreme_time")
        rt.note("history", prev[2])
        trace_data.record(follow_up="history", recorder_called=False)
        return msg.reply("history_at", time=clock(stamp)) if stamp else msg.reply("history_time_unknown")
    if pending and pending.get("type") == "history_source" and equipment.fragment(s):
        if monotonic() >= pending["expires"]:
            return msg.reply("no_pending")
        pool = equipment.restore(rt, actor, pending["choices"])
        selected = equipment.choose(pool, s)
        if not selected and subject(s) == pending["request"].role:
            named_areas = equipment.rooms(s, known_rooms(rt.hass))
            candidates = [i for i in pool if i.area in named_areas]
            if len(candidates) == 1:
                selected = candidates[0]
        if not selected:
            sess.pending = pending
            return msg.reply("history_choose", names=equipment.source_labels(pool), ask=True)
        request = pending["request"]
        pool = [selected]
    else:
        if (
            prev
            and old == "history"
            and msg.lang == "de"
            and (request := _aggregation_only(rt, raw, s, prev))
        ):
            ref = prev[0][:2]
            trace_data.record(follow_up="history", reference_source="previous")
        else:
            request, ref = parse_request(rt, raw, s, prev, metric_answer=metric_answer)
        if not request:
            return None
        if actor.shared or not (actor.owner or actor.personal):
            raise Rejected("denied")
        if ref:
            pool = equipment.restore(rt, actor, [ref])
            current = pool[0]
            if request.role in selection.CLIMATE:
                src = equipment.source(
                    current,
                    effective(rt, current),
                    known_rooms(rt.hass),
                    rt.hass.states.get(current.entity_id),
                )
                if (
                    src.meaning.conflict
                    or src.meaning.role != request.role
                    or src.meaning.form not in {"current", "equipment"}
                    or current.domain != "sensor"
                ):
                    raise Rejected("targets_changed")
        else:
            pool = await sources(rt, actor, items, request)
    op, role, wanted, ranges = request.operation, request.role, request.wanted, request.periods
    rt.note("history", role or "")
    trace_data.record(recorder_called=False, history_rows=0, history_sources=len(pool))
    if not pool:
        raise Rejected("no_sensor")
    if op in {"duration", "last"} and 1 < len(pool) <= 8:
        for source in pool:
            require(rt, actor, source)
        sess.pending = {
            "type": "history_source",
            "choices": [(i.entity_id, i.identity) for i in pool],
            "request": request,
            "expires": monotonic() + 120,
        }
        trace_data.record(selection="history_source")
        return msg.reply("history_choose", names=equipment.source_labels(pool), ask=True)
    if len(pool) > 4:
        raise Rejected("ambiguous_source")
    found = []
    try:
        async with asyncio.timeout(2):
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
        raise Rejected("history_timeout") from exc
    if not found:
        raise Rejected("history_empty")
    for source, _ in found:
        require(rt, actor, source)
    if len(found) > 1:
        sess.pending = {
            "type": "history_source",
            "choices": [(i.entity_id, i.identity) for i, _ in found],
            "request": request,
            "expires": monotonic() + 120,
        }
        trace_data.record(selection="history_source")
        return msg.reply("history_choose", names=equipment.source_labels([i for i, _ in found]), ask=True)
    item, results = found[0]
    trace_data.record(history_coverage=round(min(r.coverage for r in results) * 100, 2))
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
                op=msg.say("history_observed" if op == "last" and not r.transition else "history_" + op),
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
    # Store only the interval. Always re-read the recorder under current rights.
    sess.measurement = tuple(ranges)
    sess.remember(
        "extreme_time",
        results[0].stamp
        if len(results) == 1 and (op in {"min", "max"} or op == "last" and results[0].transition)
        else None,
    )
    if len(pool) > 1:
        lines.append(msg.say("history_alternative"))
    if any(r.suspect for r in results):
        lines.append(msg.say("history_suspect"))
    if op == "duration" and item.domain == "switch":
        lines.append(msg.say("routine_switch"))
    if op == "duration" and equipment.running_sensor(item):
        lines.append(msg.say("routine_operation"))
    return msg.reply("history_result", name=item.name, text=" ".join(lines))
