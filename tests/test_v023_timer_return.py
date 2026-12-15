"""German timer lookups through HA. The scope, current job and operation must survive a detour."""

import asyncio
from copy import deepcopy
from time import monotonic

import pytest
from test_household import say
from test_v022_job_dialog import pair
from test_v022_unit_dialog import session

RESUME = "Noch mal zurück zum Timer, wie lange läuft der noch?"
LAST = "Wie sieht es mit der Restzeit meines letzten Timers aus?"
NAMED = "Wie viel Restzeit hat der Reis Timer?"


async def detour(ask):
    assert "29" in await ask("Was ist 17 plus 12?")


@pytest.mark.parametrize(
    "line",
    [
        RESUME,
        LAST,
        NAMED,
        "Und wie viel Zeit hab ich bei dem Timer von eben noch?",
        "Sag mal wie viel Zeit ich beim Reistimer noch habe",
        "Zurück zum Timer. Wie lange läuft er noch?",
        "Wieviel Restzeit hat mein Reis-Timer?",
        "Und wie lange läuft mein Reistimer noch?",
        "Wie lange dauert der Reistimer noch?",
        "Wie lange läuft mein Timer von vorhin noch?",
        "Wie viel Zeit habe ich beim Reis Timer noch übrig?",
        "Sag mir bitte die Restzeit vom Reistimer.",
        "Wie viel Zeit bleibt mir beim Reis-Timer noch?",
        "Wie sieht's mit der Restzeit vom Reistimer aus?",
        "Wie sieht es mit der Restzeit des zuletzt genannten Timers aus?",
        "Wie viel Restzeit hat der zuletzt besprochene Timer?",
        "Wie viel Zeit ist beim Reistimer noch übrig?",
        "Noch mal zurück zum Reistimer, wie lange läuft er noch?",
        "Wie viel Restzeit hat mein letzter Timer?",
        "Wieviel Zeit habe ich bei dem Timer von vorhin noch?",
    ],
)
async def test_return(installed, line):
    rt, calls, ask = await pair(installed)
    jobs = deepcopy(rt.db.jobs)
    await detour(ask)
    out = await ask(line)
    assert "Reis" in out and "Brot" not in out and "7 Minuten" in out, out
    assert session(installed).ids == (list(jobs)[1],)
    assert jobs == rt.db.jobs and not rt.journal.data["receipts"]
    assert not calls and not rt.provider.calls and not rt.paid.calls and not rt.planner.tasks


@pytest.mark.parametrize(
    "change",
    [
        "expired",
        "missing",
        "new_chat",
        "lost",
        "alarm",
        "rights",
        "closed",
        "profile",
        "revoked_wait",
        "ttl_wait",
    ],
)
async def test_no_fallback_to_survivor(installed, change):
    rt, calls, ask = await pair(installed)
    await detour(ask)
    key = list(rt.db.jobs)[1]
    ctx = session(installed)
    if change == "expired":
        rt.scheduler.clocks[key] = (rt.db.jobs[key]["due"], monotonic() - 1)
    if change == "missing":
        await ask("Beende den Reis Timer", "other")
        assert key not in rt.db.jobs
    if change == "lost":
        ctx.refs["job"] = (monotonic() - 1000, ctx.refs["job"][1])
    if change == "alarm":
        from test_v020 import fixture_device

        hass, _, user = installed
        rt.settings.update(adopt_existing=True, private_notify="mobile_app_topa")
        await fixture_device(hass, user.id, "Topa", "Phone", "63")
        await rt.catalog.rebuild()
        hass.services.async_register("notify", "mobile_app_topa", lambda call: calls.append(call))
        out = await ask("Erinnere mich in 10 Minuten an Brot")
        assert "gespeichert" in out, out
        assert any(j["kind"] == "reminder" for j in rt.db.jobs.values())
        await detour(ask)
    if change == "closed":
        rt.db.jobs[key]["status"] = "done"
    if change == "profile":
        rt.db.jobs[key]["scope"] = "personal"
    if change == "rights":
        rt.settings.update(everyday=False, jobs=False)
    before = deepcopy(rt.db.jobs)
    receipts = deepcopy(rt.journal.data["receipts"])
    if change.endswith("_wait"):
        async with rt.db.lock:
            task = asyncio.create_task(ask(RESUME))
            async with asyncio.timeout(3):
                while not rt.db.lock._waiters and not task.done():
                    await asyncio.sleep(0.005)
                assert not task.done()
            if change == "revoked_wait":
                rt.settings.update(everyday=False, jobs=False)
            else:
                ctx.refs["job"] = (monotonic() - 1000, ctx.refs["job"][1])
        out = await task
    else:
        out = await ask(RESUME, "new" if change == "new_chat" else "chat14")
    assert not any(word in out for word in ("Reis", "Brot", "Minuten", "Sekunden")), out
    assert before == rt.db.jobs and receipts == rt.journal.data["receipts"]
    assert not calls and not rt.provider.calls and not rt.paid.calls


