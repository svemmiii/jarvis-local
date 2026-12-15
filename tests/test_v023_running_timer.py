"""Timer state, name, scope and explicit operation stay independent across turns."""

import asyncio
from copy import deepcopy
from time import time
from unittest.mock import patch

import pytest
from test_household import say
from test_v014 import lamp
from test_v022_reminder_dialog import inbox
from test_v022_unit_dialog import session

from custom_components.friday_local import schedule

START = "Stell mir bitte einen Timer für neun Minuten."
STOP = "Brich den laufenden Timer jetzt bitte ab."
COUNT = "Wie viele Timer laufen momentan?"


async def setup(installed, names=()):
    rt, _, calls, ask = await lamp(installed)
    rt.settings.update(everyday=True, jobs=True)
    for name in names:
        await ask(f"Stell mir für die {name} einen Timer auf zwölf Minuten.")
    if not names:
        await ask(START)
    assert len(rt.db.jobs) == (len(names) or 1)
    return rt, calls, ask


@pytest.mark.parametrize(
    "negative",
    [
        "Nee, den Timer bitte doch nicht abbrechen.",
        "Nein, meinen laufenden Timer nicht stoppen!",
        "Diesen aktiven Timer auf keinen Fall beenden.",
        "Den Timer doch nicht löschen.",
    ],
)
@pytest.mark.parametrize(
    "stop", [STOP, "Stoppe meinen aktiven Timer!", "Brich nun den laufenden Timer ab."]
)
async def test_live_cycle(installed, negative, stop):
    rt, calls, ask = await setup(installed)
    ((key, job),) = rt.db.jobs.items()
    original = deepcopy(job)
    assert 536 < job["due"] - time() <= 541
    left = await ask("Wie lange ist da noch übrig?")
    assert "Minuten" in left and "Sekunden" in left, left
    assert "unverändert" in await ask(negative)
    assert "läuft ein Timer" in await ask(COUNT)
    assert rt.db.jobs == {key: original} and not rt.journal.data["receipts"]
    assert "abgebrochen" in await ask(stop)
    assert not rt.db.jobs and rt.journal.data["receipts"][key]["status"] == "cancelled"
    assert "kein Timer" in await ask("Ist noch irgendein Timer aktiv?")
    await ask(stop)
    assert len(rt.journal.data["receipts"]) == 1
    assert not calls and not rt.planner.tasks and not rt.provider.calls and not rt.paid.calls


@pytest.mark.parametrize(
    "bad",
    [
        "„Brich den laufenden Timer jetzt ab.“",
        "Brich den laufenden Timer jetzt ab?",
        "Brich den laufenden Timer jetzt nicht ab.",
        "Brich den aktiven Timer morgen ab.",
        "Brich den laufenden Timer ab und mach das Fensterlicht an.",
        "Wenn es klingelt, brich den laufenden Timer ab.",
        "Brich den laufenden Timer oder die Erinnerung ab.",
        "Brich den laufenden Timer nciht ab.",
        "Stoppe meinen aktiven Timer vielleicht.",
    ],
)
async def test_no_inferred_cancellation(installed, bad):
    rt, calls, ask = await setup(installed)
    original = deepcopy(rt.db.jobs)
    await ask(bad)
    await ask("Ja")
    assert rt.db.jobs == original and not rt.journal.data["receipts"]
    assert not calls and not rt.planner.tasks


@pytest.mark.parametrize(
    "query", [COUNT, "Wieviele Timer laufen gerade noch?", "Wie viele meiner Timer sind aktiv?"]
)
async def test_select_by_state_only(installed, query):
    rt, calls, ask = await setup(installed, ["Nudeln", "Bohnen"])
    by_name = {v["name"]: k for k, v in rt.db.jobs.items()}
    text = await ask(query)
    assert "2 Timer" in text, text
    await ask("Pausiere den Nudeln Timer")
    first = by_name["Nudeln"]
    assert rt.db.jobs[first]["status"] == "paused"
    assert "läuft ein Timer" in await ask(query)
    await ask(STOP)
    assert set(rt.db.jobs) == {first}
    assert set(rt.journal.data["receipts"]) == {by_name["Bohnen"]}
    assert "kein Timer" in await ask(query)
    await ask(STOP)
    assert set(rt.db.jobs) == {first} and not calls and not rt.provider.calls


