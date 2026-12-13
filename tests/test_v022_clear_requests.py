"""X01/X04/X06/X07/X10/X11: explicit addressee, short reference and conflicting cancellation."""

import asyncio
from copy import deepcopy
from time import monotonic

import pytest
from test_household import create, grant
from test_runtime import message
from test_v014 import lamp
from test_v022_job_dialog import pair
from test_v022_unit_dialog import session

from custom_components.friday_local import context


@pytest.mark.parametrize(
    "line",
    [
        "Ich möchte, dass du das Fensterlicht ausschaltest.",
        "Ich möchte gern, dass du bitte das Fensterlicht ausmachst!",
        "Ich moechte dass du das Fensterlicht abschaltest",
        "Ich will, dass du Fensterlicht ausschaltest",
    ],
)
async def test_exact_addressed_order(installed, line):
    rt, eid, calls, ask = await lamp(installed)
    await ask("Schalte das Fensterlicht ein")
    ans = await ask(line, "fresh")
    assert [c[:2] for c in calls] == [("turn_on", eid), ("turn_off", eid)], ans
    assert "Fensterlicht" in ans and "aus" in ans
    assert not rt.provider.calls and not rt.planner.tasks


async def test_identical_delivery_is_not_a_second_request(installed):
    _, _, owner = installed
    rt, eid, calls, _ = await lamp(installed)
    req = message(owner, "Ich möchte, dass du das Fensterlicht einschaltest")
    replies = await asyncio.gather(*(rt.handle(req, str(n)) for n in range(10)))
    assert [c[:2] for c in calls] == [("turn_on", eid)]
    assert sum(text == rt.messages("de").say("duplicate") for text, _ in replies) == 9


@pytest.mark.parametrize(
    "phrase",
    [
        "Ich möchte, dass du das Fensterlicht nicht einschaltest.",
        "Ich möchte, dass du das Fensterlicht nciht einschaltest.",
        "Ich möchte, dass du das Fensterlicht ein schaltest?",
        "Ich möchte, dass du das Fensterlicht einschaltest？",
        "„Ich möchte, dass du das Fensterlicht einschaltest“",
        "Ich möchte, dass du „das Fensterlicht“ einschaltest.",
        "Ich möchte, dass du das Fensterlicht einschaltest, wenn es dunkel wird.",
        "Ich möchte, dass du das Fensterlicht einschaltest und wieder ausmachst.",
        "Ich möchte, dass du das Fensterlicht irgendwann einschaltest",
        "Ich möchte, dass du alle Lichter einschaltest",
        "Ich möchte, dass du das Fensterliicht einschaltest.",
        "Er sagte, ich möchte, dass du das Fensterlicht einschaltest.",
        "Ich wünschte, dass du das Fensterlicht einschaltest.",
        "Ich möchte, dass du es einschaltest.",
        "Ich möchte, dass du das Fensterlicht einschaltest oder ausschaltest.",
    ],
)
async def test_uncertain_frame_never_turns_into_a_write(installed, phrase):
    rt, _, calls, ask = await lamp(installed)
    await ask(phrase)
    await ask("Ja")
    assert not calls and not rt.planner.tasks and not rt.db.jobs, phrase


@pytest.mark.parametrize("blocked", [True, False])
async def test_second_target_or_withdrawn_grant(installed, blocked):
    h, _, owner = installed
    rt, eid, calls, ask = await lamp(installed)
    if blocked:
        await grant(rt, owner.id, [eid], "block")
    else:
        other = create(h, "light", "other", "Fensterlicht", "Keller")
        await rt.catalog.rebuild()
        await grant(rt, owner.id, [other], "control")
    await ask("Ich möchte, dass du das Fensterlicht einschaltest")
    await ask("Ja")
    assert not calls and not rt.planner.tasks


@pytest.mark.parametrize(
    "phrase",
    [
        "Die bitte gleich wieder ausmachen.",
        "Sie gleich wieder abschalten!",
        "Es bitte gleich wieder ausschalten",
        "Diese gleich wieder ausknipsen",
    ],
)
async def test_follow_one_current_control(installed, phrase):
    rt, eid, calls, ask = await lamp(installed)
    await ask("Schalte das Fensterlicht ein")
    reply = await ask(phrase)
    assert [c[:2] for c in calls] == [("turn_on", eid), ("turn_off", eid)], reply
    await ask(phrase)
    assert len(calls) == 2 and not rt.provider.calls and not rt.planner.tasks


