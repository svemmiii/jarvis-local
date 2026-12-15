"""Fresh, permission-checked measurements and home-location forecasts."""

from __future__ import annotations

import asyncio
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from math import isfinite
from time import time

from homeassistant.components.sensor import DEVICE_CLASS_UNITS
from homeassistant.components.sensor.const import UNIT_CONVERTERS
from homeassistant.exceptions import HomeAssistantError
from homeassistant.util.dt import get_default_time_zone

from .access import permitted, require
from .bindings import bound
from .intents import search_items
from .metadata import NORMAL_UNIT, NUMERIC
from .model import Rejected, Reply, words
from .policy import effective
from .presence_sources import measurement

UNITS = {"temperature": "°C", "humidity": "%", "carbon_dioxide": "ppm", "power": "W"}
BAD = {"", "unknown", "unavailable", "none"}
NON_ROOM = re.compile(
    r"aussen|outdoor|outside|forecast|vorhersage|prognose|trend|ableit|derivat|setpoint|soll|cpu|processor|heizung|heater|kessel|vorlauf|battery|batterie|balcony|balkon|\b(?:vor|hinter|dach|klein)?garten|\bgarden|device temperature|geraetetemperatur|return temp|feels like|gefuehlt|bewertung|rating"
)


@dataclass(frozen=True, slots=True)
class Sample:
    value: float
    unit: str
    updated: datetime
    stale: bool


def numeric(raw):
    if isinstance(raw, bool):
        return None
    try:
        value = float(str(raw).strip().replace(",", "."))
    except ValueError, TypeError, OverflowError:
        return None
    return value if isfinite(value) else None


def matching_role(rt, item, role):
    explicit = effective(rt, item).role
    if explicit:
        return explicit == role
    if role == "weather":
        return item.domain == "weather"
    if item.domain != "sensor" or role not in UNITS or role != item.kind:
        return False
    return not NON_ROOM.search(words(" ".join((item.name, item.entity_id, item.area, item.device))))


def sources(rt, items, role):
    choices = [item for item in items if matching_role(rt, item, role)]
    preferred = [item for item in choices if effective(rt, item).role == role]
    return preferred or choices


async def requested_areas(text, items):
    hits, labels = set(), {}
    async for item in search_items(items):
        if not item.area or item.area in hits:
            continue
        for label in (item.area, *item.area_aliases):
            if not label:
                continue
            if label not in labels:
                labels[label] = bool(re.search(r"(?<!\w)" + re.escape(words(label)) + r"(?!\w)", text))
            if labels[label]:
                hits.add(item.area)
                break
    return hits


def measure(rt, actor, item, role, now, *, room_temperature=True, delta=False):
    require(rt, actor, item)
    state = rt.hass.states.get(item.entity_id)
    thermostat = item.domain == "climate" and role == "temperature"
    if (
        state is None
        or state.state in BAD
        or (
            value := numeric(
                str(state.attributes.get("current_temperature")) if thermostat else state.state
            )
        )
        is None
    ):
        raise Rejected("unavailable")
    unit = str(state.attributes.get("unit_of_measurement") or item.unit)
    if thermostat:
        unit = str(rt.hass.config.units.temperature_unit)
    kind = state.attributes.get("device_class") or item.kind
    if kind and kind != role:
        raise Rejected("unit")
    if role == "temperature":
        if unit == "°F":
            value = (value if delta else value - 32) * 5 / 9
        elif unit == "K":
            value -= 0 if delta else 273.15
        elif unit != "°C":
            raise Rejected("unit")
        if not delta and (value < -273.15 or room_temperature and not -10 <= value <= 55):
            raise Rejected("implausible")
    else:
        if (unit or None) not in DEVICE_CLASS_UNITS.get(role, ()):
            raise Rejected("unit")
        target = NORMAL_UNIT.get(role, unit)
        if target != unit:
            converter = UNIT_CONVERTERS.get(role)
            if not converter or unit not in converter.VALID_UNITS:
                raise Rejected("unit")
            value = converter.convert(value, unit, target)
    if delta and role in {"humidity", "carbon_dioxide"}:
        # Only explicitly addressed differences can be zero or negative.
        if abs(value) > (100 if role == "humidity" else 100000):
            raise Rejected("implausible")
    elif (role in {"humidity", "battery"} and not 0 <= value <= 100) or (
        role == "carbon_dioxide" and not 0 < value <= 100000
    ):
        raise Rejected("implausible")
    ts = state.last_reported
    age = (now - ts).total_seconds()
    return Sample(
        value,
        NORMAL_UNIT.get(role, unit),
        ts,
        age < -60 or age > 60 * effective(rt, item).fresh_minutes,
    )


