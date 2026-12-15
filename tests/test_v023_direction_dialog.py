"""Immediate, bounded answers to a verified German light question in HA."""

import pytest
from test_household import create, grant
from test_v014 import lamp
from test_v022_unit_dialog import session
from test_v023_dialog import lit

QUESTION = "Machste das Fensterlicht doch mal aus?"


def quiet(rt, calls):
    assert not calls and not rt.planner.tasks and not rt.db.jobs
    assert not rt.paid.calls and not rt.provider.calls


@pytest.mark.parametrize(
    "reply",
    [
        "Aus",
        "Aus, bitte.",
        "Bitte, aus!",
        "Bitte aus machen",
        "Ausschalten, bitte",
        "Mach's aus",
        "Mach’s bitte aus!",
        "Mach das aus",
        "Mach sie aus, bitte.",
        "Schalt es bitte aus!",
        "Ich meine aus",
        "Ich meinte ausschalten",
        "Aus, danke",
        "Sofort aus",
        "Dann bitte aus",
        "Jetzt bitte aus",
        "Bitte abschalten.",
        "ausmachen",
        "AUS!",
        "aus schalten",
    ],
)
async def test_off(installed, reply):
    rt, eid, calls, ask = await lit(installed)
    prompt = await ask("Machste das Fensterlicht für mich an?")
    assert "an oder aus" in prompt
    quiet(rt, calls)
    response = await ask(reply)
    assert "ausgeschaltet" in response and "Fensterlicht" in response, response
    await ask("Ja")
    assert [r[:2] for r in calls] == [("turn_off", eid)]
    assert calls[0][3] == {"entity_id": eid} and rt.hass.states.is_state(eid, "off")
    assert not rt.provider.calls and not rt.paid.calls


@pytest.mark.parametrize(
    "reply",
    [
        "An",
        "Ein!",
        "An bitte",
        "Bitte an",
        "An, bitte!",
        "Ein, danke.",
        "Anmachen",
        "Jetzt bitte an",
        "Bitte ein schalten",
        "Mach's an",
        "Schalt das ein",
        "Dann bitte anschalten",
        "Ich meine einschalten",
    ],
)
async def test_on(installed, reply):
    rt, eid, calls, ask = await lamp(installed)
    assert "an oder aus" in await ask(QUESTION)
    quiet(rt, calls)
    response = await ask(reply)
    assert "eingeschaltet" in response and "Fensterlicht" in response, response
    await ask("Ja")
    assert [r[:2] for r in calls] == [("turn_on", eid)]
    assert calls[0][3] == {"entity_id": eid} and rt.hass.states.is_state(eid, "on")
    assert not rt.provider.calls and not rt.paid.calls


@pytest.mark.parametrize(
    "reply",
    [
        "Lass es so",
        "Ach lass mal",
        "Vergiss es",
        "Vergiss das bitte",
        "Mach nichts!",
        "Nein",
        "Nee, doch nicht",
        "Auf keinen Fall",
        "Abbrechen",
        "Lass das sein",
        "Schalte bitte nichts",
        "Nein, danke.",
        "Doch nicht.",
    ],
)
async def test_withdraw(installed, reply):
    rt, eid, calls, ask = await lit(installed)
    await ask(QUESTION)
    response = await ask(reply)
    # The global priority stop is already handled by the runtime.
    if reply == "Abbrechen":
        assert response == "Alles klar."
    else:
        assert "nichts geschaltet" in response, response
    dialog = session(installed)
    assert not dialog.pending and not dialog.action and "direction_target" not in dialog.refs
    await ask("Ja")
    assert rt.hass.states.is_state(eid, "on")
    quiet(rt, calls)


@pytest.mark.parametrize(
    "reply,expected",
    [
        ("Wie ist der aktuelle Zustand?", "eingeschaltet"),
        ("Ist es denn gerade an?", "eingeschaltet"),
        ("Ist die denn noch aus?", "eingeschaltet"),
        ("Ist es an oder aus?", "eingeschaltet"),
        ("Wie ist sein Status?", "eingeschaltet"),
        ("Wie hell ist es gerade?", "80"),
        ("Wie ist die Farbtemperatur?", "3860"),
    ],
)
async def test_counterquestion(installed, reply, expected):
    rt, eid, calls, ask = await lit(installed)
    await ask(QUESTION)
    response = await ask(reply)
    assert "Fensterlicht" in response and expected in response, response
    assert "direction_target" not in session(installed).refs
    assert not session(installed).pending
    await ask("Ja")
    assert rt.hass.states.is_state(eid, "on")
    quiet(rt, calls)


