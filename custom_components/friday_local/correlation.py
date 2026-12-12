"""Admin-requested, read-only evidence for a possible light power relationship."""

import asyncio
from bisect import bisect_left
from datetime import UTC, datetime
from time import time

from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.recorder import get_instance
from homeassistant.util.dt import get_default_time_zone

from .access import check_actor, require
from .model import Rejected
from .policy import effective


def compare(switch, light, zone):
    power = []
    last = None
    for t, state in switch:
        if state in {"on", "off"} and last in {"on", "off"} and state != last:
            power.append((t, state == "on"))
        last = state
    changes = []
    last = None
    for t, state in light:
        available = state not in {"unknown", "unavailable"}
        if last is not None and last != available:
            changes.append((t, available))
        last = available
    stamps = [t for t, _ in changes]
    support = 0
    days = set()
    used = set()
    kinds = set()
    for pos, (t, on) in enumerate(power):
        ix = bisect_left(stamps, t)
        end = min(t + 90, power[pos + 1][0] if pos + 1 < len(power) else t + 90)
        if ix < len(stamps) and stamps[ix] < end and changes[ix][1] == on and ix not in used:
            support += 1
            used.add(ix)
            kinds.add(on)
            days.add(datetime.fromtimestamp(t, zone).date())
    contra = len(power) - support + len(changes) - len(used)
    return {
        "type": "candidate",
        "support": support,
        "counter": contra,
        "days": len(days),
        "candidate": support >= 5 and len(days) >= 3 and len(kinds) == 2 and support >= 3 * contra,
    }


def fetch(hass, pins, zone, end):
    from homeassistant.components.recorder.history import state_changes_during_period

    values = []
    # Shared window starts after creation of both identities. Cap rows across both sources.
    start = max(end - 30 * 86400, *(created for _, created in pins))
    for eid, _ in pins:
        states = state_changes_during_period(
            hass,
            datetime.fromtimestamp(start, UTC),
            datetime.fromtimestamp(end, UTC),
            entity_id=eid,
            limit=5001,
            include_start_time_state=False,
        ).get(eid, [])
        if len(states) > 5000:
            raise Rejected("history_limit")
        values.append([(s.last_updated.timestamp(), s.state) for s in states])
    return compare(*values, zone)


async def investigate(rt, actor, changes):
    await check_actor(rt, actor)
    if not actor.users[0].is_admin or actor.shared:
        raise Rejected("denied")
    refs = []
    for field in ("supply", "light"):
        eid = changes.get(field)
        item = rt.catalog.live(eid) if isinstance(eid, str) else None
        if not item or item.domain != ("switch" if field == "supply" else "light"):
            raise Rejected("relation_invalid")
        require(rt, actor, item, 2)
        if field == "supply" and effective(rt, item).purpose != "lighting":
            raise Rejected("denied")
        refs.append(item)
    try:
        db = get_instance(rt.hass)
    except KeyError as exc:
        raise Rejected("history_off") from exc
    if len(rt.recorder.jobs) >= 2:
        raise Rejected("busy")
    registry = er.async_get(rt.hass)
    pins = []
    for item in refs:
        row = registry.async_get(item.entity_id)
        if not row or db.entity_filter is not None and not db.entity_filter(item.entity_id):
            raise Rejected("history_empty")
        pins.append((item.entity_id, row.created_at.timestamp()))
    task = db.async_add_executor_job(fetch, rt.hass, pins, get_default_time_zone(), time())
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
    for i in refs:
        require(rt, actor, i, 2)
    return result
