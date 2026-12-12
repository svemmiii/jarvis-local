"""On-demand, consent-scoped routine estimates from bounded Recorder transitions."""

import asyncio
import re
from collections import defaultdict
from datetime import UTC, datetime, timedelta
from statistics import median, quantiles
from time import monotonic, time

from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.recorder import get_instance
from homeassistant.util.dt import get_default_time_zone

from . import equipment, people, trace_data
from .access import check_actor, require
from .metadata import contains
from .model import Rejected, words

CATEGORIES = ("arrival", "light", "duration")
ROUTINE = re.compile(
    r"\b(?:normalerweise|typische\w*|meistens|in der regel|typical|ueblicherweise|gewoehnlich|typischerweise|als ueblich|usually|normally|typically|than usual)\b"
)


def own(rt, uid):
    return rt.journal.data["prefs"].get(uid, {})


SCOPES = ("devices", "personal")


def scopes(rt, uid):
    """Both keys must be present. Legacy flags do not imply either new permission."""
    return set(own(rt, uid).get("analysis_scopes", ())) & set(rt.settings.get("analysis_scopes", ()))


def legacy(rt, uid, category):
    return (
        category in CATEGORIES
        and category in rt.settings.get("habit_categories", ())
        and bool(own(rt, uid).get("habits_opt_in"))
    )


def person_authorized(rt, actor, item):
    from .presence_sources import current

    state = rt.hass.states.get(item.entity_id)
    if (
        not current(state)
        or item.entity_id not in rt.db.grants
        or not 0
        <= time() - state.last_reported.timestamp()
        <= rt.db.grants[item.entity_id].fresh_minutes * 60
    ):
        return False
    people_rows = rt.hass.states.async_all("person")
    if item.domain == "person":
        if item.platform != "person" or state.attributes.get("user_id") != actor.key:
            return False
        for tracker in state.attributes.get("device_trackers") or ():
            if any(
                tracker in (p.attributes.get("device_trackers") or ())
                and p.attributes.get("user_id") != actor.key
                for p in people_rows
            ):
                return False
        return True
    if item.domain != "device_tracker":
        return False
    owners = [p for p in people_rows if item.entity_id in (p.attributes.get("device_trackers") or ())]
    if len(owners) != 1 or owners[0].attributes.get("user_id") != actor.key or not current(owners[0]):
        return False
    if item.platform == "mobile_app":
        return people.owns(rt, actor.key, item, user=actor.users[0])
    from homeassistant.auth.permissions.const import POLICY_READ

    return actor.users[0].permissions.check_entity(owners[0].entity_id, POLICY_READ) and bool(
        er.async_get(rt.hass).async_get(owners[0].entity_id)
    )


def authority(rt, actor, item, category):
    if actor.shared or not (actor.owner or actor.personal):
        raise Rejected("habits_off")
    scope = "personal" if category == "arrival" else "devices"
    generic = scope in scopes(rt, actor.key)
    if not generic and not legacy(rt, actor.key, category):
        raise Rejected("habits_off")
    require(rt, actor, item)
    if category == "arrival":
        if not generic:
            trusted = [d for d in people.registrations(rt, actor.key) if d["person"]]
            if item.domain != "device_tracker" or not people.owns(rt, actor.key, item, trusted):
                raise Rejected("denied")
        elif not person_authorized(rt, actor, item):
            raise Rejected("denied")
    elif not generic:
        if item.domain != ("light" if category == "light" else "fan"):
            raise Rejected("denied")
    elif (
        item.domain not in {"switch", "light", "fan", "media_player", "input_boolean"}
        or item.restricted
        or item.platform == "mobile_app"
    ):
        raise Rejected("denied")


class Sparse(Rejected):
    def __init__(self, count, days):
        super().__init__("habits_sparse")
        self.count = count
        self.days = days


