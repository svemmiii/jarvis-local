"""A23-18. Negative desire, affirmative cancellation and an unrelated timer."""

from copy import deepcopy
from time import time
from unittest.mock import patch

import pytest
from test_household import grant
from test_v014 import lamp
from test_v022_schedule_dialog import pair
from test_v022_unit_dialog import session

from custom_components.friday_local import plans

REQUEST = "Den brauche ich nicht mehr, lösch ihn bitte"
SETUP = "Schalte das Fensterlicht in acht Minuten ein"


async def mixed(installed):
    rt, eid, calls, ask = await lamp(installed)
    rt.settings.update(everyday=True, jobs=True)
    await ask("Stelle einen Timer für fünf Minuten")
    await ask(SETUP)
    assert len(rt.db.jobs) == len(rt.planner.tasks) == 1
    return rt, eid, calls, ask


@pytest.mark.parametrize("review", [False, True])
@pytest.mark.parametrize(
    "line",
    [
        REQUEST,
        "Ich brauch den Schaltauftrag doch nicht mehr, bitte storniere ihn!",
        "Die geplante Schaltung brauche ich nicht mehr, lösche sie bitte.",
        "Ich will die nicht mehr, brich die Schaltung ab",
    ],
)
async def test_exact_plan(installed, review, line):
    rt, _, calls, ask = await mixed(installed)
    ((key, row),) = rt.planner.tasks.items()
    timers = deepcopy(rt.db.jobs)
    if review:
        await ask("Was ist 17 plus 13?")
        await ask("Zeige meine Zeitaufträge")
    answer = await ask(line)
    assert not rt.planner.tasks and not rt.planner.listeners, answer
    assert "Fensterlicht" in answer
    receipts = deepcopy(rt.journal.data["receipts"])
    assert set(receipts) == {key}
    assert receipts[key]["status"] == "cancelled" and receipts[key]["owner"] == row["owner"]
    with patch.object(plans, "time", return_value=row["due"] + 1):
        await rt.planner.execute(key)
        await rt.planner.restore()
        await rt.hass.async_block_till_done()
    assert rt.journal.data["receipts"] == receipts and rt.db.jobs == timers
    assert not calls and not rt.provider.calls


@pytest.mark.parametrize(
    "line",
    [
        "Nicht abbrechen",
        "Brich die geplante Schaltung nicht ab",
        "Lösch den Plan nicht",
        "Den brauche ich nicht mehr, lösch ihn nicht",
        "Den brauche ich nicht mehr, lösch ihn bitte?",
        "Den brauche ich nicht mehr",
        "Den Timer brauche ich nicht mehr, lösch den Plan",
        "Die Schaltung brauche ich nicht mehr, lösch ihn bitte",
        "Den Plan brauche ich nicht mehr, lösch den Timer",
        "Den brauche ich nicht mehr, lösch ihn und schalte das Licht an",
        "Den brauche ich nicht mehr, lösch sie bitte",
        "Den brauche ich nicht mehr, lösch alle",
    ],
)
async def test_scope(installed, line):
    rt, _, calls, ask = await mixed(installed)
    before = deepcopy((rt.planner.tasks, rt.db.jobs, rt.journal.data["receipts"]))
    answer = await ask(line)
    assert (rt.planner.tasks, rt.db.jobs, rt.journal.data["receipts"]) == before and not calls, answer
    if line.startswith(("Nicht", "Brich", "Lösch")):
        assert "nicht abgebrochen" in answer, answer


@pytest.mark.parametrize("change", ["expired", "due", "modified", "revoked", "topic", "session", "keep"])
async def test_original_scope(installed, change):
    rt, eid, calls, ask = await mixed(installed)
    ((key, row),) = rt.planner.tasks.items()
    if change == "expired":
        dialog = session(installed)
        stamp, data = dialog.refs["reviewed_plan"]
        dialog.refs["reviewed_plan"] = (stamp - 31, data)
    if change == "due":
        row["due"] = time() - 1
    if change == "modified":
        row["due"] += 180
    if change == "revoked":
        await grant(rt, installed[2].id, [eid], "block")
    if change == "topic":
        await ask("Was ist 17 plus 13?")
    if change == "keep":
        await ask("Nicht abbrechen")
    before = deepcopy((rt.planner.tasks, rt.db.jobs, rt.journal.data["receipts"]))
    out = await ask(REQUEST, "another" if change == "session" else "chat14")
    assert (rt.planner.tasks, rt.db.jobs, rt.journal.data["receipts"]) == before and not calls, (key, out)