def reading(rt, actor, msg, item, role, *, delta=False):
    if role not in NUMERIC:
        require(rt, actor, item)
        state = rt.hass.states.get(item.entity_id)
        if not state or state.state.casefold() in BAD:
            raise Rejected("unavailable")
        raw = state.state[:180]
        return msg.say(
            "value",
            name=item.name,
            value=msg.table.get("state_" + raw, raw),
            unit=str(state.attributes.get("unit_of_measurement") or ""),
        ).strip()
    sample = measure(rt, actor, item, role, datetime.now(timezone.utc), delta=delta)
    line = msg.say("value", name=item.name, value=msg.number(sample.value), unit=sample.unit)
    if sample.stale:
        line += " " + msg.say(
            "stale",
            time=sample.updated.astimezone(get_default_time_zone()).strftime("%d.%m.%Y %H:%M"),
        )
    return line


def compare(rt, actor, msg, items, want_max):
    groups = {}
    for item in items:
        if item.area and matching_role(rt, item, "temperature"):
            groups.setdefault(item.area, []).append(item)
    good, missing = {}, []
    now = datetime.now(timezone.utc)
    for area, pool in groups.items():
        subset = sources(rt, pool, "temperature")
        if len(subset) == 1:
            try:
                sample = measure(rt, actor, subset[0], "temperature", now)
                if not sample.stale:
                    good[area] = sample.value
                    continue
            except Rejected as err:
                if err.key == "denied":
                    raise
        missing.append(area)
    if not good:
        raise Rejected("no_sensor")
    if len(good) == 1:
        area, value = next(iter(good.items()))
        line = msg.say("one_room", name=area, value=msg.number(value))
    else:
        extreme = (max if want_max else min)(good.values())
        names = ", ".join(sorted(area for area, v in good.items() if abs(v - extreme) < 0.005))
        line = msg.say("warmest" if want_max else "coldest", name=names, value=msg.number(extreme))
    if missing:
        line += " " + msg.say("missing_rooms", names=", ".join(sorted(missing)))
    return line


def local_day(raw, zone):
    if not isinstance(raw, str):
        return None
    try:
        dt = datetime.fromisoformat(raw)
    except ValueError:
        return None
    if len(raw) == 10:
        return dt.date()
    return dt.astimezone(zone).date() if dt.tzinfo else None


WINDOWS = (
    (r"\b(?:abend\w*|evening)\b", "evening", 18, 24),
    (r"\b(?:nacht|nachts|tonight|overnight)\b", "night", 21, 30),
    (r"\b(?:vormittag|frueh|morning)\b|\b(?:heute|am) morgen\b", "morning", 6, 12),
    (r"\b(?:nachmittag|afternoon)\b", "afternoon", 12, 18),
)