def frequency(events, zone, today, cutoff, excluded):
    """Count starts on fully observed days including days with no starts."""
    counts = defaultdict(int)
    invalid = set()
    if not events:
        return {}, 0
    start = datetime.fromtimestamp(events[0][0], zone)
    first = max(cutoff, start.date() + timedelta(days=int(start.time() != datetime.min.time())))
    prev = None
    for idx, (stamp, state) in enumerate(events):
        day = datetime.fromtimestamp(stamp, zone).date()
        if state not in {"on", "off"}:
            last = (
                datetime.fromtimestamp(events[idx + 1][0], zone).date() if idx + 1 < len(events) else today
            )
            invalid.update(day + timedelta(days=n) for n in range(min(32, (last - day).days + 1)))
        elif prev == "off" and state == "on":
            counts[day] += 1
        prev = state
    days = [first + timedelta(days=i) for i in range((today - first).days)]
    valid = {d: [counts[d]] for d in days if d not in invalid and d.isoformat() not in excluded}
    return valid, len(days) - len(valid)


def statistic(events, category, zone, end, daytype, excluded, late=False, morning=False):
    """Use complete transitions and civil dates. Never infer a daily observation from a stale state."""
    today = datetime.fromtimestamp(end, zone).date()
    cutoff = today - timedelta(days=30)
    by_day = defaultdict(list)
    prev = None
    started = None
    ignored = 0
    for stamp, status in events:
        local = datetime.fromtimestamp(stamp, zone)
        day = local.date()
        valid = day >= cutoff and stamp <= end and day.isoformat() not in excluded
        if status == prev:
            continue
        if category == "duration":
            if status == "on" and prev == "off" and valid:
                started = stamp
            elif status == "off" and prev == "on" and started is not None:
                day = datetime.fromtimestamp(started, zone).date()
                if (
                    valid
                    and not any(
                        (day + timedelta(days=n)).isoformat() in excluded
                        for n in range((local.date() - day).days + 1)
                    )
                    and 0 < stamp - started <= 86400
                ):
                    by_day[day].append((stamp - started) / 60)
                else:
                    ignored += 1
                started = None
            else:
                started = None
        elif (prev, status) == (("not_home", "home") if category == "arrival" else ("off", "on")):
            minutes = local.hour * 60 + local.minute
            if valid and not (morning and minutes >= 12 * 60):
                if not by_day[day]:
                    by_day[day].append(minutes)
            else:
                ignored += 1
        prev = status
    if category == "frequency":
        by_day, ignored = frequency(events, zone, today, cutoff, excluded)
    today_value = by_day.pop(today, [])
    historical = {d: v for d, v in by_day.items() if bool(d.weekday() < 5) == (daytype == "weekday")}
    data = [x for day in historical.values() for x in day]
    if len(data) < 10 or len(historical) < (5 if category == "duration" else 10):
        raise Sparse(len(data), len(historical))
    if category not in {"duration", "frequency"}:
        circular = sorted(x % 1440 for x in data)
        gaps = [((circular[(n + 1) % len(circular)] - x) % 1440, n) for n, x in enumerate(circular)]
        start = circular[(max(gaps)[1] + 1) % len(circular)]
        data = [x + 1440 if x < start else x for x in circular]
    data.sort()
    center = median(data)
    lo, _, hi = quantiles(data, n=4, method="inclusive")
    mad = median(abs(x - center) for x in data)
    limit = max(10, center * 0.5) if category == "duration" else 90
    if category == "frequency":
        limit = max(2, center)
    if hi - lo > limit or mad > limit / 2 or any(b - a > limit / 2 for a, b in zip(data[1:-2], data[2:-1])):
        raise Rejected("habits_scattered")
    result = {
        "median": round(center, 2) if category == "frequency" else round(center),
        "low": round(lo, 2) if category == "frequency" else round(lo),
        "high": round(hi, 2) if category == "frequency" else round(hi),
        "samples": len(data),
        "days": len(historical),
        "excluded": ignored,
        "from": cutoff.isoformat(),
        "until": today.isoformat(),
        "category": category,
        "daytype": daytype,
    }
    if late:
        if not today_value or (today.weekday() < 5) != (daytype == "weekday"):
            raise Rejected("habits_today")
        now_value = today_value[0]
        now_value += 1440 * round((center - now_value) / 1440)
        result["late"] = now_value - hi >= 60
    return result


