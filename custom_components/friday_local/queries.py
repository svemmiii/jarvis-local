"""Resolve read-only questions against authorized entities; compute values in Python."""

import asyncio
import re
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import NamedTuple

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import floor_registry as fr
from homeassistant.helpers import label_registry as lr
from homeassistant.util.dt import get_default_time_zone

from . import equipment, selection, trace_data
from .access import require
from .intents import search_items
from .metadata import (
    BINARY,
    HOME,
    NUMERIC,
    OUTDOOR,
    SITE_LABEL,
    TECHNICAL,
    VARIANT,
    alternate_site,
    contains,
    known_rooms,
)
from .model import Item, Rejected, Reply, words
from .policy import effective
from .readings import BAD, Sample, measure, numeric, reading

DIFFERENCE = re.compile(
    r"(?:um )?wie (?:viel(?: grad)?|viele grad)(?: .*waermer| unterscheiden sich (?:die |beide[n]? |diese[n]? )?raeume)?|(?:by )?how much(?: warmer)?"
)
COMPARISON = re.compile(
    r"waermst|kaeltest|kuehlst|warmest|coldest|hottest|am meisten|most (?:power|electricity)|niedrigst|lowest|hoechst|highest|waermer|kaelter|warmer|colder|where is it warmer"
)
COLD = re.compile(r"kaeltest|kaelter|kuehlst|coldest|colder|niedrigst|lowest")
HERE = re.compile(r"\bhier\b|\bhere\b")
THERE = re.compile(r"\bdort\b|\bthere\b")
HISTORY = re.compile(r"\b(?:heute|gestern|today|yesterday)\b")
OTHER_PERIOD = re.compile(
    r"\b(?:woche|monat|week|month|jahr|year|vorgestern|letzten|frueher|tomorrow|morgen)\b"
)
PERIOD = re.compile(
    r"\b(?:seit|zwischen|from|since|between|uhr|stunden|hours|vormittag|nachmittag|evening)\b"
)
FOLLOW_AREA = re.compile(r"^(?:und|and) (?:jetzt |now )?(?:(?:im|in|in der|in the|die|der|das|the) )?(.+)$")
DEVICE = re.compile(r"\b(?:mein(?:em|en|er|es)?|my|vom|des|of (?:the|my)) ([\w -]+)")
MAX_SPOKEN = 12


class Source(NamedTuple):
    item: Item
    area: str
    names: str
    priority: int
    role: str


class Observation(NamedTuple):
    item: Item
    area: str
    role: str
    sample: Sample | None
    line: str
    priority: int
    stale: bool


def where(rt, actor, text, previous):
    known = known_rooms(rt.hass)
    areas = {area for area, aliases in known.items() if any(contains(text, n) for n in (area, *aliases))}
    floors = {
        f.name
        for f in fr.async_get(rt.hass).async_list_floors()
        if any(contains(text, n) for n in (f.name, *f.aliases))
    }
    if HERE.search(text) and not (areas or floors) and not HOME.search(text):
        sat = rt.catalog.live(actor.channel.removeprefix("sat:")) if actor.local_voice else None
        if not sat or not sat.area:
            raise Rejected("ask_location")
        areas.add(sat.area)
    if THERE.search(text) and not areas:
        if not previous or not previous[2]:
            raise Rejected("ask_location")
        areas.add(previous[2])
    return known, areas, floors


def context(items, role, last_area, previous):
    refs = tuple((item.entity_id, item.identity) for item in items[:MAX_SPOKEN])
    old = previous[1] if previous and previous[0] == role else ()
    recent = tuple(dict.fromkeys((*old, *refs)))[-MAX_SPOKEN:]
    return (role, recent, last_area)


def valid_refs(rt, actor, previous):
    refs = []
    for eid, identity in previous[1]:
        item = rt.catalog.items.get(eid)
        if not item or item.identity != identity:
            raise Rejected("denied")
        require(rt, actor, item)
        refs.append(item)
    return refs


