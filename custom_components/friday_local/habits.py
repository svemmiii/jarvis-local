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

from . import people, trace_data
from .access import check_actor, require
from .metadata import contains
from .model import Rejected

CATEGORIES = ("arrival", "light", "duration")
ROUTINE = re.compile(
    r"\b(?:normalerweise|ueblicherweise|gewoehnlich|typischerweise|als ueblich|usually|normally|typically|than usual)\b"
)


def own(rt, uid):
    return rt.journal.data["prefs"].get(uid, {})


def authority(rt, actor, item, category):
    if (
        actor.shared
        or not (actor.owner or actor.personal)
        or not own(rt, actor.key).get("habits_opt_in")
        or category not in rt.settings.get("habit_categories", ())
    ):
        raise Rejected("habits_off")
    require(rt, actor, item)
    if category == "arrival":
        trusted = [d for d in people.registrations(rt, actor.key) if d["person"]]
        if item.domain != "device_tracker" or not people.owns(rt, actor.key, item, trusted):
            raise Rejected("denied")
    elif item.domain != ("light" if category == "light" else "fan"):
        raise Rejected("denied")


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
    today_value = by_day.pop(today, [])
    historical = {d: v for d, v in by_day.items() if bool(d.weekday() < 5) == (daytype == "weekday")}
    data = [x for day in historical.values() for x in day]
    if len(data) < 10 or len(historical) < (5 if category == "duration" else 10):
        raise Rejected("habits_sparse")
    if category != "duration":
        circular = sorted(x % 1440 for x in data)
        gaps = [((circular[(n + 1) % len(circular)] - x) % 1440, n) for n, x in enumerate(circular)]
        start = circular[(max(gaps)[1] + 1) % len(circular)]
        data = [x + 1440 if x < start else x for x in circular]
    data.sort()
    center = median(data)
    lo, _, hi = quantiles(data, n=4, method="inclusive")
    mad = median(abs(x - center) for x in data)
    limit = max(10, center * 0.5) if category == "duration" else 90
    if hi - lo > limit or mad > limit / 2 or any(b - a > limit / 2 for a, b in zip(data[1:-2], data[2:-1])):
        raise Rejected("habits_scattered")
    result = {
        "median": round(center),
        "low": round(lo),
        "high": round(hi),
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
        limit=10001,
        include_start_time_state=False,
    )
    rows = data.get(entity, [])
    if len(rows) > 10000:
        raise Rejected("history_limit")
    return statistic(
        [(r.last_updated.timestamp(), r.state) for r in rows],
        category,
        zone,
        end,
        daytype,
        excluded,
        late,
        morning,
    )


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
    task = db.async_add_executor_job(
        fetch, rt.hass, item.entity_id, start, end, category, zone, daytype, exclusions, late, morning
    )
    rt.recorder.jobs.add(task)
    task.add_done_callback(rt.recorder.finished)
    try:
        async with asyncio.timeout(5):
            result = await asyncio.shield(task)
    except TimeoutError as exc:
        raise Rejected("history_limit") from exc
    except Rejected:
        raise
    except Exception as exc:
        raise Rejected("history_off") from exc
    await check_actor(rt, actor)
    authority(rt, actor, item, category)
    if er.async_get(rt.hass).async_get(item.entity_id) != row or exclusions != tuple(
        own(rt, actor.key).get("habit_exclusions", [])
    ):
        raise Rejected("targets_changed")
    return {**result, "entity": item.entity_id, "identity": item.identity, "expires": end + 30 * 86400}


def render(msg, data, name):
    def value(x):
        return f"{x} min" if data["category"] == "duration" else f"{(x // 60) % 24:02d}:{x % 60:02d}"

    prefix = msg.say("routine_personal" if data["category"] == "arrival" else "routine_household")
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


async def handle(rt, actor, msg, sess, text, items, pending):
    if pending.get("type") == "habit_save" and text in {"ja", "yes", "nein", "no"}:
        if text in {"nein", "no"}:
            return msg.reply("cancelled")
        if pending["expires"] < monotonic():
            raise Rejected("targets_changed")
        await save(rt, actor, pending["result"])
        return msg.reply("habit_saved")
    if not ROUTINE.search(text):
        return None
    if re.search(r"\b(?:ich|i)\b.*(?:nach hause|zu hause|home)|\b(?:ankunft|arrival)\b", text):
        category = "arrival"
    elif re.search("luefter|ventilator|fan", text) and re.search(r"wie lange|how long|dauer", text):
        category = "duration"
    elif re.search("licht|lamp|light", text):
        category = "light"
    else:
        return None
    if (
        not (actor.owner or actor.personal)
        or actor.shared
        or category not in rt.settings.get("habit_categories", ())
        or not own(rt, actor.key).get("habits_opt_in")
    ):
        raise Rejected("habits_off")
    pool = []
    for item in items:
        if item.domain != {"arrival": "device_tracker", "light": "light", "duration": "fan"}[category]:
            continue
        try:
            authority(rt, actor, item, category)
        except Rejected:
            continue
        pool.append(item)
    named = [i for i in pool if contains(text, i.name) or i.area and contains(text, i.area)]
    pool = named or pool
    if len(pool) != 1:
        raise Rejected("ambiguous_source" if pool else "no_sensor")
    today = datetime.now(get_default_time_zone())
    daytype = (
        "weekend"
        if re.search("wochenende|weekend", text)
        else "weekday"
        if re.search("werktag|weekday", text) or today.weekday() < 5
        else "weekend"
    )
    late = bool(re.search("spaeter|later", text))
    data = await estimate(
        rt, actor, pool[0], category, daytype, late, bool(re.search("morgens|morning", text))
    )
    trace_data.record(stage="routine", history_op="routine", result_count=data["samples"])
    sess.pending = {"type": "habit_save", "result": data, "expires": monotonic() + 120}
    return msg.reply("habit_confirm", result=render(msg, data, pool[0].name), ask=True)