@pytest.mark.parametrize("line", [NAMED, RESUME, LAST, "Wie viel Zeit habe ich beim Reistimer noch?"])
async def test_other_user(installed, line):
    hass, entry, _ = installed
    rt, calls, ask = await pair(installed)
    await detour(ask)
    user = await hass.auth.async_create_user("Another")
    jobs = deepcopy(rt.db.jobs)
    out, _ = await say(hass, entry, user.id, line, "chat14")
    assert not any(t in out for t in ("Reis", "Brot", "Minuten", "Sekunden")), out
    assert jobs == rt.db.jobs and not calls and not rt.provider.calls


@pytest.mark.parametrize(
    "line",
    [
        RESUME,
        "Wie lange läuft der zuletzt genannte Timer noch?",
        "Wie viel Restzeit hat der Timer von vorhin?",
    ],
)
async def test_older_timer_was_in_focus(installed, line):
    rt, calls, ask = await pair(installed)
    assert "Brot" in await ask("Wie lange läuft der Brot Timer noch?")
    await detour(ask)
    before = deepcopy(rt.db.jobs)
    out = await ask(line)
    assert "Brot" in out and "Reis" not in out and "6 Minuten" in out, out
    assert before == rt.db.jobs and not calls


@pytest.mark.parametrize(
    "kind", ["conflict", "same", "paused", "tied", "newer_elsewhere", "changed", "cancel", "all"]
)
async def test_choice_is_read_only(installed, kind):
    rt, calls, ask = await pair(installed, ("Reis" if kind == "same" else "Brot", "Reis"))
    a, b = rt.db.jobs
    if kind == "paused":
        out = await ask("Pausiere den Reis Timer")
        assert rt.db.jobs[b]["status"] == "paused", out
    elif kind == "newer_elsewhere":
        await ask("Stelle einen Timer namens Suppe für 8 Minuten", "other")
        assert len(rt.db.jobs) == 3
    elif kind == "tied":
        rt.db.jobs[a]["created"] = rt.db.jobs[b]["created"]
    elif kind != "same":
        await ask("Wie lange läuft der Brot Timer noch?")
    await detour(ask)
    before = deepcopy(rt.db.jobs)
    out = await ask(NAMED if kind == "same" else LAST)
    if kind == "paused":
        assert "pausiert" in out and "7 Minuten" in out, out
    else:
        slot = session(installed).pending
        assert slot.get("op") == "status" and slot.get("type") == "job_choice", out
        assert "1." in out and "2." in out
        if kind == "changed":
            await ask("Pausiere den Reis Timer", "other")
            before = deepcopy(rt.db.jobs)
            assert "Minuten" not in await ask("Timer 2")
        elif kind in {"cancel", "all"}:
            await ask("Abbrechen" if kind == "cancel" else "beide")
            await ask("Ja")
        else:
            reply = await ask("Timer 2")
            assert "Reis" in reply and "7 Minuten" in reply, reply
    assert before == rt.db.jobs and not calls and not rt.journal.data["receipts"]


@pytest.mark.parametrize(
    "question",
    [
        "Wie viel Restzeit hat der Reis Timer und beende ihn",
        "Wie viel Restzeit hat der Reis Timer oder der Brot Timer?",
        "Wie viel Restzeit hat nicht der Brot Timer?",
        "Beende den Timer von eben nicht",
        "Wie viel Restzeit hat der Reistimer in 30 Minuten?",
        "Sag mal wie viel Zeit ich beim Reistimer noch habe und schalte das Fensterlicht aus",
        "Wie sieht es mit der Restzeit meines letzten Timers aus und pausiere ihn?",
        "Erkläre mir wie ich den Reistimer löschen kann",
        "Zurück zum Timer, beende ihn nicht",
        "Brich bitte nicht den Timer von vorhin ab",
    ],
)
async def test_competing_or_negated(installed, question):
    rt, calls, ask = await pair(installed)
    before = deepcopy(rt.db.jobs)
    await detour(ask)
    out = await ask(question)
    await ask("Ja")
    assert not calls and before == rt.db.jobs and not rt.journal.data["receipts"], out
    assert not rt.paid.calls and not rt.planner.tasks