@pytest.mark.parametrize("change", ["expired", "revoked", "other", "topic", "collision"])
async def test_no_guessing_from_old_reference(installed, monkeypatch, change):
    h, _, owner = installed
    rt, eid, calls, ask = await lamp(installed)
    if change == "collision":
        other = create(h, "light", "other", "Gleich", "Keller")
        await rt.catalog.rebuild()
        await grant(rt, owner.id, [other], "control")
    await ask("Schalte das Fensterlicht ein")
    if change == "expired":
        later = monotonic() + 1801
        monkeypatch.setattr(context, "monotonic", lambda: later)
    elif change == "revoked":
        await grant(rt, owner.id, [eid], "block")
    elif change == "topic":
        await ask("Wie viel ist 17 plus 12?")
    await ask("Die bitte gleich wieder ausmachen.", "other" if change == "other" else "chat14")
    assert [c[:2] for c in calls] == [("turn_on", eid)]
    assert not rt.planner.tasks


@pytest.mark.parametrize(
    "line",
    [
        "Die bitte nicht gleich wieder ausmachen.",
        "Die bitte gleich wieder ausmachen?",
        "Die bitte gleich wieder ausmachen und einschalten",
        "„Die bitte gleich wieder ausmachen“",
        "Die bitte gleich wieder ausmachen, wenn ich gehe",
    ],
)
async def test_guard_followup(installed, line):
    rt, eid, calls, ask = await lamp(installed)
    await ask("Schalte das Fensterlicht ein")
    await ask(line)
    await ask("Ja")
    assert [c[:2] for c in calls] == [("turn_on", eid)] and not rt.planner.tasks


@pytest.mark.parametrize(
    "phrase",
    [
        "Den möchte ich doch nicht, brich den Timer ab.",
        "Den möcthe ich doch nicht, brich den Timer ab.",
        "Den will ich nicht, beende den Timer",
        "Den möchte ich nicht, stoppe den Timer!",
    ],
)
async def test_conflict_requires_explicit_end(installed, phrase):
    rt, calls, ask = await pair(installed, ("Gebäck",))
    before = deepcopy(rt.db.jobs)
    text = await ask(phrase)
    assert before == rt.db.jobs and "Gebäck" in text and "Beende den Timer" in text, text
    slot = session(installed).pending
    assert slot["type"] == "timer_end" and 0 < slot["expires"] - monotonic() <= 30
    for follow in ("Ja", "Okay"):
        repeated = await ask(follow)
        assert before == rt.db.jobs and "Beende den Timer" in repeated
        assert session(installed).pending is slot
    await ask("Beende den Timer")
    assert not rt.db.jobs and len(rt.journal.data["receipts"]) == 1
    assert not calls and not rt.provider.calls and not rt.planner.tasks


@pytest.mark.parametrize("change", ["no", "stop", "expired", "paused", "disabled"])
async def test_changed_job_not_cancelled(installed, change):
    rt, calls, ask = await pair(installed, ("Brot",))
    await ask("Den möchte ich nicht, brich den Timer ab.")
    slot = session(installed).pending
    assert slot["type"] == "timer_end"
    if change in {"no", "stop"}:
        await ask("Nein" if change == "no" else "Stopp")
        assert not session(installed).pending
        await ask("Ja")
    else:
        if change == "expired":
            slot["expires"] = monotonic() - 1
        if change == "paused":
            await ask("Pausiere den Timer", "other")
        if change == "disabled":
            rt.settings.update(owner_timer=False)
        await ask("Beende den Timer")
    assert len(rt.db.jobs) == 1 and not rt.journal.data["receipts"] and not calls


@pytest.mark.parametrize("mode", ["indirect", "question", "multi", "quoted", "negated", "other", "typo"])
async def test_no_cancellation_preview_on_wrong_scope(installed, mode):
    names = ("Brot", "Reis") if mode == "multi" else ("Brot",)
    rt, calls, ask = await pair(installed, names)
    before = deepcopy(rt.db.jobs)
    line = "Den möchte ich doch nicht, brich den Timer ab"
    line = {
        "indirect": "Er sagt " + line,
        "question": line + "?",
        "quoted": "„" + line + "“",
        "negated": "Den möchte ich doch nicht, brich den Timer nicht ab",
        "typo": "Den möchte ich doch nicht, brich den Tiemr ab",
    }.get(mode, line)
    cid = "other" if mode == "other" else "chat14"
    await ask(line, cid)
    assert not any(s.pending.get("type") == "timer_end" for s in rt.dialogs.sessions.values())
    await ask("Ja", cid)
    assert rt.db.jobs == before and not calls and not rt.planner.tasks


async def test_second_timer_after_preview_forbids_deleting_either(installed):
    rt, calls, ask = await pair(installed, ("Brot",))
    await ask("Den möchte ich nicht, brich den Timer ab.")
    assert session(installed).pending["type"] == "timer_end"
    await ask("Stelle einen Timer namens Reis für 8 Minuten", "other")
    before = deepcopy(rt.db.jobs)
    assert len(before) == 2
    await ask("Beende den Timer")
    assert rt.db.jobs == before and not rt.journal.data["receipts"] and not calls
