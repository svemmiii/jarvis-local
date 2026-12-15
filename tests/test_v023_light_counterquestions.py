"""R23-01/02/03/08. A counterquestion can never authorize a light action."""

import json

import pytest
from homeassistant.helpers import entity_registry as er
from test_household import grant
from test_v022_unit_dialog import session
from test_v023_dialog import lit
from test_v023_meaning import BASE, ON, selection, server

START = "Machste das Fensterlicht doch mal aus?"
POWER = dict(BASE, target_refs=["previous"])
LEVEL = dict(POWER, operation="level", metric="brightness")
COLOR = dict(LEVEL, metric="kelvin")
INDIRECT = "Verrätst du mir mal, mit welcher Leuchtkraft sie strahlt?"


async def waiting(installed):
    rt, eid, calls, ask = await lit(installed)
    assert "an oder aus" in await ask(START)
    assert "direction_target" in session(installed).refs
    assert not calls and not session(installed).pending
    return rt, eid, calls, ask


async def no_write(installed, rt, calls, ask):
    assert "direction_target" not in session(installed).refs
    assert not session(installed).pending
    await ask("Ja")
    assert not calls and not rt.planner.tasks and not rt.db.jobs
    assert not rt.paid.calls and not rt.journal.data["receipts"]


@pytest.mark.parametrize(
    "line",
    [
        "Leuchtet die noch?",
        "Ist die eigentlich gerade an?",
        "Brennt es gerade?",
        "Macht die gerade Licht?",
        "Kannst du mal schauen, ob die an ist?",
        "Ist sie im Moment eingeschaltet?",
        "Weißt du, ob sie gerade leuchtet?",
        "Ist die gerade eingeschaltet oder ausgeschaltet?",
        "Leuchtet die eigenlich noch?",
        "Verrätst du mir den momentanen Zustand von ihr?",
        "Leuchtet sie jetzt oder ist die aus?",
    ],
)
@pytest.mark.parametrize("state", ["on", "off"])
async def test_live_state(installed, line, state):
    rt, eid, calls, ask = await waiting(installed)
    req = server(rt)
    rt.hass.states.async_set(eid, state, dict(rt.hass.states.get(eid).attributes))
    answer = await ask(line)
    assert "Fensterlicht" in answer and ("eingeschaltet" if state == "on" else "ausgeschaltet") in answer, (
        answer
    )
    assert not req.called and not rt.paid.answer.called
    await no_write(installed, rt, calls, ask)


@pytest.mark.parametrize(
    "line,required",
    [
        ("Wie hel ist sie grade?", ["80 %"]),
        ("Und wie hell is die jezt?", ["80 %"]),
        ("Und die Farbtempratur?", ["3860 Kelvin"]),
        ("Wie schauts mit der Farbtemperatur aus?", ["3860 Kelvin"]),
        ("Auf wieviel Prozent läuft die grade?", ["80 %"]),
        ("Mich würde interessieren, wie hell die gerade leuchtet.", ["80 %"]),
        ("Welche Helligkeit hat sie und wie warm leuchtet sie?", ["80 %", "3860 Kelvin"]),
        ("Wie hell leuchtet sie und wie viel Kelvin hat sie?", ["80 %", "3860 Kelvin"]),
    ],
)
@pytest.mark.parametrize("direction", [True, False])
async def test_imperfect_property(installed, direction, line, required):
    rt, _, calls, ask = await (waiting(installed) if direction else lit(installed))
    req = server(rt)
    answer = await ask(line)
    assert "Fensterlicht" in answer and all(value in answer for value in required), answer
    assert not req.called and not rt.paid.answer.called
    await no_write(installed, rt, calls, ask)


@pytest.mark.parametrize(
    "line,doc,expected",
    [
        (INDIRECT, LEVEL, "80 %"),
        ("Verrätst du mir, ob sie überhaupt leuchtet?", POWER, "eingeschaltet"),
        ("Ich wüsste gern, ob sie jetzt Licht abgibt.", POWER, "eingeschaltet"),
        ("Kannst du kurz nachgucken, mit wie viel Kelvin sie strahlt?", COLOR, "3860 Kelvin"),
        ("Ich wüsste gerne, wie hell sie leuchtet.", LEVEL, "80 %"),
    ],
)
async def test_only_read(installed, line, doc, expected):
    rt, eid, calls, ask = await waiting(installed)
    req = server(rt, selection(doc))
    response = await ask(line)
    assert "Fensterlicht" in response and expected in response, response
    assert req.await_count == 1 and not rt.paid.answer.called
    body = req.await_args.args[3]
    payload = json.loads(body["messages"][-1]["content"])
    assert payload == {
        "utterance": line,
        "targets": {"previous": ["light"]},
        "allowed": {"read": ["state", "level"], "clarify": ["ask"]},
    }
    assert not any(t in str(body) for t in (eid, "Fensterlicht", "Salon", installed[2].id, "3860", "204"))
    assert "tools" not in body
    trace = rt.traces[-1][1]
    assert (
        trace["model_roles"] == ["interpreter"] and trace["interpreter_valid"] and trace["model_calls"] == 1
    )
    assert line not in str(trace) and "Fensterlicht" not in str(trace)
    await no_write(installed, rt, calls, ask)
    assert req.await_count == 1


