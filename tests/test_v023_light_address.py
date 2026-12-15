"""R23-02/08. Require a direct addressee, a literal lamp and an intact direction."""

import pytest
from test_household import create, grant
from test_v022_unit_dialog import session
from test_v023_dialog import lit
from test_v023_meaning import ON, selection, server

ADDRESSED = "Hey Friday, machste das Fensterlicht doch mal aus?"
POLITE = "Friday, könnte st du das Fensterlicht jrtzt ausmachen?"


@pytest.mark.parametrize(
    ("text", "op"),
    [
        (ADDRESSED, "off"),
        ("Hey Friday, machste das Fensterlicht jetzt an?", "on"),
        ("Friday, machst du das Fensterlicht mal eben aus?", "off"),
        ("Hallo Friday, schaltest du das Fensterlicht nun ein?", "on"),
        ("Friday, knipste das Fensterlicht für mich aus?", "off"),
        ("Friday, knipst du das Fensterlicht jetzt aus?", "off"),
        (POLITE, "off"),
        ("Friday, könnte st du das Fensterlicht jrtzt anmachen?", "on"),
        ("Könnte st du das Fensterlicht jetzt einschalten?", "on"),
        ("Koennte st du das Fensterlicht abschalten?", "off"),
    ],
)
async def test_resolved(installed, text, op):
    rt, eid, calls, ask = await lit(installed)
    request = server(rt, selection(ON))
    if op == "on":
        rt.hass.states.async_set(eid, "off", dict(rt.hass.states.get(eid).attributes))
    reply = await ask(text, "new")
    assert [row[:2] for row in calls] == [("turn_" + op, eid)], reply
    assert rt.hass.states.is_state(eid, op)
    assert ("eingeschaltet" if op == "on" else "ausgeschaltet") in reply
    assert not session(installed, "new").pending
    await ask("Ja", "new")
    assert len(calls) == 1 and not request.called and not rt.paid.calls
    assert not rt.db.jobs and not rt.planner.tasks


@pytest.mark.parametrize(
    "line",
    [
        "Machste das Fensterlicht doch mal aus?",
        "Okay, machste das Fensterlicht doch mal aus?",
        "Friday, macht das Fensterlicht mal aus?",
        "Friday, knipste das Fensterlicht mal aus?",
        "Friday, machste das Fensterlicht jetzt nicht aus?",
        "Friday, machste das Fensterlicht doch nciht aus?",
        "Hey Friday, machste das Fensterlicht noch an oder aus?",
        "Hey Friday, machste das Fensterlicht morgen aus?",
        "Hey Friday, machste das Licht mal aus?",
        "Friday, machste das Fensterlicht aus, wenn es regnet?",
        "Friday, machste das Fensterlicht morgens aus?",
        "„Hey Friday, machste das Fensterlicht mal aus?“",
        "Friday, machste das Fensterlicht mal aus und dann wieder an?",
        "Hey Friday, machste das Fensetrlicht jetzt aus?",
        "Hey Friday, machste das Fensterlicht jetzt au?",
        "Hey Friday, schaltest du alle Lampen aus?",
        "Hey Friday, war das ein Beispiel, machste das Fensterlicht aus?",
        "Ich frage Friday, machste das Fensterlicht jetzt aus?",
        "Friday, könnte ich das Fensterlicht ausmachen?",
        "Friday, könnte es sein, dass du das Fensterlicht jetzt ausmachst?",
        "Könnte st du das Fensterlicht jetzt nicht ausschalten?",
        "Könnte st du das Fensterlicht jrtzt niht ausmachen?",
        "Könnte st du das Fensterlicht morgen ausmachen?",
        "Könnte st du das Fensterlicht nur ausmachen?",
        "Könnte st du das Fensterlicht auslachen?",
        "Kan nst du das Fensterlicht für mich butte ausschalten?",
    ],
)
async def test_no_order(installed, line):
    rt, eid, calls, ask = await lit(installed)
    out = await ask(line, "new")
    await ask("Ja", "new")
    assert not calls and rt.hass.states.is_state(eid, "on"), (line, out)
    assert not rt.planner.tasks and not rt.db.jobs and not rt.paid.calls


@pytest.mark.parametrize("line", [ADDRESSED, POLITE])
@pytest.mark.parametrize("mode", ["blocked", "duplicate", "address", "compound", "group", "read_only"])
async def test_target_integrity(installed, line, mode):
    rt, eid, calls, ask = await lit(installed)
    if mode in {"blocked", "read_only"}:
        await grant(rt, installed[2].id, [eid], "block" if mode == "blocked" else mode)
    elif mode == "group":
        rt.hass.states.async_set(
            eid, "on", dict(rt.hass.states.get(eid).attributes, entity_id=["light.other"])
        )
    else:
        name = {
            "duplicate": "Fensterlicht",
            "address": "Friday",
            "compound": "Fensterlicht " + ("doch" if line == ADDRESSED else "jrtzt"),
        }[mode]
        create(rt.hass, "light", "neighbour", name, "Archiv")
        await rt.catalog.rebuild()
    out = await ask(line, "fresh")
    await ask("Ja", "fresh")
    assert not calls and not rt.planner.tasks and not rt.db.jobs, out
