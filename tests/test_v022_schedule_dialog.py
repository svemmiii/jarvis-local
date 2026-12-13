"""X02/X05/X11. Fill missing time or target without ever replaying a command."""

import asyncio
from datetime import datetime, timedelta
from time import monotonic, time

import pytest
from homeassistant.helpers import entity_registry as er
from homeassistant.util.dt import get_default_time_zone
from test_household import create, grant
from test_v014 import lamp
from test_v022_unit_dialog import session


async def pair(installed, name="Fensterlicht"):
    h, entry, user = installed
    rt, eid, calls, ask = await lamp(installed)
    other = create(h, "light", "other_north", name, "Garten")
    await rt.catalog.rebuild()
    await grant(rt, user.id, [eid, other], "control")
    return rt, eid, other, calls, ask


async def test_named_target_cannot_move(installed):
    h, entry, user = installed
    rt, eid, other, calls, ask = await pair(installed, "Seitenlicht")
    prompt = await ask("Schalte das Fensterlicht heute Abend ein")
    assert "Wann" in prompt, prompt
    reg = er.async_get(h)
    reg.async_update_entity(eid, name="Kronleuchter")
    reg.async_update_entity(other, name="Fensterlicht")
    await rt.catalog.rebuild()
    await ask("In acht Minuten")
    assert not calls and not rt.planner.tasks


@pytest.mark.parametrize("reply", ["Nr 2", "Garten", "light.other_north"])
async def test_numeric_choice_retains_original_delay(installed, reply):
    rt, eid, other, calls, ask = await pair(installed)
    prompt = await ask("Schalte das Fensterlicht in acht Minuten ein")
    slot = session(installed).pending
    assert "Garten" in prompt and "Salon" in prompt and "1." in prompt and "2." in prompt, prompt
    selected = slot["options"][1].entity_id if reply == "Nr 2" else other
    for invalid in ("Nr 8", "Ja", "Fensterlicht", "-1"):
        await ask(invalid)
        assert not calls and not rt.planner.tasks and session(installed).pending is slot, invalid
    start = time()
    out = await ask(reply)
    assert len(rt.planner.tasks) == 1 and not calls, out
    job = next(iter(rt.planner.tasks.values()))
    assert job["entity"] == selected and start + 480 <= job["due"] <= time() + 480
    assert not session(installed).pending


async def test_two_missing_fields_share_deadline(installed):
    rt, eid, other, calls, ask = await pair(installed)
    answer = await ask("Schalte das Fensterlicht heute Abend an")
    slot = session(installed).pending
    assert "Garten" in answer and "Salon" in answer, answer
    assert "Wann" in await ask("Salon")
    follow = session(installed).pending
    assert follow["expires"] == slot["expires"] and "command" not in follow
    assert "Wann" in await ask("Ja")
    assert not calls and not rt.planner.tasks
    answer = await ask("In zwei Stunden")
    assert len(rt.planner.tasks) == 1 and not calls, answer
    job = next(iter(rt.planner.tasks.values()))
    assert job["entity"] == eid and job["mode"] == "delay"


async def test_day_is_retained_and_cannot_turn_into_duration(installed):
    rt, eid, calls, ask = await lamp(installed)
    for reply in ("für drei Minuten", "in einer Minute", "heute um 23:59"):
        await ask("Schalte das Fensterlicht morgen ein")
        await ask(reply)
        assert not calls and not rt.planner.tasks, reply
    assert "Wann" in await ask("Schalte das Fensterlicht morgen ein")
    zone = get_default_time_zone()
    tomorrow = datetime.now(zone).date() + timedelta(days=1)
    out = await ask("um 10:37")
    assert not calls and len(rt.planner.tasks) == 1, out
    job = next(iter(rt.planner.tasks.values()))
    date = datetime.fromtimestamp(job["due"], zone)
    assert date.date() == tomorrow and date.hour == 10 and date.minute == 37


async def test_independent_intents_close_old_plan(installed):
    rt, eid, other, calls, ask = await pair(installed, "Seitenlicht")
    await ask("Schalte das Fensterlicht heute Abend ein")
    out = await ask("Was ist 13 plus 4?")
    assert "17" in out, out
    await ask("in 7 Minuten")
    assert not calls and not rt.planner.tasks
    await ask("Schalte das Fensterlicht heute Abend ein")
    out = await ask("Schalte das Seitenlicht ein")
    assert len(calls) == 1 and calls[0][:2] == ("turn_on", other), out
    await ask("in 9 Minuten")
    assert len(calls) == 1 and not rt.planner.tasks


