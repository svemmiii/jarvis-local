"""X01, X10, X22, X23. Observe actual effects during bounded admission."""

import asyncio
from copy import deepcopy
from time import monotonic

import pytest
from test_history import payload
from test_household import create, grant
from test_runtime import message
from test_v014 import lamp
from test_v022_job_dialog import pair
from test_v022_knowledge import model

from custom_components.friday_local import context, runtime
from custom_components.friday_local.model import Rejected


async def test_many_reads_keep_action_and_consent(installed):
    h, entry, user = installed
    rt, eid, calls, ask = await lamp(installed)
    await ask("Merke dir die Notiz Morgenwind", "pending")
    first = message(user, "Schalte das Fensterlicht ein")
    await rt.handle(first, "action")
    assert len(calls) == 1
    old = message(user, "Ist das Fensterlicht an?")
    await rt.handle(old, "reads")
    for _ in range(620):
        reply, _ = await rt.handle(message(user, old.text), "reads")
        assert "eingeschaltet" in reply, reply
    assert len(rt.dialogs.seen) <= 512
    assert len(rt.dialogs.sessions[(user.id, "assist:text", "reads")].window) == 20
    assert (await rt.handle(first, "other"))[0] == rt.messages("de").say("duplicate")
    assert (await rt.handle(old, "reads"))[0] == rt.messages("de").say("duplicate")
    assert len(calls) == 1
    cmd = message(user, "Schalte das Fensterlicht aus")
    await asyncio.gather(*(rt.handle(cmd, str(n)) for n in range(16)))
    assert [r[:2] for r in calls] == [("turn_on", eid), ("turn_off", eid)]
    confirm = message(user, "Ja")
    await asyncio.gather(*(rt.handle(confirm, "pending") for _ in range(8)))
    assert len(rt.journal.data["facts"]) == 1
    assert len(rt.dialogs.recent["read"]) == 96 and len(rt.dialogs.seen) == 100
    assert sum(map(len, rt.dialogs.filters.values())) <= 3 * 32768
    assert not rt.requests


async def test_sensor_rollover_and_expiry(installed, monkeypatch):
    h, entry, user = installed
    rt = entry.runtime_data
    co2 = create(h, "sensor", "air", "Raumluft", "Flur", "carbon_dioxide", "ppm", "891")
    await rt.catalog.rebuild()
    await grant(rt, user.id, [co2])
    clock = 6059.99
    monkeypatch.setattr(context, "monotonic", lambda: clock)
    first = message(user, "Wie hoch ist CO₂?")
    await rt.handle(first, "air")
    for i in range(520):
        if i % 150 == 0:
            clock += 0.1
        reply, _ = await rt.handle(message(user, first.text), "air")
        assert "891 ppm" in reply, reply
    assert len(rt.dialogs.seen) == 96
    clock = 6179.99
    assert (await rt.handle(first, "air"))[0] == rt.messages("de").say("duplicate")
    clock = 6300
    assert "891 ppm" in (await rt.handle(first, "air"))[0]
    assert len(rt.dialogs.seen) == 1 and not rt.dialogs.filters


async def test_context_pressure_keeps_jobs_and_pending(installed):
    h, entry, user = installed
    rt, calls, ask = await pair(installed, ("Brot",))
    await ask("Schalte das Fensterlicht ein", "original")
    assert len(calls) == 1
    await h.async_block_till_done()
    await ask("Schalte das Fensterlicht in 7 Minuten aus", "planning")
    await ask("Merke dir die Notiz Morgenwind", "approval")
    assert rt.planner.tasks
    before = deepcopy((rt.db.jobs, rt.planner.tasks))
    for i in range(70):
        reply = await ask("Ist das Fensterlicht an?", f"read-{i}")
        assert "eingeschaltet" in reply, reply
    assert (rt.db.jobs, rt.planner.tasks) == before
    assert len(rt.dialogs.sessions) == 32
    assert (user.id, "assist:text", "original") not in rt.dialogs.sessions
    await ask("Mach es wieder aus", "original")
    assert len(calls) == 1
    await ask("Ja", "approval")
    assert len(rt.journal.data["facts"]) == 1
    await ask("Brich den Timer ab", "timer")
    assert not rt.db.jobs and rt.planner.tasks


async def test_lru_pins_waiters_and_questions():
    d = context.Dialogs()
    now = monotonic()
    for i in range(32):
        s = d.get(i, 120)
        s.kind = "read"
        s.remember("read", (i,))
        s.completed = True
        s.updated = now + i * 0.00001
    locked = d.sessions[0]
    await locked.lock.acquire()
    d.sessions[1].pending = {"type": "select", "expires": now + 30}
    d.sessions[2].participants = 1
    d.sessions[3].question_until = now + 30
    d.sessions[4].voice_until = now + 30
    d.sessions[5].updated = now + 1
    try:
        d.get(32, 120)
        assert set(d.sessions) == set(range(33)) - {6}
        assert d.evictions == 1
    finally:
        locked.lock.release()


async def test_protected_sessions_and_stop_without_new_slot(installed):
    h, entry, user = installed
    rt = entry.runtime_data
    for i in range(32):
        await rt.handle(message(user, "Merke dir die Notiz Morgenwind"), str(i))
    assert all(s.pending for s in rt.dialogs.sessions.values())
    await rt.handle(message(user, "Hallo"), "full")
    assert rt.last_error == "busy" and rt.report()["capacity_rejections"]["sessions"] == 1
    await rt.handle(message(user, "Stopp"), "absent")
    assert rt.counts["stop"] == 1 and all(s.pending for s in rt.dialogs.sessions.values())
    await rt.handle(message(user, "Stopp"), "0")
    await rt.handle(message(user, "Hallo"), "free")
    assert (user.id, "assist:text", "free") in rt.dialogs.sessions and len(rt.dialogs.sessions) == 32