async def test_never_select_between_plans(installed):
    rt, _, _, calls, ask = await pair(installed, "Seitenlicht")
    await ask(SETUP)
    await ask("Schalte Seitenlicht in acht Minuten ein")
    before = deepcopy(rt.planner.tasks)
    assert len(before) == 2
    answer = await ask(REQUEST)
    assert rt.planner.tasks == before and not calls and not rt.journal.data["receipts"], answer


@pytest.mark.parametrize(
    "line", ["Brauche nicht mehr, lösche bitte", "Brauch ich doch nicht mehr, bitte stornier!"]
)
@pytest.mark.parametrize("other", [False, True])
async def test_abbreviated(installed, line, other):
    if other:
        rt, _, calls, ask = await mixed(installed)
    else:
        rt, _, calls, ask = await lamp(installed)
        await ask(SETUP)
    before = deepcopy(rt.planner.tasks)
    key = next(iter(before))
    timers = deepcopy(rt.db.jobs)
    out = await ask(line)
    assert timers == rt.db.jobs and not calls and not rt.provider.calls, out
    if other:
        assert rt.planner.tasks == before and not rt.journal.data["receipts"], out
    else:
        assert not rt.planner.tasks and rt.journal.data["receipts"][key]["status"] == "cancelled", out


@pytest.mark.parametrize(
    "change", ["timeout", "account", "revoked", "invalidated", "modified", "claimed", "owner"]
)
async def test_recheck_at_commit(installed, change):
    rt, eid, calls, ask = await mixed(installed)
    ((key, row),) = rt.planner.tasks.items()
    timers = deepcopy(rt.db.jobs)
    real_cancel = rt.planner.cancel
    reached = []

    async def intervening(*args, **kwargs):
        # A real rights change also triggers the independent policy cleanup.
        # Let that path run exactly once and check its distinct receipt below.
        if args[1] != "cancelled":
            return await real_cancel(*args, **kwargs)
        reached.append(args[0])
        dialog = session(installed)
        if change == "timeout":
            stamp, data = dialog.refs["reviewed_plan"]
            dialog.refs["reviewed_plan"] = (stamp - 31, data)
        if change == "account":
            with patch.object(rt.hass.auth, "async_get_user", return_value=None):
                return await real_cancel(*args, **kwargs)
        if change == "revoked":
            await grant(rt, installed[2].id, [eid], "block")
        if change == "invalidated":
            dialog.invalidated = True
        if change == "modified":
            row["due"] += 180
        if change == "claimed":
            row["status"] = "claimed"
        if change == "owner":
            row["owner"] = "someone-else"
        return await real_cancel(*args, **kwargs)

    with patch.object(rt.planner, "cancel", side_effect=intervening):
        out = await ask(REQUEST)
    assert reached == [key] and not calls and timers == rt.db.jobs, out
    assert "ist storniert" not in out
    if change == "revoked":
        assert not rt.planner.tasks
        assert set(rt.journal.data["receipts"]) == {key}
        assert rt.journal.data["receipts"][key]["status"] == "blocked"
    else:
        assert key in rt.planner.tasks and not rt.journal.data["receipts"]


async def test_duration_protected(installed):
    rt, _, calls, ask = await lamp(installed)
    await ask("Schalte das Fensterlicht für acht Minuten ein")
    before = deepcopy(rt.planner.tasks)
    assert len(calls) == len(before) == 1
    assert next(iter(before.values()))["mode"] == "duration"
    await ask("Zeige meine Zeitaufträge")
    answer = await ask(REQUEST)
    assert rt.planner.tasks == before and len(calls) == 1 and not rt.journal.data["receipts"], answer
