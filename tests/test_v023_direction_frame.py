"""An explicitly named light can ground a clarifying question, never a guess."""

import pytest
from test_v022_unit_dialog import session
from test_v023_dialog import lit


@pytest.mark.parametrize(
    "opening,particle,word",
    [
        ("Koenntset", "mal eben", "auusmachen"),
        ("Kannst", "doch btte", "azsmachen"),
        ("Könntest", "bi tte", "einnschalten"),
        ("Knannst", "jetzt", "eiinschalten"),
        ("Könntest", "doch bittte", "auscshalten"),
        ("Kaannst", "für mich", "asmachen"),
    ],
)
@pytest.mark.parametrize("reply", ["Ausschalten", "Ja", "Nein", "Nicht ausschalten"])
async def test_two_damaged_words(installed, opening, particle, word, reply):
    rt, eid, calls, ask = await lit(installed)
    question = f"{opening} du das Fensterlicht {particle} {word}?"
    prompt = await ask(question)
    assert not calls and not session(installed).pending and not session(installed).action
    assert "Fensterlicht" in prompt and "an oder aus" in prompt and "nichts geschaltet" in prompt, prompt
    await ask(reply)
    await ask("Ja")
    assert [call[:2] for call in calls] == ([("turn_off", eid)] if reply == "Ausschalten" else [])
    assert not rt.provider.calls and not rt.paid.calls and not rt.planner.tasks


@pytest.mark.parametrize("reply", ["Ausschalten", "Ja", "Nein", "Nicht ausschalten"])
async def test_possible_negative_blocks_the_reference(installed, reply):
    rt, _, calls, ask = await lit(installed)
    prompt = await ask("Kan nst du das Fensterlicht für mich einschalten?")
    assert "Verneinung" in prompt and not calls and not session(installed).pending, prompt
    assert "direction_target" not in session(installed).refs
    await ask(reply)
    await ask("Ja")
    assert not calls and not rt.provider.calls and not rt.planner.tasks


@pytest.mark.parametrize("reply", ["Ausschalten", "Ja", "Nein", "Nicht ausschalten"])
async def test_intact_direction_and_doubled_letter(installed, reply):
    rt, eid, calls, ask = await lit(installed)
    prompt = await ask("Kanbst du das Fensterlicht bitte aussschalten?")
    assert [call[:2] for call in calls] == [("turn_off", eid)], prompt
    assert "ausgeschaltet" in prompt and not session(installed).pending
    assert "direction_target" not in session(installed).refs
    await ask(reply)
    await ask("Ja")
    assert len(calls) == 1 and not rt.provider.calls and not rt.planner.tasks


@pytest.mark.parametrize(
    "question",
    [
        "Kannst du das Fensterlicht abmachen?",
        "Könntest du das Fensterlicht aufmachen?",
        "Kannst du das Fensterlicht zumachen?",
        "Kaanst du das Fensterlicht auslachen?",
        "Koenntset du das Fensterlicht anfachen?",
        "Kannst du das Fensterlicht nciht auusmachen?",
        "Könntest du das Fensterlicht n icht amachen?",
        "Kannst du das Fensterlicht im Hof auusmachen?",
        "Kaannst du das Fernsterlicht asmachen?",
        "Könntest du das Fensterlicht oder die Uhr asschalten?",
        "Kan nst du das Fensterlicht morgen einschalten?",
        "Kannst du für Peter das Fensterlicht auusmachen?",
        "Würde das Fensterlicht bttte mal auusmachen?",
        "Könntest du das Fensterlicht bitrte ausnachen?",
        "Kaannst du das Fensterlicht bitze auusmachen?",
        "‘Kaannst du das Fensterlicht asmachen?’",
    ],
)
async def test_no_direction_reference_for_uncertain_context(installed, question):
    rt, _, calls, ask = await lit(installed)
    text = await ask(question)
    assert not calls and "direction_target" not in session(installed).refs, text
    await ask("Ausschalten")
    await ask("Ja")
    assert not calls and not rt.planner.tasks and not rt.db.jobs
