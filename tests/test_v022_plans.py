"""X11. Test job ownership, wall-clock progression and persistence independently of speech."""

import asyncio
from unittest.mock import patch

import pytest
from test_household import create, grant, say
from test_v014 import lamp

from custom_components.friday_local import plans
from custom_components.friday_local.journal import journal_store


@pytest.mark.parametrize(
    "line",
    [
        "Okay, mach das doch nicht",
        "Brich die geplante Schaltung ab",
        "Storniere den Zeitauftrag",
        "Lass das",
        "Schalte es wieder aus",
        "Cancel the scheduled action",
        "Turn it back off",
    ],
)
async def test_cancel_never_dispatches_after_due(installed, line):
    h, entry, user = installed
    rt, eid, log, ask = await lamp(installed)
    await ask("Schalte das Fensterlicht in einer Minute ein")
    ((key, row),) = rt.planner.tasks.items()
    assert row["action"] == "on" and not log
    assert "storniert" in await ask(line)
    assert not rt.planner.tasks and not rt.planner.listeners
    saved = await journal_store(h, entry.entry_id).async_load()
    assert saved["receipts"][key]["status"] == "cancelled" and saved["tasks"] == {}
    assert "keine Aktionen" in await ask("Ist noch etwas geplant?")
    with patch.object(plans, "time", return_value=row["due"] + 0.1):
        rt.planner.fire()
        await rt.planner.execute(key)
        await rt.planner.restore()
        await h.async_block_till_done()
    assert not log and not rt.provider.calls and not rt.db.jobs


async def test_choice_preserves_ids_and_ownership(installed):
    h, entry, user = installed
    rt, eid, log, ask = await lamp(installed)
    other = create(h, "light", "river", "Uferlicht", "Depot")
    await rt.catalog.rebuild()
    await grant(rt, user.id, [other], "control")
    await ask("Schalte Fensterlicht in zwei Minuten ein")
    await ask("Schalte Uferlicht in drei Minuten ein")
    assert len(rt.planner.tasks) == 2
    foreign = await h.auth.async_create_user("visitor")
    line, _ = await say(h, entry, foreign.id, "Brich die geplante Schaltung ab", "guest")
    assert "Uferlicht" not in line and len(rt.planner.tasks) == 2
    line = await ask("Schalte es wieder aus")
    assert "Uferlicht" in line and "Fensterlicht" in line and not log
    await ask("Nr 9")
    assert len(rt.planner.tasks) == 2
    await ask("Depot")
    assert [r["entity"] for r in rt.planner.tasks.values()] == [eid]
    await ask("2")
    await ask("Brich die geplante Schaltung nicht ab")
    await ask("Brich die geplante Schaltung ab?")
    assert len(rt.planner.tasks) == 1 and not log
    await ask("Brich die geplante Schaltung ab")
    assert not rt.planner.tasks and not log


async def test_elapsed_claim_is_not_reported_cancelled(installed):
    rt, eid, log, ask = await lamp(installed)
    await ask("Schalte Fensterlicht in einer Minute ein")
    ((key, row),) = rt.planner.tasks.items()
    entered = asyncio.Event()
    release = asyncio.Event()

    async def device(call):
        log.append(call)
        entered.set()
        await release.wait()
        rt.hass.states.async_set(eid, "on", context=call.context)

    rt.hass.services.async_remove("light", "turn_on")
    rt.hass.services.async_register("light", "turn_on", device)
    with patch.object(plans, "time", return_value=row["due"] + 0.02):
        task = asyncio.create_task(rt.planner.execute(key))
        try:
            await asyncio.wait_for(entered.wait(), 2)
            assert rt.planner.tasks[key]["status"] == "claimed"
            assert "nicht mehr offen" in await ask("Mach das doch nicht")
        finally:
            release.set()
            await task
        assert rt.journal.data["receipts"][key]["status"] == "confirmed"
        assert "storniert" not in await ask("Brich die geplante Schaltung ab")
        await rt.planner.execute(key)
    assert len(log) == 1


async def test_active_duration_requires_disambiguation(installed):
    rt, eid, log, ask = await lamp(installed)
    for answer in ["Nur den Plan abbrechen", "Jetzt ausschalten"]:
        rt.hass.states.async_set(eid, "off")
        await rt.hass.async_block_till_done()
        await ask("Schalte das Fensterlicht für zwei Minuten an")
        n = len(log)
        assert "Abschaltung" in await ask("Schalte es wieder aus")
        assert rt.planner.tasks and len(log) == n
        await ask(answer)
        assert not rt.planner.tasks and len(log) == n + int(answer.startswith("Jetzt"))