def fetch(hass, entity, start, end, category, zone, daytype, excluded, late, morning):
    from homeassistant.components.recorder.history import state_changes_during_period

    data = state_changes_during_period(
        hass,
        datetime.fromtimestamp(start, UTC),
        datetime.fromtimestamp(end, UTC),
        entity_id=entity,
        limit=10000,
        include_start_time_state=False,
    )
    rows = data.get(entity, [])
    if len(rows) >= 10000:
        raise Rejected("history_limit")
    if not rows:
        raise Rejected("history_empty")
    domain = entity.partition(".")[0]
    events = []
    for row in rows:
        status = equipment.activity(domain, row.state)
        stamp = row.last_updated.timestamp()
        if category == "arrival":
            from .presence_sources import timestamp

            observation = row.attributes.get("gps_timestamp", row.attributes.get("observation_time"))
            observed = timestamp(observation)
            if (
                row.attributes.get("restored")
                or observation is not None
                and (observed is None or not 0 <= stamp - observed <= 1800)
            ):
                status = "unknown"
        events.append((stamp, status))
    result = statistic(
        events,
        category,
        zone,
        end,
        daytype,
        excluded,
        late,
        morning,
    )
    return {**result, "row_count": len(rows)}


async def estimate(rt, actor, item, category, daytype, late, morning):
    await check_actor(rt, actor)
    authority(rt, actor, item, category)
    row = er.async_get(rt.hass).async_get(item.entity_id)
    try:
        db = get_instance(rt.hass)
    except KeyError as exc:
        raise Rejected("history_off") from exc
    if not row or db.entity_filter is not None and not db.entity_filter(item.entity_id):
        raise Rejected("history_empty")
    if len(rt.recorder.jobs) >= 2:
        raise Rejected("busy")
    end = time()
    zone = get_default_time_zone()
    start = max(
        (datetime.fromtimestamp(end, zone) - timedelta(days=30)).timestamp(), row.created_at.timestamp()
    )
    exclusions = tuple(own(rt, actor.key).get("habit_exclusions", []))
    trace_data.record(stage="recorder", recorder_called=True, history_op="routine")
    began = monotonic()
    task = db.async_add_executor_job(
        fetch, rt.hass, item.entity_id, start, end, category, zone, daytype, exclusions, late, morning
    )
    rt.recorder.jobs.add(task)
    task.add_done_callback(rt.recorder.finished)
    try:
        async with asyncio.timeout(5):
            result = await asyncio.shield(task)
    except TimeoutError as exc:
        trace_data.record(timeout_kind="recorder")
        raise Rejected("history_timeout") from exc
    except Rejected:
        await check_actor(rt, actor)
        authority(rt, actor, item, category)
        raise
    except Exception as exc:
        raise Rejected("history_off") from exc
    finally:
        trace_data.record(recorder_ms=round((monotonic() - began) * 1000, 1))
    trace_data.record(history_rows=result.get("row_count", 0))
    await check_actor(rt, actor)
    authority(rt, actor, item, category)
    if er.async_get(rt.hass).async_get(item.entity_id) != row or exclusions != tuple(
        own(rt, actor.key).get("habit_exclusions", [])
    ):
        raise Rejected("targets_changed")
    return {**result, "entity": item.entity_id, "identity": item.identity, "expires": end + 30 * 86400}


def render(msg, data, name):
    def value(x):
        if data["category"] == "frequency":
            return msg.say("habit_per_day", value=msg.number(x))
        return f"{x} min" if data["category"] == "duration" else f"{(x // 60) % 24:02d}:{x % 60:02d}"

    prefix = msg.say("routine_personal" if data["category"] == "arrival" else "routine_household")
    prefix += " · " + msg.say("habit_" + data["daytype"])
    result = msg.say(
        "routine_line",
        subject=prefix,
        name=name,
        samples=data["samples"],
        days=data["days"],
        middle=value(data["median"]),
        low=value(data["low"]),
        high=value(data["high"]),
        start=data["from"],
        end=data["until"],
        excluded=data["excluded"],
    )
    if "late" in data:
        result += " " + msg.say("routine_late" if data["late"] else "routine_usual")
    return result


async def save(rt, actor, data):
    async with rt.journal.lock:
        item = rt.catalog.live(data["entity"])
        if not item or item.identity != data["identity"] or data["expires"] <= time():
            raise Rejected("targets_changed")
        authority(rt, actor, item, data["category"])
        prefs = rt.journal.data["prefs"]
        p = own(rt, actor.key)
        rows = dict(p.get("habits", {}))
        key = "|".join((item.entity_id, data["category"], data["daytype"]))
        rows[key] = data
        if len(rows) > 100:
            raise Rejected("capacity")
        await rt.journal.save(prefs={**prefs, actor.key: {**p, "owner": actor.key, "habits": rows}})


