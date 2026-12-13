"""X01/X22. Keep a single admission and make room for HA between consecutive turns."""

import asyncio
import math

import pytest
from test_runtime import message
from test_v014 import lamp

from custom_components.friday_local import context, runtime
from custom_components.friday_local.model import Rejected


@pytest.mark.parametrize("stamp", [math.nextafter(8191.0, 0), math.nextafter(8191.0, math.inf), 1300.25])
def test_expiry_at_adjacent_floats(monkeypatch, stamp):
    now = stamp
    monkeypatch.setattr(context, "monotonic", lambda: now)
    slots = context.Dialogs()
    for i in range(512):
        slots.admit(i)
    deadline = stamp + 120
    for now in (math.nextafter(deadline, 0), deadline):
        assert slots.replay_full()
        with pytest.raises(Rejected, match="duplicate"):
            slots.admit(0)
        with pytest.raises(Rejected, match="busy"):
            slots.admit("new")
        assert len(slots.seen) == 512
    now = math.nextafter(deadline, math.inf)
    assert not slots.replay_full()
    slots.admit("new")
    assert list(slots.seen) == ["new"]


async def test_exact_deadline_never_repeats_a_write(installed, monkeypatch):
    _, _, owner = installed
    rt, eid, calls, _ = await lamp(installed)
    now = math.nextafter(8191.0, 0)
    monkeypatch.setattr(context, "monotonic", lambda: now)
    command = message(owner, "Schalte das Fensterlicht ein")
    await rt.handle(command, "write")
    assert [row[:2] for row in calls] == [("turn_on", eid)]
    now += 120
    assert (await rt.handle(command, "repeat"))[0] == rt.messages("de").say("duplicate")
    assert len(calls) == 1


async def test_ha_can_progress_between_local_answers(installed):
    hass, _, owner = installed
    rt, _, calls, _ = await lamp(installed)
    marks = []
    for i in range(20):
        hass.loop.call_soon(marks.append, i)
        answer, _ = await rt.handle(message(owner, "Ist das Fensterlicht an?"), "read")
        assert "ausgeschaltet" in answer
        assert marks == list(range(i + 1))
    assert not calls and not rt.requests and not rt.identifying


async def test_stop_during_initial_scheduling(installed):
    _, _, owner = installed
    rt, _, calls, _ = await lamp(installed)
    work = asyncio.create_task(rt.handle(message(owner, "Schalte das Fensterlicht ein"), "same"))
    await asyncio.sleep(0)
    assert rt.identifying and not rt.dialogs.seen
    assert (await rt.handle(message(owner, "Stopp"), "same"))[0]
    assert await work == ("", False)
    assert not calls and not rt.requests and not rt.identifying and not rt.dialogs.seen
    await rt.handle(message(owner, "Schalte das Fensterlicht ein"), "same")
    assert len(calls) == 1


async def test_owner_revoked_after_identification(installed, monkeypatch):
    hass, _, owner = installed
    rt, _, calls, _ = await lamp(installed)
    identify = runtime.identify

    async def identify_once(*args):
        actor = await identify(*args)
        hass.loop.call_soon(monkeypatch.setattr, owner, "is_active", False)
        return actor

    monkeypatch.setattr(runtime, "identify", identify_once)
    await rt.handle(message(owner, "Schalte das Fensterlicht ein"), "revoked")
    assert not owner.is_active
    assert not calls and not rt.requests and not rt.identifying
    assert not rt.dialogs.sessions and not rt.dialogs.seen
    assert rt.last_error == "denied"


async def test_cancel_before_first_identification(installed):
    _, _, owner = installed
    rt, _, calls, _ = await lamp(installed)
    first = asyncio.create_task(rt.handle(message(owner, "Schalte das Fensterlicht ein"), "before"))
    await asyncio.sleep(0)
    assert rt.identifying
    first.cancel()
    with pytest.raises(asyncio.CancelledError):
        await first
    await asyncio.sleep(0)
    assert not calls and not rt.identifying and not rt.requests and not rt.tasks and not rt.dialogs.seen
