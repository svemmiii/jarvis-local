"""Memory and timer regression checks. Synthetic data, no model."""

from copy import deepcopy
from time import monotonic, time

import pytest
from test_v014 import lamp
from test_v022_unit_dialog import session

from custom_components.friday_local import schedule


@pytest.mark.parametrize("start", ["Merke dir bitte, dass", "Bitte merke dir, dass", "Merk dir, dass"])
@pytest.mark.parametrize("term,value", [("Testwort", "Blauwal"), ("Lieblingsobst", "die Birne")])
async def test_note_intro(installed, start, term, value):
    rt, _, log, ask = await lamp(installed)
    question = f"{start} mein {term} {value} ist."
    prompt = await ask(question)
    assert term in prompt and not rt.journal.data["facts"]
    await ask("Ja")
    (row,) = rt.journal.data["facts"].values()
    assert row["text"] == f"mein {term} {value} ist"
    assert value in await ask(f"Was war nochmal mein {term}?")
    assert value in await ask(f"Was ist mein {term}?")
    await ask(f"Bitte vergiss mein {term} nicht.")
    assert len(rt.journal.data["facts"]) == 1
    await ask(f"Bitte vergiss mein {term}.")
    assert not rt.journal.data["facts"] and not log and not rt.provider.calls


async def test_literal_politeness(installed):
    rt, _, log, ask = await lamp(installed)
    await ask("Merke dir die Notiz: bitte Wasser mitnehmen")
    await ask("Ja")
    (row,) = rt.journal.data["facts"].values()
    assert "bitte Wasser mitnehmen" in row["text"] and not log


@pytest.mark.parametrize("name", ["Nudeln", "Kartoffeln", "Bohnen"])
async def test_topic_before_timer(installed, name):
    rt, _, log, ask = await lamp(installed)
    rt.settings.update(everyday=True, jobs=True)
    before = time()
    await ask(f"Stell mir für die {name} einen Timer auf zwölf Minuten.")
    ((key, row),) = rt.db.jobs.items()
    assert row["name"] == name and before + 720 <= row["due"] <= time() + 720
    assert name in await ask("Was ist denn die Restzeit?")
    await ask(f"Brich den Timer für die {name} bitte ab.")
    assert not rt.db.jobs and rt.journal.data["receipts"][key]["status"] == "cancelled"
    await ask("Ja")
    assert len(rt.journal.data["receipts"]) == 1 and not log and not rt.provider.calls


@pytest.mark.parametrize(
    "bad",
    [
        "Stell mir für die Nudeln keinen Timer auf zwölf Minuten.",
        "Stell mir für die Nudeln einen Timer auf minus zwölf Minuten.",
        "Stell mir für die Nudeln einen Timer auf zwölf Minuten und schalte das Fensterlicht ein",
        "Stell mir für die Nudeln einen Timer auf zwölf Minuten oder zwei Stunden",
        "Wenn ich koche, stell mir für die Nudeln einen Timer auf zwölf Minuten.",
        "Stell mir für die Nudeln einen Timer auf zwölf Minuten?",
        "„Stell mir für die Nudeln einen Timer auf zwölf Minuten“",
        "Stell mir für die Nudeln einen Timer auf zwölf Minuten und brich alle Timer ab",
    ],
)
async def test_topic_must_be_clear(installed, bad):
    rt, _, log, ask = await lamp(installed)
    rt.settings.update(everyday=True, jobs=True)
    await ask(bad)
    await ask("Ja")
    assert not rt.db.jobs and not rt.journal.data["receipts"] and not rt.planner.tasks and not log


@pytest.mark.parametrize("label", ["Nudeln", "die Nudeln", "für die Nudeln"])
def test_name_collision(label):
    jobs = {"a": {"name": "Nudeln"}, "b": {"name": label}, "c": {"name": "Soße"}}
    found = schedule.matching_jobs(jobs, "brich den timer fuer die nudeln ab", "delete", "timer")
    assert [k for k, _ in found] == ["a", "b"]


@pytest.mark.parametrize("situation", ["normal", "veto_only", "stale", "new_chat", "new_target"])
async def test_reviewed_timer(installed, situation):
    rt, _, log, ask = await lamp(installed)
    rt.settings.update(everyday=True, jobs=True)
    await ask("Stelle einen Timer für neun Minuten.")
    (key,) = rt.db.jobs
    if situation != "veto_only":
        assert "Minuten" in await ask("Wieviel Zeit hab ich denn noch?")
    before = deepcopy(rt.db.jobs)
    await ask("Brich den Timer auf gar keinen Fall ab.")
    assert rt.db.jobs == before
    if situation == "stale":
        sess = session(installed)
        stamp, record = sess.refs["reviewed_timer"]
        sess.refs["reviewed_timer"] = (min(stamp, monotonic() - 31), record)
    if situation == "new_target":
        await ask("Stelle einen Timer namens Brot für 11 Minuten")
        assert len(rt.db.jobs) == 2
        before = deepcopy(rt.db.jobs)
    await ask(
        "Den brauch ich nicht mehr, lösche ihn bitte.", "other" if situation == "new_chat" else "chat14"
    )
    await ask("Ja")
    if situation == "normal":
        assert not rt.db.jobs and rt.journal.data["receipts"][key]["status"] == "cancelled"
    else:
        assert rt.db.jobs == before and not rt.journal.data["receipts"]
    assert not log and not rt.planner.tasks and not rt.provider.calls