def device_terms(text):
    match = DEVICE.search(text)
    if not match:
        return set()
    stop = set(
        "co2 wert werte sensor sensoren wohnung zuhause daheim strom stromverbrauch netzspannung luft luftqualitaet temperatur energie leistung ist so hoch gerade heute verbraucht in im der das the home power current energy battery level room haus".split()
    )
    return {t for t in match[1].split() if t not in stop and len(t) > 2}


def trace(rt, intent, role="", scope="", count=0):
    rt.note(intent, role, scope, count)


async def energy_history(rt, actor, msg, pool, text):
    if not pool:
        raise Rejected("no_sensor")
    if len(pool) > 1:
        raise Rejected("choose_meter")
    item = pool[0]
    require(rt, actor, item)
    state = rt.hass.states.get(item.entity_id)
    if (
        not state
        or state.attributes.get("state_class") not in {"total", "total_increasing"}
        or not rt.hass.services.has_service("recorder", "get_statistics")
    ):
        raise Rejected("energy_stats_missing")
    zone = get_default_time_zone()
    now = datetime.now(zone)
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    yesterday = bool(re.search(r"gestern|yesterday", text))
    start, end = (today - timedelta(days=1), today) if yesterday else (today, now)
    try:
        async with asyncio.timeout(3):
            result = await rt.hass.services.async_call(
                "recorder",
                "get_statistics",
                {
                    "statistic_ids": [item.entity_id],
                    "period": "hour",
                    "types": ["change"],
                    "units": {"energy": "kWh"},
                    "start_time": start.isoformat(),
                    "end_time": end.isoformat(),
                },
                blocking=True,
                return_response=True,
                context=actor.context,
            )
    except (TimeoutError, HomeAssistantError) as err:
        raise Rejected("historical") from err
    require(rt, actor, item)
    rows = (result or {}).get("statistics", {}).get(item.entity_id, [])
    total, cursor = 0.0, start.astimezone(timezone.utc)
    for row in rows:
        try:
            begin, finish = (
                datetime.fromisoformat(row[k]).astimezone(timezone.utc) for k in ("start", "end")
            )
            delta = numeric(row.get("change"))
        except ValueError, TypeError, KeyError:
            raise Rejected("historical") from None
        if begin != cursor or finish <= begin or delta is None:
            raise Rejected("historical")
        if finish > end.astimezone(timezone.utc):
            break
        total += delta
        cursor = finish
    if cursor == start.astimezone(timezone.utc) or yesterday and cursor != end.astimezone(timezone.utc):
        raise Rejected("historical")
    return msg.reply(
        "history_energy",
        name=item.name,
        value=msg.number(total),
        day=start.date().isoformat(),
        until=cursor.astimezone(zone).strftime("%H:%M"),
    )


async def read_rows(rt, actor, msg, pool, text):
    now = datetime.now(timezone.utc)
    rows, skipped = [], set()
    async for item, area, names, priority, actual in search_items(pool):
        require(rt, actor, item)
        state = rt.hass.states.get(item.entity_id)
        if not state or state.state in BAD:
            trace_data.exclude("unavailable")
            skipped.add(area or item.name)
            continue
        if item.domain == "binary_sensor" or actual not in NUMERIC:
            if (
                item.domain == "binary_sensor"
                and re.search(r"offen|open|belegt|occupied|bewegung erkannt", text)
                and state.state != "on"
            ):
                continue
            age = (now - state.last_reported).total_seconds()
            states = {
                "window": ("closed", "open"),
                "door": ("closed", "open"),
                "opening": ("closed", "open"),
                "motion": ("clear", "present"),
                "occupancy": ("clear", "present"),
                "connectivity": ("unreachable", "reachable"),
            }
            if actual in states and state.state in {"on", "off"}:
                value = msg.say(
                    "value",
                    name=item.name,
                    value=msg.say("binary_" + states[actual][state.state == "on"]),
                    unit="",
                ).strip()
            else:
                value = reading(rt, actor, msg, item, "")
            rows.append(
                Observation(
                    item,
                    area,
                    actual,
                    None,
                    value,
                    priority,
                    age < -60 or age > 60 * effective(rt, item).fresh_minutes,
                )
            )
            continue
        try:
            room_temperature = not (TECHNICAL.search(names) or OUTDOOR.search(words(area) + " " + names))
            sample = measure(rt, actor, item, actual, now, room_temperature=room_temperature)
        except Rejected as err:
            if err.key == "denied" or len(pool) == 1:
                raise
            trace_data.exclude(err.key)
            skipped.add(area or item.name)
            continue
        line = msg.say("value", name=item.name, value=msg.number(sample.value), unit=sample.unit).strip()
        rows.append(Observation(item, area, actual, sample, line, priority, sample.stale))
    return rows, skipped