def visible(rt, actor):
    result = []
    for key, data in own(rt, actor.key).get("habits", {}).items():
        item = rt.catalog.live(data["entity"])
        if data["expires"] <= time() or not item or item.identity != data["identity"]:
            continue
        try:
            authority(rt, actor, item, data["category"])
        except Rejected:
            continue
        result.append({"id": key, "source": item.name, **data})
    return result


async def configure(rt, actor, changes, revision):
    """Apply personal consent and optional admin limits together. Never widen a legacy consent."""
    from datetime import date

    from .console import version

    allowed = {"personal", "excluded", "keep_legacy"}
    if actor.users[0].is_admin:
        allowed.add("policy")
    if set(changes) - allowed or type(changes.get("keep_legacy")) is not bool:
        raise Rejected("denied")
    for key in ["personal", "policy"]:
        values = changes.get(key, [])
        if not isinstance(values, list) or len(values) > 2 or any(x not in SCOPES for x in values):
            raise Rejected("denied")
    excluded = changes.get("excluded")
    if not isinstance(excluded, list) or len(excluded) > 30 or "personal" not in changes:
        raise Rejected("denied")
    try:
        excluded = sorted({date.fromisoformat(x).isoformat() for x in excluded})
    except (ValueError, TypeError) as exc:
        raise Rejected("denied") from exc
    async with rt.journal.lock:
        await check_actor(rt, actor)
        if revision != version(rt):
            raise Rejected("conflict")
        prefs = rt.journal.data["prefs"]
        pref = own(rt, actor.key)
        policy = changes.get("policy", rt.settings.get("analysis_scopes", []))
        selected = sorted(set(changes["personal"]))
        if set(selected) - set(policy):
            raise Rejected("habits_off")
        if "policy" in changes and not actor.users[0].is_admin:
            raise Rejected("denied")
        update = {
            **pref,
            "owner": actor.key,
            "analysis_scopes": selected,
            "habits_opt_in": bool(pref.get("habits_opt_in") and changes["keep_legacy"]),
            "habit_exclusions": excluded,
        }
        await rt.journal.save(prefs={**prefs, actor.key: update})
        if "policy" in changes:
            await check_actor(rt, actor)
            if not actor.users[0].is_admin:
                raise Rejected("denied")
            rt.hass.config_entries.async_update_entry(
                rt.entry, options={**rt.entry.options, "analysis_scopes": policy}
            )
            rt.settings["analysis_scopes"] = policy
            rt.rights_revision += 1
        for key, session in rt.dialogs.sessions.items():
            if ("policy" in changes or key[0] == actor.key) and session.pending.get("type", "").startswith(
                "habit_"
            ):
                session.pending = {}
    rt.changed()


def day_kind(text):
    weekend = bool(re.search("wochenend|weekend|samstag|sonntag|saturday|sunday", text))
    weekday = bool(
        re.search("werktag|arbeitstag|unter der woche|montag bis freitag|weekday|working days", text)
    )
    return "" if weekend == weekday else "weekend" if weekend else "weekday"


def operation(text, known=()):
    if re.search(
        r"\b(?:ich|i)\b.*(?:nach hause|zu hause|heim|home)|\b(?:meine ankunft|my arrival)\b", text
    ):
        return "arrival"
    if re.search(r"\b(?:ankunft|arrival|heimkehr)\b|\b(?:wann|when)\b.*(?:nach hause|home)", text):
        raise Rejected("denied")
    if re.search("wie lange|wie lang|how long|dauer|laufzeit|runtime", text):
        return "duration"
    if re.search("wie oft|wie haeufig|how (?:often|frequently)|how many times|haeufigkeit", text):
        return "frequency"
    if re.search("wann|um wie|uhrzeit|when|what time", text):
        if equipment.requested(text, known) == "lighting":
            return "light"
        return "first"
    return ""


