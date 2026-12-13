"""X02/X06/X18. Keep punctuation when deciding whether a person gave consent."""

from time import monotonic
from unittest.mock import AsyncMock

import pytest
from language_022 import stored
from test_v014 import lamp
from test_v021_homes import converse
from test_v022_unit_dialog import session

from custom_components.friday_local import encyclopedia


@pytest.mark.parametrize("kind", ["remember", "public_research", "proposed_control"])
@pytest.mark.parametrize("lang", ["de", "en"])
async def test_uncertain_reply_discards_the_proposal(installed, monkeypatch, kind, lang):
    h, entry, owner = installed
    rt, eid, calls, _ = await lamp(installed)
    rt.settings.update(language=lang, research_enabled=True, diagnostic_trace=True)
    lookup = AsyncMock(return_value=("Skylark", "A test bird sings in flight.", 99))
    monkeypatch.setattr(encyclopedia, "lookup", lookup)
    de = lang == "de"
    yes = "Ja" if de else "Yes"
    intro = {
        "remember": "Merke dir, dass ich kurze Antworten bevorzuge"
        if de
        else "Remember that I prefer short answers",
        "public_research": "Recherchiere Feldlerche" if de else "Research skylark",
        "proposed_control": "Ich hätte das Fensterlicht gerne eingeschaltet",
    }[kind]

    async def speak(line):
        return await converse(h, entry, owner, lang, line, "chat14")

    first = stored(rt)
    for form in (
        "{}?",
        "{}？",
        "{}﹖",
        "{}⁈",
        "{}❓",
        "{}‽",
        "{}؟",
        "¿{}",
        "{}…",
        "ok „{}“",
        "Okay, '{}'",
        "{} —",
        "({})",
        ">>{}<<",
        "‘{}’",
        "OK: «{}»",
        "{}\u200b?",
        "{}⁇",
    ):
        await speak(intro)
        assert session(installed).pending.get("type") == kind
        await speak(form.format(yes))
        assert not session(installed).pending
        await speak(yes)
        assert not calls and stored(rt) == first and not lookup.called, form
        assert h.states.is_state(eid, "off") and not rt.provider.calls
    await speak(intro)
    await speak("Ja, bitte!" if de else "Yes, please!")
    await speak(yes)
    assert lookup.await_count == int(kind == "public_research")
    assert len(calls) == int(kind == "proposed_control")
    assert len(rt.journal.data["facts"]) == int(kind == "remember")


@pytest.mark.parametrize("kind", ["habit_save", "relation_save", "shared_supply_off", "paid"])
async def test_question_does_not_enter_other_approval_handlers(installed, monkeypatch, kind):
    from custom_components.friday_local import habits, relations

    rt, _, calls, ask = await lamp(installed)
    await ask("Hallo")
    blocked = AsyncMock(side_effect=AssertionError("not a confirmation"))
    monkeypatch.setattr(habits, "save", blocked)
    monkeypatch.setattr(relations, "edit", blocked)
    monkeypatch.setattr(relations, "switch", blocked)
    monkeypatch.setattr(rt.paid, "answer", blocked)
    for answer in ("Ja?", "Ja‽", "okay „Ja“"):
        sess = session(installed)
        sess.pending = {"type": kind, "expires": monotonic() + 10}
        await ask(answer)
        assert not sess.pending
        await ask("Ja")
    blocked.assert_not_awaited()
    assert not calls and not rt.provider.calls


async def test_quoted_and_questioned_followups_cannot_act(installed):
    rt, eid, calls, ask = await lamp(installed)
    for raw in (
        "Und wieder aus？",
        "Ok „wieder aus“",
        "ＯＫ„wieder aus“",
        "ok–„wieder aus“",
        "Bitte『wieder aus』",
        "Okay, 'wieder aus'",
        "und »wieder aus«",
        "Wieder aus⁉",
        "„wieder aus“",
        "Okay, bitte ›wieder aus‹",
        "wieder aus❔",
    ):
        await ask("Schalte Fensterlicht ein")
        n = len(calls)
        await ask(raw)
        await ask("Ja")
        assert len(calls) == n and rt.hass.states.is_state(eid, "on"), raw
    await ask("Schalte Fensterlicht ein")
    await ask("Okay, und jetzt wieder aus")
    assert calls[-1][:2] == ("turn_off", eid)


async def test_scheduling_uses_question_punctuation(installed):
    rt, _, log, ask = await lamp(installed)
    rt.settings.update(everyday=True, jobs=True)
    await ask("Stelle einen Timer für fünf Minuten")
    assert len(rt.db.jobs) == 1
    await ask("Schalte das Fensterlicht in acht Minuten ein")
    assert len(rt.planner.tasks) == 1
    stable = stored(rt)
    for text in (
        "Lösche den Timer？",
        "Pausiere den Timer⁇",
        "Brich den Plan ab‽",
        "Ok „Storniere den Schaltauftrag“",
        "Stelle einen Timer für 9 Minuten❓",
    ):
        await ask(text)
        await ask("Ja")
        assert stored(rt) == stable and not log, text