@pytest.mark.parametrize(
    "doc",
    [
        ON,
        dict(ON, target_refs=["previous"]),
        dict(LEVEL, target_refs=["e1"]),
        COLOR,
        POWER,
        dict(LEVEL, target_refs=[]),
        dict(LEVEL, target_refs=["light.demo_west"]),
        dict(LEVEL, negation_scope="target"),
        dict(LEVEL, value=82),
        dict(LEVEL, service="light.turn_off"),
        dict(LEVEL, metric="volume"),
        dict(LEVEL, operation="step"),
        dict(LEVEL, target_description="Leuchtkraft"),
        dict(LEVEL, target_refs=["previous", "previous"]),
        {"intent": "read", "operation": "state", "target_description": "sie", "negation_scope": "none"},
        {"intent": "clarify", "operation": "ask", "negation_scope": "none"},
    ],
)
async def test_bad_or_unclear(installed, doc):
    rt, _, calls, ask = await waiting(installed)
    req = server(rt, selection(doc))
    answer = await ask(INDIRECT)
    assert "Helligkeit" in answer and "80 %" not in answer and "3860" not in answer, answer
    assert req.await_count == 1 and not rt.paid.answer.called
    await no_write(installed, rt, calls, ask)


@pytest.mark.parametrize("change", ["revoke", "identity", "live", "invalid", "plan", "provider"])
async def test_changed_while_interpreting(installed, change):
    rt, eid, calls, ask = await waiting(installed)
    req = server(rt)

    async def delayed(*args):
        if change == "revoke":
            await grant(rt, installed[2].id, [eid], "block")
        elif change == "identity":
            er.async_get(rt.hass).async_update_entity(eid, new_unique_id="new_after_question")
            await rt.catalog.rebuild()
        elif change == "invalid":
            session(installed).invalidated = True
        elif change == "plan":
            rt.planner.tasks["test"] = {"entity": eid}
        elif change == "provider":
            rt.settings.update(local_model="other")
        else:
            rt.hass.states.async_set(eid, "on", dict(rt.hass.states.get(eid).attributes, brightness=102))
        return selection(LEVEL)

    req.side_effect = delayed
    try:
        answer = await ask(INDIRECT)
        assert req.await_count == 1 and not rt.paid.answer.called
        assert "80 %" not in answer
        assert ("40 %" in answer) == (change == "live"), answer
        assert not calls
    finally:
        rt.planner.tasks.pop("test", None)
    await no_write(installed, rt, calls, ask)


@pytest.mark.parametrize(
    "line", ["Wieviel Prozent hat sie denn noch?", "Wie viel Prozent hat die?", INDIRECT]
)
async def test_no_prose_fallback(installed, line):
    rt, _, calls, ask = await waiting(installed)
    req = server(rt)
    if line == INDIRECT:
        rt.settings.update(local_url="")
    answer = await ask(line)
    assert "Helligkeit" in answer and "80 %" not in answer and "3860" not in answer, answer
    assert not req.called and not rt.paid.answer.called
    await no_write(installed, rt, calls, ask)


@pytest.mark.parametrize(
    "line",
    [
        "Wie warm ist es gerade?",
        "Wie hell ist es gerade im Garten?",
        "Wie hell sind die beiden?",
        "Wie hell leuchtet sie und wie warm ist es?",
        "Mich würde interessieren wie hell sie in der Küche ist",
        "Wie hell war sie gestern?",
        "Nicht ausschalten",
        "Lösch sie nicht",
        "Welche Helligkeit hat der Fernseher?",
        "Wie viel Kelvin hatte sie gestern?",
    ],
)
async def test_outside_light(installed, line):
    rt, _, calls, ask = await waiting(installed)
    rt.settings.update(local_url="", paid_model="")
    answer = await ask(line)
    assert "Fensterlicht" not in answer and "3860" not in answer and "80 %" not in answer, answer
    await ask("Ja")
    assert not calls and not rt.planner.tasks and not rt.paid.calls