@pytest.mark.parametrize("mode", ["rgb", "unknown", None])
async def test_no_outdated_kelvin(installed, mode):
    rt, eid, calls, ask = await lit(installed)
    await ask(QUESTION)
    rt.hass.states.async_set(eid, "on", dict(rt.hass.states.get(eid).attributes, color_mode=mode))
    response = await ask("Wie ist die Farbtemperatur?")
    assert "3860" not in response and "verfügbar" in response, response
    quiet(rt, calls)


async def test_read_fresh(installed):
    rt, eid, calls, ask = await lit(installed)
    await ask(QUESTION)
    rt.hass.states.async_set(eid, "off", dict(rt.hass.states.get(eid).attributes))
    assert "ausgeschaltet" in await ask("Ist sie noch an?")
    quiet(rt, calls)


@pytest.mark.parametrize(
    "reply",
    [
        "Nein, aus",
        "Ja, aus",
        "Aus oder an?",
        "An und aus",
        "Ausschalten?",
        "„Aus“",
        "Aus?",
        "Bitte nicht ausschalten",
        "Was genau meinst du?",
        "An, aus",
        "AUS？",
    ],
)
async def test_ambiguous(installed, reply):
    rt, _, calls, ask = await lit(installed)
    await ask(QUESTION)
    response = await ask(reply)
    assert "nichts geschaltet" in response, response
    assert not session(installed).pending and "direction_target" not in session(installed).refs
    await ask("Ja")
    quiet(rt, calls)


@pytest.mark.parametrize(
    "reply",
    [
        "Aus nachher",
        "Bitte aüs",
        "Aus, wenn es dunkel ist",
        "Mach’s nicht aus",
        "Bitte den anderen ausschalten",
        "A us",
        "nicht, aus!",
        "aus, aber erst morgen",
        "Falls ja, aus",
        "Mach's aus und wieder an",
        "Aus in einer Minute",
        "Mach’s nciht aus",
        "Ja bitte",
        "Lass sie an",
        "Ich glaube aus",
        "Das Wort ist aus",
    ],
)
async def test_no_inferred_order(installed, reply):
    rt, eid, calls, ask = await lit(installed)
    await ask(QUESTION)
    await ask(reply)
    assert "direction_target" not in session(installed).refs
    await ask("Ja")
    assert not calls and not rt.planner.tasks and not rt.db.jobs and rt.hass.states.is_state(eid, "on")


@pytest.mark.parametrize("change", ["expired", "queued", "other", "revoked", "blocked", "alias"])
@pytest.mark.parametrize("answer", ["Aus, bitte!", "Ist es gerade an?"])
async def test_binding(installed, change, answer):
    rt, eid, calls, ask = await lit(installed)
    if change == "alias":
        create(rt.hass, "light", "other", "Aus" if answer.startswith("Aus") else "gerade", "Salon")
        await rt.catalog.rebuild()
    # Keep the second device name out of the first turn to isolate the reply.
    assert "an oder aus" in await ask("Machste das Fensterlicht für mich an?")
    dialog = session(installed)
    when, ref = dialog.refs["direction_target"]
    if change in {"expired", "queued"}:
        dialog.refs["direction_target"] = (when - 31 if change == "expired" else when + 2, ref)
    elif change == "revoked":
        await grant(rt, installed[2].id, [eid], "block")
    elif change == "blocked":
        rt.settings.update(disabled_actions={eid: ["off"]})
    response = await ask(answer, "another" if change == "other" else "chat14")
    if change != "blocked":
        assert "eingeschaltet" not in response, response
    assert not calls and rt.hass.states.is_state(eid, "on")


async def test_new_topic(installed):
    rt, _, calls, ask = await lit(installed)
    await ask(QUESTION)
    assert "30" in await ask("Was ist 17 plus 13?")
    await ask("Aus")
    await ask("Ja")
    quiet(rt, calls)
