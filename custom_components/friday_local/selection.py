"""Read-only evidence, equipment ownership and interval arithmetic for indoor readings."""

import re
from collections import defaultdict

from . import trace_data
from .bindings import bound
from .metadata import HOME, correction
from .model import Rejected, words
from .policy import personal_power
from .profiles import personal

CLIMATE = {"temperature", "carbon_dioxide", "humidity"}
TOLERANCE = {"temperature": 0.3, "humidity": 3.0, "carbon_dioxide": 50.0}
DETAIL = re.compile(
    r"(?:welche|welcher|welchen|was fuer|welches|which|what).*(?:sensor|quelle|messstelle|source)|(?:alle|all) (?:quellen|sensoren|sources)|woher (?:hast|kommt|weisst|stamm)"
)
GROUP = re.compile(r"\b(?:allg|allgemein|gruppe|gesamt|sammel\w*|alle|group|all|aggregate)\b")
PHONE = re.compile(r"\b(?:handy|smartphone|telefon|mobile phone|phone|tablet)s?\b")


def suitable(item, info, site, requested_site, named=False):
    """Reject unlocated remote copies and incompatible or derived measurements on every read path."""
    if info.conflict or requested_site and site != requested_site:
        return False
    if item.platform == "remote_homeassistant" and not (requested_site and site == requested_site):
        return False
    if site and not (HOME.search(site) or requested_site == site or named):
        return False
    return True


def rank(item, grant, role, area, names, info):
    score = 2 * bool(area or HOME.search(names)) + int(info.source == "ha")
    if grant.role:
        return 100 + score
    if role in CLIMATE:
        if item.domain == "climate" or re.search(r"thermostat|heizkoerper|radiator|trv\b", names):
            return 5 + score
        if re.search(
            r"raumluft|raumtemperatur|raumklima|room air|room temperature|ambient temperature|lufttemperatur|innenraum|raumfuehler",
            names,
        ):
            return 30 + score
        if role == "temperature" and re.search(r"co2|multi ?sensor|kombisensor|motion|bewegung", names):
            return 12 + score
        return 18 + score
    return score


def battery_items(rt, actor, text, items):
    """Only explicit bindings may associate an additional account with its phone."""
    what = PHONE.search(text)
    if not what or not re.search(r"\b(?:mein\w*|my)\b", text):
        return items
    key = "tablets" if "tablet" in what[0] else "phones"
    refs = (
        rt.settings.get("owner_" + key, ())
        if actor.owner
        else personal(rt.settings, actor.key).get(key, ())
        if actor.personal
        else ()
    )
    if not refs and (actor.owner or actor.personal):
        if not rt.settings.get("adopt_existing") and (matches := personal_power(rt, actor.key, items, key)):
            return matches
    if refs:
        selected = [i for ref in refs if (i := bound(rt, ref, "sensor")) and i in items]
        if not selected:
            raise Rejected(
                "read_grant_missing" if any(bound(rt, ref, "sensor") for ref in refs) else "device_binding"
            )
        return selected
    # Preserve a unique owner label from 0.1.2. Never fall back to any mobile_app battery.
    if actor.owner:
        others = {
            r["entity"]
            for p in rt.settings.get("profiles", {}).values()
            for k in ("phones", "tablets")
            for r in p.get(k, ())
        }
        match = []
        for i in items:
            if i.domain != "sensor" or i.platform == "mobile_app" or i.entity_id in others:
                continue
            alias, _ = correction(i, rt.db.grants.get(i.entity_id))
            if any(
                words(label)
                in {
                    what[0].removesuffix("s"),
                    "mein " + what[0].removesuffix("s"),
                    "my " + what[0].removesuffix("s"),
                }
                for label in (i.name, alias, *i.aliases)
            ):
                match.append(i)
        if match:
            return match
    raise Rejected("device_binding")


def contacts(rt, rows, skipped, msg):
    groups = []
    singles = []
    for row in rows:
        state = rt.hass.states.get(row.item.entity_id)
        if (
            row.item.platform == "group"
            or "entity_id" in state.attributes
            or GROUP.search(words(row.item.name + " " + row.item.entity_id))
        ):
            groups.append(row)
        else:
            singles.append(row)
    if not groups:
        return rows, ""
    if any(rt.hass.states.get(row.item.entity_id).state == "on" for row in singles):
        return singles, ""
    if any(rt.hass.states.get(row.item.entity_id).state == "on" and not row.stale for row in groups):
        kind = groups[0].role
        return [], msg.say("group_" + kind + "_open" if kind in {"window", "door"} else "group_open")
    if (
        not singles
        and not skipped
        and all(not row.stale and rt.hass.states.get(row.item.entity_id).state == "off" for row in groups)
    ):
        return [], msg.say("group_closed")
    return singles or groups, ""


def intervals(rows):
    by_area = defaultdict(list)
    for r in rows:
        by_area[r.area].append(r.sample.value)
    return {k: (min(v), max(v)) for k, v in by_area.items()}


def span(msg, low, high):
    return (
        msg.number(low)
        if abs(high - low) < 1e-6
        else msg.say("range_value", low=msg.number(low), high=msg.number(high))
    )


def range_comparison(msg, rows, difference, cold):
    bounds = intervals(rows)
    lower = sorted(bounds, key=lambda a: bounds[a][0])
    if not lower:
        raise Rejected("ambiguous_source")
    labels = ", ".join(f"{k} {span(msg, *bounds[k])} °C" for k in lower[:12])
    winner = next(
        (
            k
            for k, (lo, hi) in bounds.items()
            if all(
                k == other or (hi < other_lo if cold else lo > other_hi)
                for other, (other_lo, other_hi) in bounds.items()
            )
        ),
        "",
    )
    if difference and len(lower) != 2:
        raise Rejected("compare_two")
    if len(lower) < 2 or not winner:
        line = msg.say("overlap", ranges=labels)
        winner = ""
    elif difference:
        a, b = (bounds[k] for k in lower)
        line = msg.say("difference", value=span(msg, b[0] - a[1], b[1] - a[0]), unit="°C")
    else:
        line = msg.say("coldest" if cold else "warmest", name=winner, value=span(msg, *bounds[winner]))
        line += " " + labels + "."
    if any(hi - lo > 0.300001 for lo, hi in bounds.values()):
        line += " " + msg.say("disagree")
    trace_data.record(selection="range", result_count=len(bounds))
    return line, winner, [r.item for r in rows]


def compact(msg, role, rows):
    lines = []
    unit = rows[0].sample.unit
    for area, (low, high) in list(intervals(rows).items())[:12]:
        if high - low > TOLERANCE[role] + 1e-6 or role == "humidity" and low == 0:
            samples = [r for r in rows if r.area == area]
            values = ", ".join(f"{r.item.name} {msg.number(r.sample.value)} {unit}" for r in samples[:8])
            reason = msg.say("history_suspect_live") if role == "humidity" and low == 0 else ""
            if high - low > TOLERANCE[role] + 1e-6:
                reason += " " + msg.say("disagree")
            lines.append(" ".join(v for v in (area, values, reason.strip()) if v))
            continue
        key = "room_" + role if area else "home_" + role
        line = msg.say(key, area=area, value=span(msg, low, high), unit=unit)
        if not area:
            line += " " + msg.say("unassigned_area")
        lines.append(line)
    return " ".join(lines)