def representatives(rows, role, home, compare):
    groups = defaultdict(list)
    for row in rows:
        item, area, actual, *_ = row
        key = (
            (area or "", actual)
            if role in {"temperature", "humidity", "carbon_dioxide", "air_quality"}
            else (item.device_id or item.entity_id, actual)
        )
        groups[key].append(row)
    result = []
    for bucket in groups.values():
        fresh = [row for row in bucket if not row.stale]
        choices = fresh or bucket
        rank = max(r.priority for r in choices)
        best = [r for r in choices if r.priority == rank]
        for _ in range(len(bucket) - len(best)):
            trace_data.exclude("priority")
        if len(best) > 1:
            seen = set()
            for row in best:
                item, _, _, sample, *_ = row
                identity = (
                    item.device_id or item.entity_id,
                    words(item.name),
                    sample and (sample.unit, sample.value),
                )
                if identity not in seen:
                    result.append(row)
                    seen.add(identity)
        else:
            result.extend(best)
    if home and len(result) > 1 and not any(r.area or HOME.search(words(r.item.name)) for r in result):
        raise Rejected("ask_location")
    if (home or compare) and any(r.area and not r.stale for r in result):
        result = [r for r in result if r.area or HOME.search(words(r.item.name))]
    return result


def comparison_reply(msg, role, text, result, difference, skipped, known_areas):
    fresh = [r for r in result if r.sample and not r.stale]
    if not fresh:
        raise Rejected("no_fresh" if any(r.stale for r in result) else "unavailable")
    if len({r.sample.unit for r in fresh}) != 1:
        raise Rejected("unit")
    if role == "temperature":
        by_area = defaultdict(list)
        for row in fresh:
            by_area[row.area].append(row)
        skipped.update(known_areas - set(by_area))
        fresh = [r for r in fresh if r.area]
        if any(hi - lo > 1e-6 for lo, hi in selection.intervals(fresh).values()):
            return selection.range_comparison(msg, fresh, difference, bool(COLD.search(text)))
        fresh = [g[0] for g in by_area.values() if g[0].area]
    if not fresh:
        raise Rejected("ambiguous_source")
    low, high = min(r.sample.value for r in fresh), max(r.sample.value for r in fresh)
    end = low if COLD.search(text) else high
    winners = [r for r in fresh if abs(r.sample.value - end) < 0.000001]
    names = ", ".join(sorted({(r.area if role == "temperature" else r.item.name) for r in winners}))
    focus = winners[0].area if len(winners) == 1 else ""
    if not difference and len(winners) > 1 and len(winners) == len(fresh) and role == "temperature":
        line = msg.say("equal_temperature", names=names, value=msg.number(end))
    elif difference:
        if len(fresh) != 2:
            raise Rejected("compare_two")
        line = msg.say("difference", value=msg.number(high - low), unit=fresh[0].sample.unit)
    elif role == "temperature":
        line = msg.say(
            "one_room" if len(fresh) == 1 else "coldest" if COLD.search(text) else "warmest",
            name=names,
            value=msg.number(end),
        )
    else:
        line = msg.say("extreme", name=names, value=msg.number(end), unit=fresh[0].sample.unit)
    skipped.update(known_areas - {r.area for r in fresh})
    covered = {r.area for r in fresh}
    skipped.difference_update(covered)
    selected = [r.item for r in fresh]
    return line, focus, selected