async def candidates(rt, actor, text, items, category):
    from .intents import search_items
    from .metadata import alternate_site, known_rooms
    from .policy import effective
    from .selection import suitable

    known = known_rooms(rt.hass)
    function = equipment.requested(text, known)
    rooms = equipment.rooms(text, known)
    site = alternate_site(text)
    if category != "arrival":
        equipment.guard_read(rt, actor, text)
    pool = []
    exact = []
    async for item in search_items(items):
        if category == "arrival":
            if item.domain not in {"person", "device_tracker"}:
                continue
        else:
            if item.domain not in {"light", "switch", "fan", "media_player", "input_boolean"}:
                continue
            src = equipment.source(item, effective(rt, item), known, rt.hass.states.get(item.entity_id))
            if not suitable(
                item, src.meaning, src.site, site or (src.site if contains(text, src.site) else "")
            ):
                continue
            if rooms and src.area not in rooms:
                continue
            if function and not src.matches(function):
                continue
            named = src.named(text)
            if not (named or function):
                continue
            if function == "lighting" and not named and not rooms:
                compounds = [
                    w.removesuffix("licht").removesuffix("lich")
                    for w in text.split()
                    if len(w) > 5 and w.endswith(("licht", "lich"))
                ]
                if compounds and not any(
                    contains(src.labels, c) or words(src.area) == c or words(item.name) == c + "licht"
                    for c in compounds
                ):
                    continue
        try:
            authority(rt, actor, item, category)
        except Rejected:
            trace_data.exclude("analysis_permission")
            continue
        pool.append(item)
        if category != "arrival" and named:
            exact.append(item)
    if category == "arrival":
        return [i for i in pool if i.domain == "person"] or pool
    return exact or pool


async def handle(rt, actor, msg, sess, text, items, pending):
    if pending.get("type") == "habit_save" and text in {"ja", "yes", "nein", "no"}:
        if text in {"nein", "no"}:
            return msg.reply("cancelled")
        if pending["expires"] < monotonic():
            raise Rejected("targets_changed")
        await save(rt, actor, pending["result"])
        return msg.reply("habit_saved")
    resumed = pending.get("type") in {"habit_day", "habit_source"} and equipment.fragment(text)
    if resumed:
        if pending["expires"] <= monotonic():
            return msg.reply("no_pending")
        reply = text
        text = pending["text"]
        category = pending["category"]
        pool = equipment.restore(rt, actor, pending["choices"])
        for item in pool:
            authority(rt, actor, item, category)
        if pending["type"] == "habit_source":
            chosen = equipment.choose(pool, reply)
            if not chosen:
                sess.pending = pending
                return msg.reply("choose", names=equipment.source_labels(pool), ask=True)
            pool = [chosen]
        daytype = day_kind(reply) or day_kind(text)
    else:
        from .metadata import known_rooms

        if not ROUTINE.search(text) or not (category := operation(text, known_rooms(rt.hass))):
            return None
        scope = "personal" if category == "arrival" else "devices"
        if (
            actor.shared
            or not (actor.owner or actor.personal)
            or scope not in scopes(rt, actor.key)
            and not legacy(rt, actor.key, category)
        ):
            raise Rejected("habits_off")
        pool = await candidates(rt, actor, text, items, category)
        daytype = day_kind(text)
    rt.note("routine", category, count=len(pool))
    if not pool:
        raise Rejected("arrival_unclear" if category == "arrival" else "no_sensor")
    if len(pool) > 8:
        raise Rejected("too_many")
    if len(pool) > 1 or not daytype:
        sess.pending = {
            "type": "habit_source" if len(pool) > 1 else "habit_day",
            "choices": [(i.entity_id, i.identity) for i in pool],
            "text": text[:400],
            "category": category,
            "expires": pending["expires"] if resumed else monotonic() + 120,
        }
        trace_data.record(selection=sess.pending["type"])
        if len(pool) > 1:
            return msg.reply("choose", names=equipment.source_labels(pool), ask=True)
        return msg.reply("habit_day", ask=True)
    late = category == "arrival" and bool(re.search("spaeter|later", text))
    try:
        data = await estimate(
            rt, actor, pool[0], category, daytype, late, bool(re.search("morgens|morning", text))
        )
    except Sparse as exc:
        return msg.reply(
            "habit_short", samples=exc.count, days=exc.days, minimum=5 if category == "duration" else 10
        )
    trace_data.record(stage="routine", history_op="routine", result_count=data["samples"])
    sess.pending = {"type": "habit_save", "result": data, "expires": monotonic() + 120}
    return msg.reply("habit_confirm", result=render(msg, data, pool[0].name), ask=True)