def location_for(rt, actor, msg, text, items):
    """Match only explicitly configured HA weather sources, without sending coordinates."""
    locations = rt.settings["weather_locations"]
    place = "zone.home"
    names = {}
    if actor.owner:
        for zid, row in locations.items():
            zone = bound(rt, row.get("zone"), "zone")
            if zone:
                names[zid] = zone.name
    explicit = {
        zid for zid, name in names.items() if re.search(r"\b" + re.escape(words(name)) + r"\b", text)
    }
    here = re.search(r"\b(?:standort|aufenthaltsort|unterwegs|location|hier|here|where i am)\b", text)
    home = re.search(r"\b(?:zu hause|zuhause|home|heimatstandort)\b", text)
    if len(explicit) > 1:
        raise Rejected("ambiguous_source")
    if explicit:
        place = explicit.pop()
    elif (
        not home
        and not here
        and re.search(
            r"\b(?:in|fuer|for|at|bei|am ort) (?!mir\b|uns\b|ihnen\b|den abend\b|heute\b|morgen\b|today\b|tomorrow\b|the (?:morning|evening|afternoon)\b)",
            text,
        )
    ):
        raise Rejected("home_weather_only")
    elif (
        not home
        and actor.owner
        and (tracker := bound(rt, rt.settings["location_tracker"], "device_tracker"))
    ):
        grant = rt.db.grants.get(tracker.entity_id)
        if grant and grant.role == "gps" and permitted(rt, actor, tracker, 1, fresh=True):
            state = rt.hass.states.get(tracker.entity_id)
            motion = rt.presence.motion.get(tracker.entity_id)
            evidence, _ = measurement(
                state,
                "gps",
                tracker.platform,
                time(),
                grant.fresh_minutes * 60,
                motion[1:] if motion and motion[0] == tracker.identity else None,
            )
            if evidence and evidence.direction == "away":
                raw_zones = state.attributes.get("in_zones", ())
                zone_ids = (
                    set(z for z in raw_zones if isinstance(z, str))
                    if isinstance(raw_zones, (tuple, list, set))
                    else set()
                )
                matches = {
                    zid
                    for zid, name in names.items()
                    if zid in zone_ids or words(name) == words(state.state)
                }
                if len(matches) != 1:
                    raise Rejected("weather_where")
                place = matches.pop()
    if place in locations:
        item = bound(rt, locations[place]["weather"], "weather")
        if not item or item not in items:
            raise Rejected("no_weather")
    else:
        elsewhere = {v["weather"]["entity"] for k, v in locations.items() if k != "zone.home"}
        pool = sources(rt, [i for i in items if i.entity_id not in elsewhere], "weather")
        if len(pool) != 1:
            raise Rejected("ambiguous_source" if pool else "no_weather")
        item = pool[0]
    require(rt, actor, item)
    return item, names.get(place, msg.say("place_home"))


def forecast_range(text, zone):
    now = datetime.now(zone)
    period = next(
        ((name, start, end) for pattern, name, start, end in WINDOWS if re.search(pattern, text)), None
    )
    if re.search(r"uebermorgen|naechst|next week|in \d|wochenende|weekend|gestern|yesterday", text):
        raise Rejected("no_forecast")
    tomorrow = bool(re.search(r"\btomorrow\b|\bmorgen\b", re.sub(r"\b(?:heute|am) morgen\b", "", text)))
    if not (period or tomorrow or re.search(r"\b(?:heute|today|forecast|vorhersage|wird|will)\b", text)):
        return None
    day = now.date() + timedelta(days=int(tomorrow))
    name, low, high = period or ("day", 0, 24)
    midnight = datetime(day.year, day.month, day.day, tzinfo=zone)
    return day, name, midnight + timedelta(hours=low), midnight + timedelta(hours=high)


def forecast_rows(rows, mode, period, zone):
    day, name, start, end = period
    for row in rows[:192]:
        if not isinstance(row, dict):
            continue
        stamp = row.get("datetime")
        if mode in {"daily", "twice_daily"}:
            if mode == "twice_daily" and (
                type(row.get("is_daytime")) is not bool or name == "night" and row["is_daytime"]
            ):
                continue
            if local_day(stamp, zone) == day:
                yield row
            continue
        if not isinstance(stamp, str):
            continue
        try:
            dt = datetime.fromisoformat(stamp)
        except ValueError:
            continue
        if dt.tzinfo is None:
            continue
        local = dt.astimezone(zone)
        if start <= local < end:
            yield row