async def test_interruption_after_selecting_target(installed):
    rt, eid, other, calls, ask = await pair(installed)
    for cancel in ("Nein", "Abbrechen", "Mach das doch nicht", "Stopp", "Vergiss es", "nicht das"):
        await ask("Schalte das Fensterlicht in fünf Minuten ein")
        await ask(cancel)
        await ask("Garten")
        assert not calls and not rt.planner.tasks, cancel


@pytest.mark.parametrize(
    "start,reply,lock",
    [
        ("Schalt das Fensterlicht heute Abend ein", "in 12 Minuten", "journal"),
        ("Schalt das Fensterlicht in 19 Minutten ein", "Minuten", "journal"),
        ("Stell das Fensterlicht auf 91 Proznt", "Prozent", "hardware"),
        ("Timer für zehn Minutten", "Minuten", "db"),
    ],
)
async def test_expiry_while_waiting_for_dispatch(installed, start, reply, lock):
    rt, eid, calls, ask = await lamp(installed)
    rt.settings.update(everyday=True, jobs=True)
    await ask(start)
    slot = session(installed).pending
    assert slot.get("type") in {"unit", "timed"}, (start, slot)
    queue = rt.hardware_slots if lock == "hardware" else getattr(rt, lock).lock
    n = 0
    while not queue.locked():
        await queue.acquire()
        n += 1
    try:
        job = asyncio.create_task(ask(reply))
        async with asyncio.timeout(2):
            while not queue._waiters and not job.done():
                await asyncio.sleep(0.005)
        assert not job.done(), job.result()
        slot["expires"] = monotonic() - 1
    finally:
        for _ in range(n):
            queue.release()
        await job
    assert not calls and not rt.planner.tasks and not rt.db.jobs


async def test_morning_clock_after_english_pronoun(installed):
    from test_v021_homes import converse

    h, entry, user = installed
    rt, eid, calls, _ = await lamp(installed)
    rt.settings.update(language="en")

    async def speak(text):
        return await converse(h, entry, user, "en", text, "plan-en")

    await speak("Turn the Fensterlicht on")
    assert len(calls) == 1
    question = await speak("Turn it off tomorrow")
    assert "tomorrow" in question and "Fensterlicht" in question, question
    answer = await speak("09:55")
    assert len(calls) == 1 and len(rt.planner.tasks) == 1, answer
    row = next(iter(rt.planner.tasks.values()))
    assert row["action"] == "off" and row["entity"] == eid
    zone = get_default_time_zone()
    when = datetime.fromtimestamp(row["due"], zone)
    assert (
        when.date() == datetime.now(zone).date() + timedelta(days=1)
        and when.hour == 9
        and when.minute == 55
    )


@pytest.mark.parametrize("change", ["manual", "block", "revoke", "read_only"])
async def test_pending_delay_validated_before_commit(installed, change):
    h, entry, owner = installed
    rt, eid, calls, ask = await lamp(installed)
    await ask("Schalte das Fensterlicht heute Abend ein")
    assert session(installed).pending["type"] == "timed"
    if change == "manual":
        h.states.async_set(eid, "on", h.states.get(eid).attributes)
    elif change == "block":
        rt.settings["disabled_actions"] = {eid: ["on"]}
    else:
        await grant(rt, owner.id, [eid], change)
    await ask("in 10 Minuten")
    assert not calls and not rt.planner.tasks and not session(installed).pending


async def test_block_applies_also_at_due_time(installed):
    from unittest.mock import patch

    from custom_components.friday_local import plans

    rt, eid, calls, ask = await lamp(installed)
    await ask("Schalte das Fensterlicht in drei Minuten an")
    ((key, row),) = rt.planner.tasks.items()
    rt.settings["disabled_actions"] = {eid: ["on"]}
    with patch.object(plans, "time", return_value=row["due"] + 0.01):
        await rt.planner.execute(key)
    assert not calls and not rt.planner.tasks
    await ask("Schalte das Fensterlicht an")
    assert not calls
