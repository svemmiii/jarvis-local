"""X01/X05/X10/X22. Countdown precision and pressure at the exact replay limit."""

import asyncio
from copy import deepcopy
from time import monotonic, time

import pytest
from test_runtime import message
from test_v014 import lamp
from test_v022_job_dialog import pair
from test_v022_knowledge import model

from custom_components.friday_local import console, context, schedule
from custom_components.friday_local.model import Rejected


async def test_elapsed_during_light_read_pause_and_resume(installed, monkeypatch):
    """Advance the scheduler only. The HA loop and all timeouts run normally."""
    _, _, user = installed
    rt, _, calls, ask = await lamp(installed)
    rt.settings.update(everyday=True, jobs=True)
    wall, elapsed, origin = time(), 0.0, monotonic()
    monkeypatch.setattr(schedule, "monotonic", lambda: origin + elapsed)
    monkeypatch.setattr(schedule, "time", lambda: wall + elapsed)
    await ask("Stelle einen Timer für 19 Minuten", "clock")
    key, job = next(iter(rt.db.jobs.items()))
    deadline = job["due"]
    await ask("Ist das Fensterlicht an?", "lamp")
    elapsed = 0.625
    active = await ask("Wieviel Zeit bleibt uns noch?", "clock")
    assert rt.db.jobs[key]["due"] == deadline
    await ask("Pausiere den Timer", "clock")
    frozen = rt.db.jobs[key]["left"]
    assert frozen == pytest.approx(1139.375, abs=1e-5)
    elapsed += 20
    paused = await ask("Wie lange habe ich noch?", "clock")
    assert rt.scheduler.remaining(key, rt.db.jobs[key]) == frozen
    print("COUNTDOWN24", active, paused, frozen)
    assert "19 Minuten und 0 Sekunden" in active
    assert "19 Minuten und 0 Sekunden" in paused and "pausiert" in paused
    await ask("Setze den Timer fort", "clock")
    assert abs(rt.db.jobs[key]["due"] - (wall + 1160)) < 1e-5
    elapsed += 0.5
    assert "18 Minuten und 59 Sekunden" in await ask("Wie lange habe ich noch?", "clock")
    assert not calls and not rt.provider.calls and rt.db.jobs[key]["owner"] == user.id


@pytest.mark.parametrize(
    ("remaining", "seconds", "phrase"),
    [
        (0, 0, "0 Sekunden"),
        (0.01, 1, "1 Sekunde"),
        (1, 1, "1 Sekunde"),
        (59.01, 60, "1 Minute und 0 Sekunden"),
        (60, 60, "1 Minute und 0 Sekunden"),
        (60.01, 61, "1 Minute und 1 Sekunde"),
        (61, 61, "1 Minute und 1 Sekunde"),
    ],
)
async def test_same_countdown_in_speech_and_console(installed, remaining, seconds, phrase):
    _, _, owner = installed
    rt, calls, _ = await pair(installed, ("Brot",))
    job = next(iter(rt.db.jobs.values()))
    job.update(status="paused", due=None, left=remaining)
    actor = await console.identify(rt, message(owner, "Timer").context, None, None)
    screen = console.reminder_rows(rt, actor)
    line = schedule.timer_summary(rt.messages("de"), job, remaining, False)
    assert screen[0]["remaining"] == seconds, (screen, line.text)
    assert phrase in line.text, line.text
    assert job["left"] == remaining and not calls


async def test_timer_reads_do_not_block_cancellation(installed):
    _, _, owner = installed
    rt, calls, ask = await pair(installed, ("Brot",))
    jobs = deepcopy(rt.db.jobs)
    original = message(owner, "Wie lang ist der Timer noch?")
    for n in range(540):
        q = original if n == 0 else message(owner, original.text)
        text, _ = await rt.handle(q, "clock")
        assert "Minut" in text, (n, text)
    assert rt.db.jobs == jobs
    await rt.handle(original, "clock")
    assert rt.last_error == "duplicate"
    await ask("Brich den Timer ab", "clock")
    assert not rt.db.jobs and len(rt.journal.data["receipts"]) == 1 and not calls
    assert len(rt.dialogs.seen) == 98


def fill_strict(dialogs):
    for i in range(512 - len(dialogs.seen)):
        dialogs.admit(("protected", i))
    assert len(dialogs.seen) == 512


async def test_last_read_slot_goes_to_one_authenticated_action(installed):
    _, _, user = installed
    rt, eid, calls, ask = await lamp(installed)
    first = message(user, "Ist das Fensterlicht an?")
    await rt.handle(first, "one")
    d = rt.dialogs
    fill_strict(d)
    old = set(d.seen)
    assert await ask("Hallo") == rt.messages("de").say("busy")
    cmd = message(user, "Schalte das Fensterlicht ein")
    replies = await asyncio.gather(*(rt.handle(cmd, f"dup-{n}") for n in range(12)))
    assert [r[:2] for r in calls] == [("turn_on", eid)]
    assert sum(r[0] == rt.messages("de").say("duplicate") for r in replies) == 11
    assert len(d.seen) == 512 and len(old - set(d.seen)) == 1
    assert all(("protected", i) in d.seen for i in range(511))
    assert (await rt.handle(first, "retry"))[0] == rt.messages("de").say("duplicate")
    assert await ask("Schalte das Fensterlicht aus") == rt.messages("de").say("busy")
    assert len(calls) == 1 and not rt.requests