async def weather(rt, actor, msg, text, items):
    item, place = location_for(rt, actor, msg, text, items)
    state = rt.hass.states.get(item.entity_id)
    if state is None or state.state in BAD:
        raise Rejected("no_weather")
    zone = get_default_time_zone()
    unit = state.attributes.get("temperature_unit")
    unit = unit if unit in {"°C", "°F", "K"} else ""

    def condition(raw):
        return msg.table.get("weather_" + str(raw), msg.say("unknown"))

    if period := forecast_range(text, zone):
        day, name, _, _ = period
        features = state.attributes.get("supported_features")
        if type(features) is not int:
            raise Rejected("no_forecast")
        mode = "daily" if name == "day" and features & 1 else "hourly" if features & 2 else None
        if mode is None and name in {"day", "night"} and features & 4:
            mode = "twice_daily"
        if mode is None:
            raise Rejected("no_forecast")
        try:
            async with asyncio.timeout(2):
                response = await rt.hass.services.async_call(
                    "weather",
                    "get_forecasts",
                    {"entity_id": item.entity_id, "type": mode},
                    blocking=True,
                    return_response=True,
                    context=actor.context,
                )
        except (HomeAssistantError, TimeoutError) as err:
            raise Rejected("no_forecast") from err
        if location_for(rt, actor, msg, text, items) != (item, place):
            raise Rejected("no_weather")
        result = response.get(item.entity_id) if isinstance(response, dict) else None
        all_rows = result.get("forecast") if isinstance(result, dict) else None
        rows = list(forecast_rows(all_rows, mode, period, zone)) if isinstance(all_rows, list) else []
        if not rows:
            raise Rejected("no_forecast")
        conditions = list(dict.fromkeys(condition(row.get("condition")) for row in rows))
        line = msg.say(
            "forecast_place",
            place=place,
            day=day.isoformat(),
            period=msg.say("period_" + name),
            condition=", ".join(conditions),
            name=item.name,
        )
        highs = [v for row in rows if (v := numeric(row.get("temperature"))) is not None]
        lows = (
            highs
            if mode == "hourly"
            else [v for row in rows if (v := numeric(row.get("templow"))) is not None]
        )
        if mode == "twice_daily":
            # Twice-daily providers report the daytime high and nighttime low
            # as temperature, selected by their is_daytime field.
            highs = [
                v
                for row in rows
                if row["is_daytime"] and (v := numeric(row.get("temperature"))) is not None
            ]
            lows += [
                v
                for row in rows
                if not row["is_daytime"] and (v := numeric(row.get("temperature"))) is not None
            ]
        if unit and highs:
            line += " " + msg.say("forecast_high", value=msg.number(max(highs)), unit=unit)
        if unit and lows:
            line += " " + msg.say("forecast_low", value=msg.number(min(lows)), unit=unit)
        rain = [
            v
            for row in rows
            if (v := numeric(row.get("precipitation_probability"))) is not None and 0 <= v <= 100
        ]
        if rain:
            line += " " + msg.say("forecast_rain", value=msg.number(max(rain)))
        return Reply(line)
    temp = numeric(state.attributes.get("temperature"))
    extra = f", {msg.number(temp)} {unit}" if temp is not None and unit else ""
    line = msg.say(
        "weather_place", place=place, name=item.name, condition=condition(state.state), extra=extra
    )
    age = (datetime.now(timezone.utc) - state.last_reported).total_seconds()
    grant = effective(rt, item)
    if age < -60 or age > (grant.fresh_minutes if grant.role else 60) * 60:
        line += " " + msg.say("stale", time=state.last_reported.astimezone(zone).strftime("%d.%m.%Y %H:%M"))
    return Reply(line)
