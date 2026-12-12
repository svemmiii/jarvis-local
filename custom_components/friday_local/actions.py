"""Dispatch once, with bounded state observation and fresh authorization checks."""

import asyncio
from contextlib import nullcontext

from homeassistant.components.light import brightness_supported
from homeassistant.core import callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import async_track_state_change_event

from . import trace_data
from .access import check_actor, require
from .const import MAX_GROUP
from .model import Rejected


def confirmed(state, action, pct):
    if not state or state.state != ("off" if action == "off" or pct == 0 else "on"):
        return False
    if action != "level" or pct == 0:
        return True
    brightness = state.attributes.get("brightness")
    return isinstance(brightness, (int, float)) and abs(brightness - round(255 * pct / 100)) <= 2


async def switch(rt, actor, items, action, pct, *, guard=None, repeat=False):
    ids = {item.entity_id for item in items}
    if not ids or len(ids) != len(items) or len(ids) > MAX_GROUP:
        raise Rejected("too_many")
    if (
        action not in ("on", "off", "level")
        or action != "level"
        and pct is not None
        or action == "level"
        and (type(pct) is not int or not 0 <= pct <= 100)
    ):
        raise Rejected("unsupported")

    def ready(item):
        if ("brightness" if action == "level" else action) in rt.settings.get("blocked_functions", ()) or (
            action == "level" and ("on" if pct else "off") in rt.settings.get("blocked_functions", ())
        ):
            raise Rejected("feature")
        if item.domain not in {"light", "fan", "switch"}:
            raise Rejected("unsupported")
        if guard:
            guard()
        require(rt, actor, item, 2)
        state = rt.hass.states.get(item.entity_id)
        if not state or state.state not in ("on", "off") or "entity_id" in state.attributes:
            raise Rejected("unavailable")
        if action == "level":
            modes = state.attributes.get("supported_color_modes")
            if (
                item.domain != "light"
                or not isinstance(modes, (list, tuple, set, frozenset))
                or not all(isinstance(mode, str) for mode in modes)
                or not brightness_supported(modes)
            ):
                raise Rejected("unsupported")

    for item in items:
        ready(item)
    if not guard and hasattr(rt, "planner"):
        for key, row in list(rt.planner.tasks.items()):
            if row["entity"] in ids:
                await rt.planner.cancel(key, "overridden")
    changed = asyncio.Event()
    started = asyncio.get_running_loop().time()
    already = set()
    limit = rt.settings.get("confirmation_seconds", 3)
    trace_data.record(stage="dispatch", target_count=len(items), confirmation_limit_s=limit)
    errors = set()
    sent = set()

    @callback
    def update(_event):
        changed.set()

    unsub = async_track_state_change_event(rt.hass, list(ids), update)

    def matches():
        result = set()
        for item in items:
            if item.entity_id in sent or item.entity_id in already:
                require(rt, actor, item, 2)
                if confirmed(rt.hass.states.get(item.entity_id), action, pct):
                    result.add(item.entity_id)
        return result

    try:
        try:
            loop = asyncio.get_running_loop()
            deadline = loop.time() + limit
            async with asyncio.timeout_at(deadline):
                for item in items:
                    await check_actor(rt, actor)
                    # Integrations can swallow cancellation. Never start the next
                    # service after cancellation or an expired absolute deadline.
                    if asyncio.current_task().cancelling():
                        raise asyncio.CancelledError
                    if loop.time() >= deadline:
                        raise TimeoutError
                    ready(item)
                    if not repeat and confirmed(rt.hass.states.get(item.entity_id), action, pct):
                        already.add(item.entity_id)
                        continue
                    data = {"entity_id": item.entity_id}
                    service = "turn_off" if action == "off" or pct == 0 else "turn_on"
                    if action == "level" and pct:
                        data["brightness_pct"] = pct
                    sent.add(item.entity_id)
                    try:
                        async with getattr(rt, "hardware_slots", nullcontext()):
                            await check_actor(rt, actor)
                            ready(item)
                            await rt.hass.services.async_call(
                                item.domain, service, data, blocking=True, context=actor.context
                            )
                    except HomeAssistantError:
                        errors.add(item.entity_id)
                trace_data.record(stage="confirmation", sent=len(sent), already=len(already))
                while (matches() | errors) != ids:
                    if asyncio.current_task().cancelling():
                        raise asyncio.CancelledError
                    if loop.time() >= deadline:
                        raise TimeoutError
                    changed.clear()
                    await changed.wait()
        except TimeoutError:
            pass
        for item in items:
            require(rt, actor, item, 2)
        await check_actor(rt, actor)
        ok = matches() - errors
        trace_data.record(
            sent=len(sent),
            confirmed=len(ok & sent),
            unconfirmed=len(sent - errors - ok),
            failed=len(errors) + len(ids - sent - already),
            already=len(already),
            dispatch_ms=round((loop.time() - started) * 1000, 1),
        )
        return ok, sent, errors
    finally:
        unsub()