def value_reply(rt, msg, text, role, result, skipped):
    selected = [r.item for r in result]
    focus = result[0].area if len({r.area for r in result}) == 1 else ""
    lines = []
    for item, area, actual, sample, value, _, stale in result[:MAX_SPOKEN]:
        line = f"{area}: {value}" if area and area.casefold() not in item.name.casefold() else value
        if not area:
            line += " " + msg.say("unassigned_area")
        if stale:
            stamp = sample.updated if sample else rt.hass.states.get(item.entity_id).last_reported
            line += " " + msg.say(
                "stale", time=stamp.astimezone(get_default_time_zone()).strftime("%d.%m.%Y %H:%M")
            )
        lines.append(line)
    if role in selection.CLIMATE and not any(r.stale for r in result) and msg.settings["length"] < 85:
        line = selection.compact(msg, role, result)
    else:
        line = ". ".join(lines)
    skipped.difference_update(r.area or r.item.name for r in result)
    if len(result) > MAX_SPOKEN:
        line += " " + msg.say("more_sources", count=len(result) - MAX_SPOKEN)
    if role == "air_quality" and len({r.role for r in result}) == 1:
        line += " " + msg.say("air_partial")
    if role == "illuminance" and re.search(r"zu dunkel|too dark", text):
        line += " " + msg.say("light_assessment")
    if text.startswith(("warum", "wieso", "why")):
        line += " " + msg.say("co2_cause" if role == "carbon_dioxide" else "reading_cause")
    return line, focus, selected