async def test_ambiguous_never_default_to_latest(installed):
    rt, calls, ask = await setup(installed, ["Nudeln", "Bohnen"])
    before = deepcopy(rt.db.jobs)
    await ask(STOP)
    slot = session(installed).pending
    assert slot["type"] == "job_choice" and slot["op"] == "delete"
    chosen = slot["choices"][0][0]
    await ask("Ja")
    assert rt.db.jobs == before and not rt.journal.data["receipts"]
    await ask("Timer Nummer 1")
    assert set(rt.db.jobs) == set(before) - {chosen} and not calls
    assert set(rt.journal.data["receipts"]) == {chosen}


@pytest.mark.parametrize("name", ["Laufenden", "Jetzt"])
async def test_paused_literal_collision(installed, name):
    rt, calls, ask = await setup(installed, ["Nudeln", "Bohnen"])
    row = next(iter(rt.db.jobs.values()))
    row.update(status="paused", due=None, left=60, name=name)
    before = deepcopy(rt.db.jobs)
    await ask(STOP)
    await ask("Ja")
    assert rt.db.jobs == before and not rt.journal.data["receipts"] and not calls


@pytest.mark.parametrize("change", ["replaced", "paused", "expired", "revision", "new", "owner"])
async def test_change_during_lock_wait(installed, change):
    rt, calls, ask = await setup(installed)
    ((key, row),) = rt.db.jobs.items()
    entered = asyncio.Event()
    real = schedule.Scheduler.running_timers

    async def observe(self, *args, **kwargs):
        entered.set()
        return await real(self, *args, **kwargs)

    with patch.object(schedule.Scheduler, "running_timers", observe):
        async with rt.db.lock:
            request = asyncio.create_task(ask(STOP))
            await asyncio.wait_for(entered.wait(), 2)
            if change == "replaced":
                rt.db.jobs["another"] = rt.db.jobs.pop(key)
            elif change == "paused":
                row.update(status="paused", due=None, left=100)
            elif change == "expired":
                row["due"] = time() - 1
            elif change == "new":
                rt.db.jobs["another"] = dict(row, name="Other")
            elif change == "owner":
                row["owner"] = "changed"
            else:
                rt.rights_revision += 1
            before = deepcopy(rt.db.jobs)
        await request
    assert rt.db.jobs == before and not rt.journal.data["receipts"] and not calls


async def test_other_account_does_not_inherit_timer(installed):
    h, entry, _ = installed
    rt, calls, _ = await setup(installed, ["Nudeln"])
    other = await h.auth.async_create_user("Andere Person")
    before = deepcopy(rt.db.jobs)
    for line in (COUNT, STOP, "Wie lange ist da noch übrig?"):
        answer, _ = await say(h, entry, other.id, line, "chat14")
        assert "Nudeln" not in answer and "läuft ein Timer" not in answer and "Minuten" not in answer
    assert not calls and rt.db.jobs == before and not rt.journal.data["receipts"]


async def test_concurrent_explicit_stop_emits_one_receipt(installed):
    rt, calls, ask = await setup(installed)
    key = next(iter(rt.db.jobs))
    answers = await asyncio.gather(ask(STOP, "one"), ask(STOP, "two"))
    assert sum("abgebrochen" in a for a in answers) == 1
    assert not rt.db.jobs and not calls
    assert set(rt.journal.data["receipts"]) == {key}
    assert rt.journal.data["receipts"][key]["status"] == "cancelled"


async def test_reminder_outside_running_set(installed):
    rt, calls, ask, _ = await inbox(installed)
    await ask(START)
    assert "gespeichert" in await ask("Erinnere mich in 20 Minuten an die Nudeln.")
    [(key, reminder)] = [(k, v) for k, v in rt.db.jobs.items() if v["kind"] == "reminder"]
    assert "läuft ein Timer" in await ask(COUNT)
    await ask(STOP)
    assert rt.db.jobs == {key: reminder} and not calls
    assert "kein Timer" in await ask(COUNT)


async def test_expired_choice_never_retargets_survivor(installed):
    rt, calls, ask = await setup(installed, ["Nudeln", "Bohnen"])
    await ask(STOP)
    slot = session(installed).pending
    rejected = slot["choices"][0][0]
    rt.db.jobs.pop(rejected)
    survivor = deepcopy(rt.db.jobs)
    await ask("Timer Nummer 1")
    assert rt.db.jobs == survivor and not calls and not rt.journal.data["receipts"]
