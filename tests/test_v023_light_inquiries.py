"""R23-02/03/08. A literal status inquiry must never authorize a device action."""

import pytest
from test_household import create, grant
from test_v014 import lamp
from test_v022_unit_dialog import session
from test_v023_meaning import server

from custom_components.friday_local import live_questions
from custom_components.friday_local.intents import clean

QUESTIONS = [
    "Ist das Fensterlicht an oder nicht?",
    "Okay, ist das Fensterlicht eigentöich eingeschalt et?",
    "Friday, ist das Fensterlicht drnn einges chaltet?",
    "Hey Friday, ist das Fensterlicht moment an an?",
    "Ist das Fensterlicht moment an aus?",
    "Ist das Fensterlicht im Moment an?",
    "Ist das Fensterlicht am Leuchten?",
    "Sag mal, ob das Fensterlicht noch brennt.",
    "Sag mir, ob das Fensterlicht schon ausges chaltet ist.",
    "Ich wüsste gerne, ob das Fensterlicht leuchtet.",
    "Ich wüsste gern, ob das Fensterlicht noch an ist.",
    "Mich würde interessieren, ob das Fensterlicht noch eingeschaltet ist.",
    "Weißt du, ob das Fensterlicht eingeschaltet ist oder nicht?",
    "Kannst du mir kurz sagen, ob das Fensterlicht noch an ist?",
    "Kannst du mir sagen, leuchtet das Fensterlicht noch?",
    "Kannst du mir sagen, ist das Fensterlicht schon aus?",
    "Kannst du mal sehen, ob das Fensterlicht momentan aus ist?",
    "Würdest du bitte kurz nachsehen, ob das Fensterlicht gerade leuchtet?",
    "Könntest du mir mal eben sagen, ob das Fensterlicht angeschaltet ist?",
    "Könntest du nachschauen, ob das Fensterlicht gerade brennt oder nicht?",
    "Sag mal, ob das Fensterlicht moment an ausgescha ltet ist.",
]


@pytest.mark.parametrize("line", QUESTIONS)
@pytest.mark.parametrize("state", ["on", "off"])
async def test_named_state(installed, state, line):
    rt, eid, calls, ask = await lamp(installed)
    request = server(rt)
    rt.hass.states.async_set(eid, state, dict(rt.hass.states.get(eid).attributes))
    out = await ask(line)
    assert "Fensterlicht" in out and ("eingeschaltet" if state == "on" else "ausgeschaltet") in out, out
    assert ("ausgeschaltet" if state == "on" else "eingeschaltet") not in out
    current = session(installed)
    assert not current.pending and "direction_target" not in current.refs
    assert not request.called and not rt.paid.answer.called
    await ask("Ja")
    assert not calls and not rt.db.jobs and not rt.planner.tasks


@pytest.mark.parametrize("word", sorted(live_questions._STATE_WORDS))
def test_every_split_in_participle(word):
    for i in range(1, len(word)):
        predicate = word[:i] + " " + word[i:]
        frame = "ist das @ drnn " + predicate
        assert live_questions._state_frame(frame, frame), frame
        assert not live_questions._state_frame("schalte @ " + predicate, frame)


@pytest.mark.parametrize(
    "line",
    [
        "Mich würde interessieren, ob das Fensterlicht nicht eingeschaltet ist.",
        "Weißt du, ob das Fensterlicht aus ist oder nicht oder nicht?",
        "Sag mal, ob das Fensterlicht gestern an war.",
        "Sag mal, ob das Fensterlicht aus ist und schalte es dann an.",
        "Sag mal, ob das Fensterlicht aus ist oder mach es an.",
        "Kannst du mir sagen, ob das Fensterlicht morgen an ist?",
        "Schalte das Fensterlicht moment an an?",
        "Ich wüsste gern, ob das Fenster licht an ist.",
        "Sag mal, ob das Fensterlicht eingeschaltet ist, wenn es regnet.",
        "Schalte das Fensterlicht an oder nicht?",
        "Ich wüsste gerne, ob du das Fensterlicht anmachen kannst.",
        "Weißt du, ob das Fensterlicht nicht mehr leuchtet oder nicht?",
        "Weißt du, ob das Fensterlicht ausschalten oder nicht?",
        "Weißt du, ob das Fensterlicht in 30 Minuten an ist oder nicht?",
        "„Ist das Fensterlicht moment an an?“",
    ],
)
async def test_no_write_or_binding(installed, line):
    rt, _, calls, ask = await lamp(installed)
    assert live_questions.named_light(rt, None, line, clean(line)) is None
    result = await ask(line)
    assert not session(installed).pending and "direction_target" not in session(installed).refs, result
    await ask("Ja")
    assert not calls and not rt.db.jobs and not rt.planner.tasks, result


@pytest.mark.parametrize("mode", ["blocked", "unknown", "unavailable", "duplicate", "nested", "second"])
@pytest.mark.parametrize("question", [QUESTIONS[1], QUESTIONS[11], QUESTIONS[12]])
async def test_no_fabricated_answer(installed, mode, question):
    rt, eid, calls, ask = await lamp(installed)
    h, _, user = installed
    if mode == "blocked":
        await grant(rt, user.id, [eid], "block")
    elif mode in {"unknown", "unavailable"}:
        h.states.async_set(eid, mode, dict(h.states.get(eid).attributes))
    else:
        label = {"nested": "Fensterlicht noch", "duplicate": "Fensterlicht", "second": "Deckenlicht"}[mode]
        other = create(h, "light", "other", label, "Bad", value="on")
        await rt.catalog.rebuild()
        await grant(rt, user.id, [other], "block")
        if mode == "second":
            question = question.replace("Fensterlicht", "Fensterlicht und das Deckenlicht")
        if mode == "nested":
            question = question.replace("Fensterlicht ", "Fensterlicht noch ", 1)
    out = await ask(question)
    assert "meldet eingeschaltet" not in out and "meldet ausgeschaltet" not in out, out
    assert not calls and not rt.db.jobs and not rt.planner.tasks


@pytest.mark.parametrize("answer", ["Ja", "Einschalten", "Schalte es an", "Nein"])
async def test_misspelt_umlaut_asks_for_complete_order(installed, answer):
    rt, eid, calls, ask = await lamp(installed)
    out = await ask("Ksnnst du das Fensterlicht für mich einschaöten?")
    assert "nichts geschaltet" in out and "Gerätenamen" in out, out
    assert "direction_target" not in session(installed).refs and not session(installed).pending
    await ask(answer)
    assert not calls and not rt.paid.calls and not rt.provider.calls
    await ask("Schalte das Fensterlicht ein")
    assert [row[:2] for row in calls] == [("turn_on", eid)]
