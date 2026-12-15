"""A23-18. Real Assist path, two objects and no assumed STT punctuation."""

from copy import deepcopy
from time import monotonic
from unittest.mock import patch

import pytest
from test_v014 import lamp
from test_v022_unit_dialog import session
from test_v023_plan_language import SETUP

from custom_components.friday_local import schedule

TIMER = "Stelle einen Timer für neun Minuten"


async def setup_pair(installed, last):
    rt, _, calls, ask = await lamp(installed)
    rt.settings.update(everyday=True, jobs=True)
    for line in (TIMER, SETUP) if last == "plan" else (SETUP, TIMER):
        await ask(line)
    assert len(rt.planner.tasks) == len(rt.db.jobs) == 1
    assert not calls and not rt.journal.data["receipts"]
    return rt, calls, ask


@pytest.mark.parametrize("last", ["timer", "plan"])
@pytest.mark.parametrize(
    "line",
    [
        "Den brauche ich nicht mehr lösch ihn bitte",
        "Ich brauche ihn nicht mehr. Bitte lösch ihn.",
        "Den will ich doch nicht mehr, bitte lösche ihn jetzt.",
        "Ich brauch ihn nicht mehr, kannst du ihn löschen?",
        "Den brauhce ich nicht mehr, lösche ihn bitte",
        "Ich möchte ihn nicht mehr könntest du ihn bitte jetzt abbrechen?",
        "Den brauch ich net mehr. Brich ihn jetzt bitte ab!",
        "Ich will den doch nicht mehr würdest du den löschen",
    ],
)
async def test_two_objects(installed, last, line):
    rt, calls, ask = await setup_pair(installed, last)
    jobs = deepcopy(rt.db.jobs)
    plans = deepcopy(rt.planner.tasks)
    ((key, row),) = (jobs if last == "timer" else plans).items()
    answer = await ask(line)
    assert rt.db.jobs == ({} if last == "timer" else jobs), answer
    assert rt.planner.tasks == ({} if last == "plan" else plans), answer
    assert not session(installed).pending
    receipts = deepcopy(rt.journal.data["receipts"])
    assert set(receipts) == {key} and receipts[key]["owner"] == row["owner"] == installed[2].id
    assert receipts[key]["status"] == "cancelled"
    await ask("Ja")
    await ask(line)
    assert not calls and not rt.provider.calls and not rt.paid.calls
    assert rt.db.jobs == ({} if last == "timer" else jobs)
    assert rt.planner.tasks == ({} if last == "plan" else plans)
    assert rt.journal.data["receipts"] == receipts


@pytest.mark.parametrize("last", ["timer", "plan"])
@pytest.mark.parametrize(
    "line",
    [
        "Den brauche ich nicht mehr, lösch ihn bitte?",
        "Ich brauche ihn nicht mehr kannst du ihn nicht löschen?",
        "Ich brauche ihn nicht mehr. Kannst du ihn nie abbrechen?",
        "Ich brauche ihn nicht mehr, könntest du den anderen löschen?",
        "Ich will ihn nicht mehr könntest du ihn löschen oder behalten?",
        "Wenn ich ihn nicht mehr brauche kannst du ihn löschen?",
        "Kannst du ihn löschen?",
        "Er sagte den brauch ich nicht mehr lösch ihn",
        "Den brauche ich nicht mehr lösch ihn später",
        "Den brauche ich nicht mehr, lösch ihn nciht",
        "Den brauche ich nicht mehr. Bitte lösch ihn nicht.",
        "Den brauche ich nicht mehr löshc ihn bitte",
        "Die Schaltung brauche ich nicht mehr kannst du ihn löschen?",
        "Den Timer brauche ich nicht mehr brich den Plan ab",
        "Den brauche ich nicht mehr, brich den in einer Minute ab",
        "Den brauche ich nicht mehr? Lösch ihn bitte.",
        "„Den brauche ich nicht mehr. Lösch ihn bitte.“",
        "Den brauche ich nicht mehr. Lösche ihn und schalte das Licht ein",
        "Den brauche ich nicht mehr. Kann ich ihn löschen?",
        "Ich will ihn nicht mehr löschen",
    ],
)
async def test_polarity_and_boundary(installed, last, line):
    rt, calls, ask = await setup_pair(installed, last)
    before = deepcopy((rt.db.jobs, rt.planner.tasks))
    out = await ask(line)
    assert before == (rt.db.jobs, rt.planner.tasks) and not calls, out
    await ask("Ja")
    assert before == (rt.db.jobs, rt.planner.tasks) and not calls
    assert not rt.paid.calls and not rt.journal.data["receipts"]


@pytest.mark.parametrize("change", ["expiry", "changed", "invalidated", "revoked"])
async def test_durable_timer_guard(installed, change):
    rt, calls, ask = await setup_pair(installed, "timer")
    real = rt.db.commit
    dialog = session(installed)
    key = next(iter(rt.db.jobs))
    plans = deepcopy(rt.planner.tasks)
    seen = []

    async def delayed(**kwargs):
        seen.append(kwargs["jobs"])
        if change == "expiry":
            with patch.object(schedule, "monotonic", return_value=monotonic() + 31):
                return await real(**kwargs)
        if change == "invalidated":
            dialog.invalidated = True
        if change == "revoked":
            rt.settings.update(owner_timer=False)
        if change == "changed":
            rt.db.jobs[key]["due"] += 300
        return await real(**kwargs)

    with patch.object(rt.db, "commit", side_effect=delayed):
        out = await ask("Den möchte ich nicht mehr lösch ihn jetzt")
    assert seen == [{}] and key in rt.db.jobs and rt.planner.tasks == plans, out
    assert not rt.journal.data["receipts"] and not calls


@pytest.mark.parametrize(
    "request_text",
    [
        "Die brauch ich nicht mehr könntest du sie bitte stornieren?",
        "Die geplante Schaltung möchte ich nicht mehr. Brich sie bitte ab.",
        "Ich will die Schaltung nicht mehr lösch sie jetzt",
        "Den Zeitauftrag brauche ich nicht mehr würdest du den Auftrag löschen?",
    ],
)
async def test_listed_plan(installed, request_text):
    rt, calls, ask = await setup_pair(installed, "timer")
    await ask("Zeige meine Zeitaufträge")
    plans = deepcopy(rt.planner.tasks)
    timers = deepcopy(rt.db.jobs)
    out = await ask(request_text)
    assert not rt.planner.tasks and rt.db.jobs == timers and not calls, out
    assert set(rt.journal.data["receipts"]) == set(plans) and not rt.provider.calls


@pytest.mark.parametrize("last,slot", [("plan", "reviewed_plan"), ("timer", "new_timer")])
async def test_retraction_received_before_reference(installed, last, slot):
    rt, calls, ask = await setup_pair(installed, last)
    dialog = session(installed)
    stamp, token = dialog.refs[slot]
    dialog.refs[slot] = (stamp + 5, token)
    before = deepcopy((rt.db.jobs, rt.planner.tasks))
    out = await ask("Den möchte ich nicht mehr. Lösch ihn jetzt.")
    await ask("Ja")
    assert before == (rt.db.jobs, rt.planner.tasks) and not calls, out
    assert not rt.journal.data["receipts"]