async def test_local_answers_rotate_and_do_not_replay(installed):
    h, entry, user = installed
    rt = entry.runtime_data
    calls = model(rt, ["Rund 8849 Meter."] * 90)
    first = message(user, "Wie hoch ist der Mount Everest?")
    for i in range(80):
        q = message(user, first.text) if i else first
        reply, _ = await rt.handle(q, str(i))
        assert "8849" in reply, reply
    assert len(calls) == 80 and len(rt.dialogs.sessions) == 32
    assert len(rt.dialogs.seen) == 64 and len(rt.dialogs.recent["local_model"]) == 64
    await rt.handle(first, "new")
    assert rt.last_error == "duplicate" and len(calls) == 80


async def test_real_model_queue_with_parallel_local_tasks(installed):
    h, entry, user = installed
    rt, calls, ask = await pair(installed, ("Brot",))
    await ask("Merke dir die Notiz Morgenwind", "approval")
    model(rt, [])
    started, release = asyncio.Event(), asyncio.Event()
    entered = 0

    async def hold(*args, **kwargs):
        nonlocal entered
        entered += 1
        started.set()
        await release.wait()
        return payload("Rund 8849 Meter.")

    rt.provider.request = hold
    q = "Wie hoch ist der Mount Everest?"

    async def query(i):
        return await rt.handle(message(user, q), f"model-{i}")

    jobs = [asyncio.create_task(query(0))]
    try:
        async with asyncio.timeout(5):
            await started.wait()
            jobs.extend(asyncio.create_task(query(i)) for i in range(1, 5))
            while rt.provider.waiting < 4:
                await asyncio.sleep(0)
            assert rt.provider.running == 1
            reply, _ = await query(6)
            assert reply == rt.messages("de").say("busy")
            assert "ausgeschaltet" in await ask("Ist das Fensterlicht an?", "local")
            await ask("Schalte das Fensterlicht ein", "local")
            assert len(calls) == 1
            await ask("Ja", "approval")
            assert len(rt.journal.data["facts"]) == 1
            await ask("Brich den Timer ab", "timer")
            assert not rt.db.jobs
            assert rt.provider.waiting == 4
            await rt.handle(message(user, "Stopp"), "model-3")
            assert await jobs[3] == ("", False)
            assert rt.provider.waiting == 3 and rt.provider.running == 1
    finally:
        release.set()
        await asyncio.gather(*jobs)
    assert entered == 4 and not rt.provider.waiting and not rt.provider.running
    assert "8849" in (await query(7))[0] and entered == 5
    assert rt.report()["capacity_rejections"] == {"model_queue": 1}
    assert not rt.requests


async def test_no_late_dispatch_after_revoke(installed, monkeypatch):
    h, entry, user = installed
    rt, eid, calls, ask = await lamp(installed)
    original = runtime.route
    processing, release = asyncio.Event(), asyncio.Event()

    async def delayed(*args):
        processing.set()
        await release.wait()
        return await original(*args)

    monkeypatch.setattr(runtime, "route", delayed)
    cmd = message(user, "Schalte das Fensterlicht ein")
    job = asyncio.create_task(rt.handle(cmd, "control"))
    try:
        await asyncio.wait_for(processing.wait(), 3)
        duplicate = await rt.handle(cmd, "repeated")
        assert duplicate[0] == rt.messages("de").say("duplicate")
        await grant(rt, user.id, [eid], "block")
    finally:
        release.set()
        await job
    assert not calls and not rt.requests


async def test_replay_never_reclaims_uncertain_operations():
    d = context.Dialogs()
    for i in range(512):
        d.admit(i)
    for i, reason in ((12, "duplicate"), (520, "busy")):
        with pytest.raises(Rejected, match=reason) as err:
            d.reserve(i, "new", 120)
        if reason == "busy":
            assert err.value.capacity == "replay"
    assert not d.sessions and len(d.seen) == 512 and not d.filters


async def test_task_reservations_release_after_pressure(installed):
    h, entry, user = installed
    rt, eid, calls, ask = await lamp(installed)
    jobs = [asyncio.create_task(asyncio.sleep(60)) for _ in range(32)]
    rt.tasks.update(jobs)
    try:
        assert await ask("Wie hoch ist der Mount Everest?") == rt.messages("de").say("busy")
        assert rt.report()["capacity_rejections"] == {"tasks": 1}
        assert "ausgeschaltet" in await ask("Ist das Fensterlicht an?")
        await ask("Schalte das Fensterlicht ein")
        assert len(calls) == 1
        await ask("Stopp")
        assert rt.counts["stop"] == 1
    finally:
        for j in jobs:
            j.cancel()
        await asyncio.gather(*jobs, return_exceptions=True)
        rt.tasks.difference_update(jobs)
    assert await ask("Hallo") != rt.messages("de").say("busy")
    assert not rt.requests


async def test_action_survives_several_filter_generations(monkeypatch):
    d = context.Dialogs()
    clock = 5000.0
    monkeypatch.setattr(context, "monotonic", lambda: clock)
    d.admit("write")
    for step in range(4):
        clock = 5000.0 + step * 40
        for n in range(240):
            key = ("read", step, n)
            d.admit(key)
            d.completed_read(key, d.seen[key], "read")
        assert len(d.filters) <= 3 and "write" in d.seen
        with pytest.raises(Rejected, match="duplicate"):
            d.check_replay("write")
    clock += 0.1
    d.check_replay("write")
    d.clear()
    assert not d.seen and not d.filters and not any(d.recent.values())
