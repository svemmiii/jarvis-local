"""X02, X05, X11. An undo must address exactly one active plan and never dispatch."""

from copy import deepcopy
from time import time
from unittest.mock import patch

import pytest
from test_household import grant
from test_v014 import lamp
from test_v022_schedule_dialog import pair
from test_v022_unit_dialog import session

from custom_components.friday_local import plans


@pytest.mark.parametrize(
    "line",
    [
        "Nimm den gerade erstellten Schaltauftrag zurück",
        "Den Schaltplan wieder stornieren",
        "Brich bitte den vorgemerkten Lichtplan ab",
        "Bitte lösche die eben geplante Schaltung",
        "Storniere das vorgemerkte Einschalten",
        "Nimm den neuen Plan wieder raus",
        "Mach die vorgemerkte Schaltung rückgängig",
        "Brich diese Schaltung komplett ab",
        "Bitet den letzten Schatlauftrag zurücknehmen",
        "Cancel my planned action",
        "Remove that pending command",
    ],
)
async def test_no_device_or_stale_callback(installed, line):
    rt, _, log, ask = await lamp(installed)
    await ask("Schalte das Fensterlicht in acht Minuten ein")
    ((key, row),) = rt.planner.tasks.items()
    out = await ask(line)
    assert not rt.planner.tasks and not rt.planner.listeners, out
    receipt = deepcopy(rt.journal.data["receipts"][key])
    assert receipt["status"] == "cancelled" and receipt["owner"] == row["owner"]
    with patch.object(plans, "time", return_value=row["due"] + 1):
        await rt.planner.execute(key)
        await rt.planner.restore()
        await rt.hass.async_block_till_done()
    assert not log and not rt.provider.calls and not rt.db.jobs
    assert rt.journal.data["receipts"][key] == receipt


@pytest.mark.parametrize(
    "line",
    [
        "Storniere das geplante Ausschalten",
        "Das Abschalten stornieren",
        "Storniere das geplante Einschalten?",
        "Brich die vorgemerkte Aktion nicht ab",
        "Nimm die geplante Aktion nur bei Regen zurück",
        "Nimm den Schaltauftrag zurück und schalte sofort ein",
        "Brich diesen Plan ab oder warte",
        "Nimm den Schaltauftrag in drei Minuten zurück",
        "Nimm den Timer wieder zurück",
        "„Nimm den Schaltauftrag zurück“",
        "Welchen Schaltauftrag kannst du zurücknehmen?",
        "Please do not cancel the planned switch",
    ],
)
async def test_no_unintended_withdrawal(installed, line):
    rt, _, log, ask = await lamp(installed)
    await ask("Schalte das Fensterlicht in neun Minuten ein")
    before = deepcopy(rt.planner.tasks)
    assert before
    reply = await ask(line)
    assert rt.planner.tasks == before and not log, (line, reply)


@pytest.mark.parametrize("change", ["another", "revoked", "elapsed", "topic", "timer"])
async def test_bound_plan(installed, change):
    rt, eid, log, ask = await lamp(installed)
    rt.settings.update(everyday=True, jobs=True)
    await ask("Schalte das Fensterlicht in neun Minuten ein")
    key = next(iter(rt.planner.tasks))
    if change == "revoked":
        await grant(rt, installed[2].id, [eid], "block")
    if change == "elapsed":
        rt.planner.tasks[key]["due"] = time() - 1
    if change == "topic":
        await ask("Was ist 17 plus 13?")
    if change == "timer":
        await ask("Stelle einen Timer für fünf Minuten")
    before = deepcopy(rt.planner.tasks)
    timers = deepcopy(rt.db.jobs)
    out = await ask("Nimm den Schaltauftrag zurück", "unrelated" if change == "another" else "chat14")
    assert rt.planner.tasks == before and rt.db.jobs == timers and not log, out


async def test_two_plans_need_choice(installed):
    rt, eid, other, log, ask = await pair(installed, "Seitenlicht")
    await ask("Schalte Fensterlicht in fünf Minuten ein")
    await ask("Schalte Seitenlicht in acht Minuten ein")
    assert len(rt.planner.tasks) == 2
    before = deepcopy(rt.planner.tasks)
    await ask("Nimm den letzten Schaltauftrag zurück")
    assert session(installed).pending.get("type") == "cancel_plan" and rt.planner.tasks == before
    await ask("Garten")
    assert [row["entity"] for row in rt.planner.tasks.values()] == [eid] and not log


@pytest.mark.parametrize(
    "line",
    [
        "Schalte das Fensterlicht in genau 13 Minuten an",
        "Schalte für mich das Fensterlicht in 13 Minuten an",
        "Im Salon in 13 Minuten das Fensterlicht einschalten",
        "Schalte das Fensterlicht nach exakt 13 Minuten ein",
    ],
)
async def test_preserve_delay(installed, line):
    rt, eid, log, ask = await lamp(installed)
    start = time()
    out = await ask(line)
    assert len(rt.planner.tasks) == 1 and not log, out
    job = next(iter(rt.planner.tasks.values()))
    assert start + 779 < job["due"] < time() + 781 and job["entity"] == eid
    assert job["mode"] == "delay" and job["action"] == "on"