async def test_native_confirmation_can_use_completed_read_slot(installed):
    rt, _, calls, ask = await lamp(installed)
    await ask("Merke dir die Notiz Morgenwind", "approval")
    await ask("Ist das Fensterlicht an?", "reading")
    fill_strict(rt.dialogs)
    await ask("Ja", "approval")
    assert len(rt.journal.data["facts"]) == 1 and not calls
    assert len(rt.dialogs.seen) == 512 and not any(rt.dialogs.recent.values())


async def test_refused_session_never_takes_last_read_slot(installed):
    _, _, user = installed
    rt, _, calls, ask = await lamp(installed)
    await ask("Ist das Fensterlicht an?", "used")
    for n in range(32):
        await ask("Merke dir die Notiz Morgenwind", str(n))
    d = rt.dialogs
    fill_strict(d)
    before = d.seen.copy()
    cmd = message(user, "Schalte das Fensterlicht ein")
    await rt.handle(cmd, "new")
    assert rt.report()["capacity_rejections"] == {"sessions": 1}
    assert d.seen == before and not d.filters and not calls
    await ask("Stopp", "0")
    await rt.handle(cmd, "new")
    assert len(calls) == 1 and len(d.seen) == 512


async def test_never_compact_a_timer_edit(installed):
    _, _, owner = installed
    rt, _, ask = await pair(installed, ("Brot",))
    pause = message(owner, "Pausiere den Timer")
    await rt.handle(pause, "timer")
    await ask("Setze den Timer fort", "timer")
    for _ in range(105):
        await rt.handle(message(owner, "Wie lang ist der Timer noch?"), "timer")
    d = rt.dialogs
    assert len(d.recent["read"]) == 96
    assert len(d.seen) == 99
    assert (await rt.handle(pause, "timer"))[0] == rt.messages("de").say("duplicate")
    assert next(iter(rt.db.jobs.values()))["status"] == "active"


async def test_strict_ids_expire_only_after_120s(monkeypatch):
    d = context.Dialogs()
    now = 1200
    monkeypatch.setattr(context, "monotonic", lambda: now)
    fill_strict(d)
    now += 120
    with pytest.raises(Rejected, match="duplicate"):
        d.check_replay(("protected", 0))
    with pytest.raises(Rejected, match="busy"):
        d.check_replay("next")
    now += 0.01
    d.admit("next")
    assert list(d.seen) == ["next"]


async def test_mixed_full_table_never_displaces_a_write(installed):
    _, _, user = installed
    rt, eid, calls, ask = await lamp(installed)
    d = rt.dialogs
    knowledge = message(user, "Wie hoch ist der Mount Everest?")
    outbound = model(rt, ["Rund 8849 Meter."])
    assert "8849" in (await rt.handle(knowledge, "knowledge"))[0]
    await ask("Ist das Fensterlicht an?", "reading")
    fill_strict(d)
    assert len(d.recent["read"]) == len(d.recent["local_model"]) == 1
    await ask("Kannst du bitte das Fensterlicht einschalten?", "a")
    assert [row[:2] for row in calls] == [("turn_on", eid)]
    assert not d.recent["local_model"] and d.recent["read"]
    assert (await rt.handle(knowledge, "repeat"))[0] == rt.messages("de").say("duplicate")
    assert len(outbound) == 1
    await ask("Schalte das Fensterlicht aus", "b")
    assert [row[:2] for row in calls] == [("turn_on", eid), ("turn_off", eid)]
    assert len(d.seen) == 512 and all(("protected", i) in d.seen for i in range(510))
    assert not any(d.recent.values()) and not rt.requests


async def test_parallel_competition_for_one_reclaimable_slot(installed):
    _, _, owner = installed
    rt, _, calls, ask = await lamp(installed)
    await ask("Hallo")
    fill_strict(rt.dialogs)
    requests = [message(owner, "Schalte das Fensterlicht ein") for _ in range(8)]
    replies = await asyncio.gather(*(rt.handle(req, str(n)) for n, req in enumerate(requests)))
    assert sum(r[0] == rt.messages("de").say("busy") for r in replies) == 7
    assert len(calls) == 1 and not rt.requests
    assert rt.report()["capacity_rejections"] == {"replay": 7}
    await asyncio.sleep(0)
    assert len(calls) == 1


async def test_cancel_during_full_replay_and_full_optional_tasks(installed):
    rt, calls, ask = await pair(installed, ("Brot",))
    await ask("Ist das Fensterlicht an?", "reading")
    fill_strict(rt.dialogs)
    tasks = [asyncio.create_task(asyncio.sleep(60)) for _ in range(40)]
    rt.tasks.update(tasks)
    try:
        assert await ask("Schalte das Fensterlicht ein", "lamp") == rt.messages("de").say("busy")
        await ask("Brich den Timer ab", "cancel")
        assert not rt.db.jobs and len(rt.journal.data["receipts"]) == 1
        assert len(rt.dialogs.seen) == 512 and not calls
        await ask("Stopp", "cancel")
        assert rt.counts["stop"] == 1
    finally:
        for t in tasks:
            t.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        rt.tasks.difference_update(tasks)
    assert not calls and not rt.requests


async def test_status_uses_local_read_capacity(installed):
    rt, calls, ask = await pair(installed, ("Brot",))
    tasks = [asyncio.create_task(asyncio.sleep(60)) for _ in range(32)]
    rt.tasks.update(tasks)
    try:
        assert "Minut" in await ask("Wie lang ist der Timer noch?", "another")
        assert await ask("Wie hoch ist der Mount Everest?") == rt.messages("de").say("busy")
    finally:
        for t in tasks:
            t.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        rt.tasks.difference_update(tasks)
    assert not calls and not rt.requests
