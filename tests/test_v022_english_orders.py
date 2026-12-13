"""Direct English light requests still go through the ordinary HA action path."""

import asyncio

import pytest
from test_household import create, grant
from test_runtime import message
from test_v014 import lamp


def request(owner, line):
    turn = message(owner, line)
    turn.language = "en"
    return turn


@pytest.mark.parametrize(
    "start,end",
    [
        ("I need you to turn on Fensterlicht now.", "I'd like you to switch Fensterlicht off now."),
        ("I'd like you to switch the Fensterlicht on!", "Now I'd like you to turn it off."),
        ("I would like you to turn Fensterlicht on", "I need you to switch off the Fensterlicht"),
        ("I’d like you to switch on Fensterlicht", "I’d like you to switch it off"),
    ],
)
async def test_exact_power_and_context(installed, start, end):
    _, _, owner = installed
    rt, eid, calls, _ = await lamp(installed)
    rt.settings.update(language="auto")
    for line, verb in ((start, "on"), (end, "off")):
        text, _ = await rt.handle(request(owner, line), "english")
        assert "Fensterlicht" in text and verb in text, text
        assert rt.hass.states.get(eid).state == verb
    assert [row[:2] for row in calls] == [("turn_on", eid), ("turn_off", eid)]
    assert not rt.provider.calls and not rt.planner.tasks and not rt.db.jobs


@pytest.mark.parametrize(
    "line",
    [
        "If I need you to turn on Fensterlicht now.",
        "I don't need you to turn on Fensterlicht now.",
        "I'd like you to not switch Fensterlicht on now.",
        "I need you to switch Fensterlicht on if I come back.",
        "I need you to switch Fensterlicht on in ten minutes.",
        "I need you to turn on Fensterlicht now?",
        "I need you to switch Fensterlicht on？",
        "They said I'd like you to switch Fensterlicht on.",
        "“I'd like you to switch Fensterlicht on.”",
        "I need you to turn on 'Fensterlicht'.",
        "I need you to turn on Fensterliicht now.",
        "I need you to turn on all lights now.",
        "I need you to switch Fensterlicht on and off.",
        "I need you to turn on Fensterlicht or the kitchen light.",
        "I need you to turn on light.demo_west now.",
        "I’d like you to turn it on.",
        "I need you to turn on the light.",
    ],
)
async def test_no_inferred_target_or_multiple_actions(installed, line):
    _, _, owner = installed
    rt, _, calls, _ = await lamp(installed)
    for turn in (line, "Yes"):
        await rt.handle(request(owner, turn), "english")
    assert not calls and not rt.planner.tasks and not rt.db.jobs, line


@pytest.mark.parametrize("change", ["collision", "another_chat", "revoked", "topic", "ambiguous"])
async def test_require_current_unique_permission(installed, change):
    hass, _, owner = installed
    rt, eid, calls, ask = await lamp(installed)
    if change in {"collision", "ambiguous"}:
        other = create(hass, "light", "other", "It" if change == "collision" else "Fensterlicht", "Cellar")
        await rt.catalog.rebuild()
        await grant(rt, owner.id, [other], "control")
    if change == "ambiguous":
        await rt.handle(request(owner, "I need you to turn on Fensterlicht."), "chat14")
        assert not calls
        return
    await ask("Schalte das Fensterlicht ein")
    if change == "topic":
        await ask("Was ist 8 plus 9?")
    if change == "revoked":
        await grant(rt, owner.id, [eid], "block")
        await rt.handle(request(owner, "I'd like you to switch Fensterlicht off."), "direct")
    await rt.handle(
        request(owner, "Now I'd like you to turn it off."), "new" if change == "another_chat" else "chat14"
    )
    assert [row[:2] for row in calls] == [("turn_on", eid)]
    assert not rt.planner.tasks and not rt.db.jobs


async def test_one_delivery_and_recheck_after_queue(installed):
    _, _, owner = installed
    rt, eid, calls, _ = await lamp(installed)
    rt.settings.update(language="auto")
    req = request(owner, "I need you to switch on Fensterlicht.")
    replies = await asyncio.gather(*(rt.handle(req, str(n)) for n in range(10)))
    assert sum(text == rt.messages("en").say("duplicate") for text, _ in replies) == 9
    assert [row[:2] for row in calls] == [("turn_on", eid)]
    rt.hardware_slots = asyncio.Semaphore(1)
    async with rt.hardware_slots:
        pending = asyncio.create_task(
            rt.handle(request(owner, "I’d like you to turn Fensterlicht off."), "new")
        )
        async with asyncio.timeout(2):
            while not rt.hardware_slots._waiters and not pending.done():
                await asyncio.sleep(0.005)
        assert not pending.done()
        await grant(rt, owner.id, [eid], "block")
    await pending
    assert [row[:2] for row in calls] == [("turn_on", eid)]
    assert not rt.provider.calls and not rt.planner.tasks


@pytest.mark.parametrize(
    "line",
    [
        "I need you to turn on Fensterlicht now.",
        "I'd like you to switch Fensterlicht on.",
        "Ich möchte, dass du das Fensterlicht einschaltest.",
    ],
)
async def test_addressed_order_uses_only_completed_read_slot(installed, line):
    _, _, owner = installed
    rt, eid, calls, _ = await lamp(installed)
    d = rt.dialogs
    prior = request(owner, "Ist das Fensterlicht an?")
    await rt.handle(prior, "read")
    assert len(d.recent["read"]) == 1
    for i in range(511):
        d.admit(("protected", i))
    cmd = request(owner, line)
    reply, _ = await rt.handle(cmd, "new")
    assert [row[:2] for row in calls] == [("turn_on", eid)], reply
    assert len(d.seen) == 512 and all(("protected", i) in d.seen for i in range(511))
    assert not d.recent["read"]
    for duplicate in (prior, cmd):
        assert (await rt.handle(duplicate, "another"))[0] == rt.messages("en").say("duplicate")
    assert (await rt.handle(request(owner, "I'd like you to turn it off."), "new"))[0] == rt.messages(
        "en"
    ).say("busy")
    assert len(calls) == 1