async def query(rt, actor, msg, sess, text, role, items, previous=()):
    detail = bool(previous and selection.DETAIL.search(text))
    if detail:
        role = previous[0]
    known, areas, floors = where(rt, actor, text, previous)
    # A short change of measurement after a temperature comparison retains
    # only a single, still visible winner. An explicit room always takes priority.
    if (
        role == "humidity"
        and (not previous or (len(previous) >= 4 and previous[3] and previous[0] == "temperature"))
        and not areas
        and not floors
        and re.fullmatch(r"und (?:wie feuchte?(?: ist es)?|(?:die )?(?:luft)?feuchtigkeit)", text)
    ):
        if not previous:
            raise Rejected("ask_location")
        refs = valid_refs(rt, actor, previous)
        if not previous[2] or not any(item.area == previous[2] for item in refs):
            raise Rejected("ask_location")
        areas.add(previous[2])
    if previous and THERE.search(text):
        valid_refs(rt, actor, previous)
    compare = bool(COMPARISON.search(text))
    difference = bool(DIFFERENCE.fullmatch(re.sub(r"^(?:und |and )?", "", text)))
    if difference and (not previous or len(previous) < 4 or not previous[3]):
        return msg.reply("compare_two", ask=True)
    if previous and re.search(r"\b(?:kaelteste|waermste|kuehlste)\b", text) and not role:
        role = previous[0]
    follow = FOLLOW_AREA.fullmatch(text) if previous else None
    if not role and previous and (compare or difference or follow and areas):
        role = previous[0]
    if not role:
        return None
    if not items and not actor.users:
        raise Rejected("unidentified" if not actor.context.user_id else "profile_denied")
    if not items and (actor.personal or rt.db.grants and not actor.shared):
        raise Rejected("read_grant_missing")
    compare = compare or difference
    sites = {
        words(m[1])
        for label in lr.async_get(rt.hass).async_list_labels()
        if (m := SITE_LABEL.match(label.name)) and contains(text, m[1])
    }
    if len(sites) > 1:
        raise Rejected("ask_location")
    site = next(iter(sites), "") or alternate_site(text)
    home = bool(HOME.search(text) or contains(text, rt.hass.config.location_name))
    outdoor = bool(OUTDOOR.search(text))
    device_words = device_terms(text)
    own_power = (
        role == "battery" and selection.PHONE.search(text) and re.search(r"\b(?:mein\w*|my)\b", text)
    )
    if own_power:
        items = selection.battery_items(rt, actor, text, items)
        device_words = set()
    history = role == "energy" and HISTORY.search(text)
    if (
        OTHER_PERIOD.search(text)
        or PERIOD.search(text)
        and history
        or re.search(r"\b(?:gestern|yesterday)\b", text)
        and not history
    ):
        raise Rejected("historical")
    restricted_pool = previous and (
        difference or detail or re.search(r"wo ist es waermer|where is it warmer", text)
    )
    if restricted_pool:
        items = valid_refs(rt, actor, previous)
        if difference or detail:
            areas = set(previous[4]) if len(previous) > 4 else set()
    roles = (
        {"carbon_dioxide", "humidity", "aqi", "pm25", "pm10", "volatile_organic_compounds"}
        if role == "air_quality"
        else {role}
    )
    scope = (
        "area"
        if areas
        else "floor"
        if floors
        else "home"
        if home
        else "outdoor"
        if outdoor
        else "site"
        if site
        else "unspecified"
    )
    trace(rt, "comparison" if compare else "measurement", role, scope)
    # A user-specified room may also exist solely as a correction, a floor or a device label.
    location = re.search(r"\b(?:im|in der|in dem|in the|in) (.+?)(?: jetzt| gerade| heute| today|$)", text)
    location_term = location[1] if location and not (areas or floors or home or site or outdoor) else ""
    if location_term in {"ppm", "percent", "prozent"}:
        location_term = ""
    requested_ids = equipment.guard_read(rt, actor, text) if role in selection.CLIMATE else set()
    technical = TECHNICAL.search(text) if role == "temperature" else None
    # A request for a derived sensor must never fall back to a room reading.
    # Require an exact name or ID, then apply the same area and site filters.
    derived = ""
    if role in selection.CLIMATE and not (compare or detail or history):
        derived = next((form for form in ("trend", "setpoint") if VARIANT[form].search(text)), "")
    named_values = []
    pool, conflicts, known_areas = [], False, set(areas)
    unlocated = False
    async for item in search_items(items):
        # A question about another battery must not fall through to a
        # Companion phone just because it has the same measurement type.
        if role == "battery" and item.platform == "mobile_app" and not own_power:
            continue
        if requested_ids and item.entity_id not in requested_ids:
            continue
        if role == "availability":
            if item.domain in {"device_tracker", "person"}:
                continue
        elif item.domain not in {"sensor", "binary_sensor"} and not (
            item.domain == "climate" and role == "temperature"
        ):
            trace_data.exclude("type")
            continue
        grant = effective(rt, item)
        if (
            role != "availability"
            and item.kind
            and item.kind not in roles
            and grant.role not in roles
            and not ("ventilation" in roles or item.kind == "enum")
        ):
            trace_data.exclude("metric")
            continue
        if floors and item.floor not in floors:
            trace_data.exclude("floor")
            continue
        if areas and item.area and item.area not in areas and not grant.room:
            trace_data.exclude("area")
            continue
        require(rt, actor, item)
        state = rt.hass.states.get(item.entity_id)
        src = equipment.source(item, grant, known, state)
        info = src.meaning
        if role != "availability" and info.role not in roles:
            trace_data.exclude("metric")
            continue
        area, names, source_site, all_names = src.area, src.names, src.site, src.labels
        if technical and not contains(all_names, technical[0]):
            continue
        requested_site = site or (source_site if contains(text, source_site) else "")
        if home and not (
            area
            or source_site
            or HOME.search(all_names)
            or contains(all_names, rt.hass.config.location_name)
        ):
            trace_data.exclude("location_unknown")
            unlocated = True
            continue
        if (
            source_site
            and source_site != requested_site
            and not (HOME.search(source_site) or contains(source_site, rt.hass.config.location_name))
        ):
            trace_data.exclude("site")
            continue
        if not selection.suitable(item, info, source_site, requested_site) and not info.conflict:
            trace_data.exclude("site")
            continue
        if role != "availability" and info.conflict:
            trace_data.exclude("unit_conflict")
            conflicts = True
            continue
        explicit = item.entity_id in requested_ids or contains(text, item.entity_id)
        special = (
            role in selection.CLIMATE
            and info.form in {"trend", "setpoint"}
            and not (compare or detail or history)
            and (explicit or (info.form == derived and contains(text, item.name)))
        )
        if derived and (not special or info.form != derived):
            continue
        if (
            role not in {"ventilation", "availability"}
            and not special
            and info.form != "current"
            and not (info.form == "equipment" and (technical or requested_ids))
            and not (info.form == "weather" and outdoor)
        ):
            trace_data.exclude("measurement_kind")
            continue
        if (
            areas
            and area not in areas
            or location_term
            and not (contains(all_names, location_term) or contains(item.floor, location_term))
        ):
            trace_data.exclude("area")
            continue
        if (
            outdoor
            and not OUTDOOR.search(all_names)
            or not outdoor
            and role in {"temperature", "humidity", "carbon_dioxide", "air_quality"}
            and OUTDOOR.search(all_names)
        ):
            trace_data.exclude("outdoor")
            continue
        if special:
            named_values.append((item, info.form))
            if len(named_values) > 1:
                raise Rejected("which_source")
            continue
        if (
            device_words
            and not (areas or home)
            and not any(t in text for t in ("co2", "temperatur", "luftfeucht"))
            and not any(contains(names, token) for token in device_words)
            and not (device_words & {"handy", "phone"} and item.platform == "mobile_app")
        ):
            continue
        if (
            history
            and re.search(r"einspeis|erzeugung|feed in|export|production|generation", names)
            and not re.search(r"einspeis|erzeug|export|production|generation", text)
        ):
            continue
        if compare and role == "temperature" and not area:
            trace_data.exclude("location_unknown")
            continue
        if area:
            known_areas.add(area)
        if role == "availability":
            if state is not None and state.state not in BAD:
                continue
        priority = selection.rank(item, grant, info.role, area, names, info)
        pool.append(Source(item, area, names, priority, info.role))
        if len(pool) > 128:
            trace(rt, "clarify", role, scope, len(pool))
            sess.pending = {"type": "location", "role": role}
            return msg.reply("narrow_sources", ask=True)
    if named_values:
        item, form = named_values[0]
        require(rt, actor, item)
        # The broader trend family also includes dew points and heat indices.
        # Only a difference in the sensor's own name or ID is a signed change.
        delta = form == "trend" and bool(
            re.search(
                r"differenz|delta|difference|anstieg|abfall|aenderung|zunahme|abnahme",
                words(item.name + " " + item.entity_id),
            )
        )
        return msg.read_reply("named_" + form, text=reading(rt, actor, msg, item, role, delta=delta))
    if derived:
        raise Rejected("no_sensor")
    if device_words and role not in {"availability"}:
        matched = [
            r
            for r in pool
            if any(contains(r.names, token) for token in device_words)
            or device_words & {"handy", "phone"}
            and r.item.platform == "mobile_app"
        ]
        if (
            matched
            or not (areas or home)
            and not any(t in text for t in ("co2", "temperatur", "luftfeucht"))
        ):
            pool = matched
    trace(rt, "history" if history else "comparison" if compare else "measurement", role, scope, len(pool))
    if role == "data_size" and re.search(r"frei|free|available|verfuegbar", text):
        pool = [row for row in pool if re.search(r"frei|free|available|verfuegbar", row.names)]
    if role == "data_rate" and re.search(r"download|upload", text):
        pool = [row for row in pool if ("download" if "download" in text else "upload") in row.names]
    if role == "availability":
        for item, *_ in pool:
            require(rt, actor, item)
        return msg.reply(
            "availability_list",
            names=", ".join(r.item.name for r in pool[:MAX_SPOKEN]) or msg.say("none_matched"),
            count=len(pool),
        )
    if not pool:
        if unlocated:
            raise Rejected("ask_location")
        if conflicts:
            raise Rejected("unit")
        # Only the owner can administer grants. Use registry metadata here, never a blocked state.
        if actor.owner and not (site or outdoor or location_term or device_words):
            async for item in search_items(rt.catalog.items.values()):
                if (
                    item.kind in roles
                    and not item.restricted
                    and not item.excluded
                    and item.entity_id not in rt.db.grants
                    and (not areas or item.area in areas)
                    and (not floors or item.floor in floors)
                    and not alternate_site(words(item.name + " " + item.area))
                    and not any(SITE_LABEL.match(label) for label in item.labels)
                ):
                    raise Rejected("read_grant_missing")
        raise Rejected("no_sensor")
    if history and 1 < len(pool) <= 8:
        sess.pending = {
            "type": "meter",
            "text": "yesterday" if re.search(r"gestern|yesterday", text) else "today",
            "ids": tuple((row.item.entity_id, row.item.identity) for row in pool),
        }
        return msg.reply("choose", ask=True, names=", ".join(r.item.name for r in pool))
    if history:
        return await energy_history(rt, actor, msg, [r.item for r in pool], text)
    if own_power and len(pool) > 1:
        sess.pending = {
            "type": "select",
            "ids": tuple((p.item.entity_id, p.item.identity) for p in pool),
            "action": "",
            "pct": None,
            "role": role,
        }
        return msg.reply("choose", names=", ".join(p.item.name for p in pool), ask=True)
    contacts = role in {"window", "door", "opening"}
    rows, skipped = await read_rows(rt, actor, msg, pool, "" if contacts else text)
    if contacts and rows:
        rows, summary = selection.contacts(rt, rows, skipped, msg)
        if summary:
            return Reply(summary + (" " + msg.say("contact_unknown") if skipped else ""))
        if re.search(r"offen|open", text):
            rows = [r for r in rows if rt.hass.states.get(r.item.entity_id).state == "on"]
            if not rows and skipped:
                return msg.reply("contact_unknown")
    if not rows:
        if not skipped and role in BINARY:
            return msg.reply("none_active")
        raise Rejected("unavailable")
    result = representatives(rows, role, home, compare)
    if not result:
        raise Rejected("ask_location")
    trace_data.record(
        result_count=len(result),
        selection="preferred" if any(r.priority >= 100 for r in result) else "automatic",
    )
    skipped.difference_update(r.area or r.item.name for r in result if not r.stale)
    if detail:
        selected_ids = {r.item.entity_id for r in result}
        lines = [
            r.line
            + " ("
            + msg.say("source_primary" if r.item.entity_id in selected_ids else "source_secondary")
            + ")"
            for r in rows[:MAX_SPOKEN]
            if not r.stale
        ]
        sess.kind, sess.measurement, sess.role = "read", previous, role
        sess.ids = previous[1]
        return Reply(". ".join(lines) if lines else msg.say("no_fresh"))
    if compare:
        try:
            line, focus, selected = comparison_reply(
                msg, role, text, result, difference, skipped, known_areas
            )
        except Rejected as err:
            if err.key != "compare_two":
                raise
            sess.kind, sess.role, sess.measurement = "read", role, previous
            return msg.reply("compare_two", ask=True)
    else:
        line, focus, selected = value_reply(rt, msg, text, role, result, skipped)
    if any(
        p.priority >= 100
        and any(r.area == p.area and r.role == p.role and r.priority < 100 for r in result)
        for p in pool
    ):
        line += " " + msg.say("source_fallback")
    if skipped:
        line += " " + msg.say("missing_rooms", names=", ".join(sorted(skipped)[:MAX_SPOKEN]))
    sess.kind, sess.role = "read", role
    sess.ids = tuple((i.entity_id, i.identity) for i in selected[:MAX_SPOKEN])
    prior = previous if follow and not compare and not THERE.search(text) else ()
    base = context([p.item for p in pool], role, focus, prior)
    sess.measurement = (*base, compare, tuple(sorted(areas))[:MAX_SPOKEN])
    return Reply(line, completed_read="read" if not history else "")
