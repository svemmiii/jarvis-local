"""X02/X05/X11. A confirmation acts only on a visible, unchanged, unexpired job."""

import asyncio
from copy import deepcopy
from time import monotonic, time

import pytest
from test_v014 import lamp
from test_v022_unit_dialog import session


async def pair(installed, names=("Brot", "Reis")):
    rt, _, calls, ask = await lamp(installed)
    rt.settings.update(everyday=True, jobs=True, diagnostic_trace=True)
    for n, name in enumerate(names):
        out = await ask(f"Stelle einen Timer namens {name} für {n + 6} Minuten")
        assert len(rt.db.jobs) == n + 1, out
    return rt, calls, ask


@pytest.mark.parametrize("reply", ["Nr. 2", "Option 2", "den zweiten", "Reis"])
async def test_repeated_choice_does_not_forget_operation(installed, reply):
    rt, calls, ask = await pair(installed)
    first, second = rt.db.jobs
    original = deepcopy(rt.db.jobs)
    text = await ask("Pausiere den Timer")
    slot = session(installed).pending
    assert slot["type"] == "job_choice" and "Brot" in text and "Reis" in text
    assert 0 < slot["expires"] - monotonic() <= 30
    for invalid in ("Ja", "Nummer 7", "-2", "Nummer 1,5", "Reiss"):
        out = await ask(invalid)
        assert session(installed).pending is slot and rt.db.jobs == original, (invalid, out)
    result = await ask(reply)
    assert rt.db.jobs[first] == original[first] and rt.db.jobs[second]["status"] == "paused", result
    assert not session(installed).pending and not calls and not rt.provider.calls


@pytest.mark.parametrize(
    "line", ["Nein", "Nicht die erste", "Abbrechen", "Was ist 17 plus 12?", "Stopp", "Lass das"]
)
async def test_cancel_or_change_topic_discards_choice(installed, line):
    rt, calls, ask = await pair(installed)
    original = deepcopy(rt.db.jobs)
    await ask("Beende den Timer")
    assert session(installed).pending.get("type") == "job_choice"
    result = await ask(line)
    if "17" in line:
        assert "29" in result
    assert not session(installed).pending
    await ask("Nummer 1")
    assert rt.db.jobs == original and not calls


@pytest.mark.parametrize("change", ["elapsed", "paused", "expired", "extended", "blocked_lock", "removed"])
async def test_changed_entry_rejects_pending_deletion(installed, change):
    rt, calls, ask = await pair(installed)
    first, second = rt.db.jobs
    await ask("Beende den Timer")
    slot = session(installed).pending
    assert slot["type"] == "job_choice"
    if change == "elapsed":
        slot["expires"] = monotonic() - 1
    elif change == "paused":
        await ask("Pausiere den Brot Timer", "other")
        assert rt.db.jobs[first]["status"] == "paused"
    elif change == "extended":
        due = rt.db.jobs[first]["due"]
        await ask("Verlängere den Brot Timer um 1 Minute", "other")
        assert rt.db.jobs[first]["due"] > due + 59
    elif change == "removed":
        await ask("Beende den Brot Timer", "other")
        assert first not in rt.db.jobs
    elif change == "expired":
        rt.scheduler.clocks[first] = (rt.db.jobs[first]["due"], monotonic() - 1)
    original = deepcopy(rt.db.jobs)
    if change == "blocked_lock":
        async with rt.db.lock:
            pending = asyncio.create_task(ask("1"))
            async with asyncio.timeout(2):
                while not rt.db.lock._waiters and not pending.done():
                    await asyncio.sleep(0.005)
            assert not pending.done()
            slot["expires"] = monotonic() - 1
        await pending
    else:
        await ask("1")
    assert rt.db.jobs == original and not calls and second in rt.db.jobs
    assert not session(installed).pending


async def test_duplicate_names_distinguished_by_time(installed):
    rt, calls, ask = await pair(installed, ("Reis", "Reis"))
    first, second = rt.db.jobs
    out = await ask("Beende den Timer")
    assert "1." in out and "2." in out and out.count(":") >= 2, out
    await ask("Reis")
    assert len(rt.db.jobs) == 2 and session(installed).pending.get("type") == "job_choice"
    await ask("Nummer 2")
    assert list(rt.db.jobs) == [first] and second in rt.journal.data["receipts"]


@pytest.mark.parametrize("word", ["Ja", "Nein", "Abbrechen", "Stopp", "Danke", "Timer"])
async def test_reserved_name_never_satisfies_a_write(installed, word):
    rt, calls, ask = await pair(installed)
    # Simulate a persisted name even if the current intent parser refuses its creation.
    first = next(iter(rt.db.jobs))
    async with rt.db.lock:
        await rt.db.commit(jobs={**rt.db.jobs, first: {**rt.db.jobs[first], "name": word}})
    await ask("Beende den Timer")
    assert session(installed).pending.get("type") == "job_choice"
    await ask(word)
    assert len(rt.db.jobs) == 2 and not calls


async def test_overlong_reduction_needs_explicit_scoped_cancellation(installed):
    rt, calls, ask = await pair(installed)
    first, second = rt.db.jobs
    original = deepcopy(rt.db.jobs)
    out = await ask("Verkürze den Brot Timer um zwanzig Minuten")
    assert "aufbrauchen" in out and "Brot" in out, out
    slot = session(installed).pending
    assert slot["type"] == "timer_end" and 0 < slot["expires"] - monotonic() <= 30
    await ask("Ja")
    assert session(installed).pending is slot and original == rt.db.jobs
    answer = await ask("Beende den Timer")
    assert "abgebrochen" in answer and rt.db.jobs == {second: original[second]}
    assert first in rt.journal.data["receipts"] and not calls


async def test_cross_dialog_changes_invalidate_timer_end(installed):
    rt, calls, ask = await pair(installed)
    await ask("Verkürze den Brot Timer um 20 Minuten")
    assert session(installed).pending.get("type") == "timer_end"
    await ask("Pausiere den Brot Timer", "other")
    original = deepcopy(rt.db.jobs)
    await ask("Beende den Timer")
    assert original == rt.db.jobs and not session(installed).pending


@pytest.mark.parametrize(
    "text",
    [
        "Erinnere mich morgen um 18:3 an Tee",
        "Erinnere mich morgen um 8:09:10 an das Buch",
        "Erinnere mich in 9 Minuten und 30 Sekund en an Tee",
        "Erinnere mich in 9 Minuten an Tee in 5 Stunden",
        "Remind me in thirteen minutes and 3 secs to check tea",
    ],
)
async def test_time_cannot_fall_into_reminder_body(text):
    from datetime import UTC

    from custom_components.friday_local.intents import clean
    from custom_components.friday_local.model import Rejected
    from custom_components.friday_local.schedule import new_reminder

    with pytest.raises(Rejected):
        new_reminder(text, clean(text), UTC, time())
