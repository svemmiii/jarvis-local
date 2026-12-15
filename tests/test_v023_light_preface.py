"""One immediate light order, or a fresh direction after an unbound question."""

import pytest
from test_household import create, grant
from test_v022_unit_dialog import session
from test_v023_framed_light import setup
from test_v023_meaning import ON, selection, server

ASK = "Geh mal hin und mach bitte das Leselicht an."
ORDER = "Hey Friday, geh mal hin und mach das Leselicht jetzt an!"


@pytest.mark.parametrize("domain", ["switch", "light"])
@pytest.mark.parametrize(
    ("text", "target"),
    [
        (ORDER, "on"),
        ("Friday, gehe hin und schalte bitte das Leselicht ein.", "on"),
        ("Geh mal hin und knips das Leselicht für mich an", "on"),
        ("Geh mal hin und mach das Leselicht für mich bitte aus", "off"),
        ("Hallo Friday, geh hin und schalte das Leselicht doch mal aus", "off"),
        ("Friday, geh mal hin und mach das Leselicht mal eben aus", "off"),
    ],
)
async def test_single_imperative(installed, domain, text, target):
    rt, eid, calls, ask = await setup(installed, domain=domain)
    request = server(rt, selection(ON))
    if target == "off":
        rt.hass.states.async_set(eid, "on", dict(rt.hass.states.get(eid).attributes))
    reply = await ask(text)
    assert [row[:2] for row in calls] == [("turn_" + target, eid)], reply
    assert rt.hass.states.is_state(eid, target)
    assert ("eingeschaltet" if target == "on" else "ausgeschaltet") in reply
    await ask("Ja")
    assert len(calls) == 1 and not request.called and not rt.paid.calls
    assert not rt.db.jobs and not rt.planner.tasks


@pytest.mark.parametrize(
    "text",
    [
        ASK,
        "Geh mal hin und mach das Leselicht jetzt an",
        "Okay, geh mal hin und mach das Leselicht jetzt an",
        "Friday, geh mal hin und mach das Leselicht an?",
        "Friday, geh mal hin und mach das Leselicht jetzt nicht an",
        "Hey Friday, geh mal hin und mach das Leselicht nciht an",
        "Geh mal hin und schalte das Leselicht für mich morgen ein",
        "Geh mal hin und schalte das Leselicht für mich ein oder aus",
        "Friday, geh mal hin und mach das Leselicht an und schalte es aus",
        "Friday, geh mal hin und mach das Leselicht an und das Radio aus",
        "Friday, geh zur Tür und mach das Leselicht an",
        "Hey Friday, geh hin und mach das Leselicht und den Flur an",
        "Wenn du kannst geh mal hin und mach das Leselicht für mich an",
        "„Hey Friday, geh mal hin und mach das Leselicht jetzt an!“",
        "Friday, geh mal hin und mach das Leslelicht an",
        "Geh mal hin und knips alle Lichter für mich an",
        "Friday, geh mal hin und mach es an",
        "Geh mal hin und mach das Leselicht für mich au",
        "Geh mal hin und mach das Leselicht für mich nicht aus",
    ],
)
async def test_no_inferred_order(installed, text):
    rt, eid, calls, ask = await setup(installed)
    reply = await ask(text)
    await ask("Ja")
    assert not calls and rt.hass.states.is_state(eid, "off"), reply
    assert not rt.db.jobs and not rt.planner.tasks and not rt.paid.calls


@pytest.mark.parametrize(
    "issue", ["duplicate", "purpose", "group", "block", "read_only", "address", "prefix"]
)
async def test_unsafe_target(installed, issue):
    rt, eid, calls, ask = await setup(
        installed,
        duplicate=issue == "duplicate",
        purpose="decoration" if issue == "purpose" else "lighting",
    )
    if issue in {"block", "read_only"}:
        await grant(rt, installed[2].id, [eid], issue)
    if issue == "group":
        rt.hass.states.async_set(
            eid, "off", dict(rt.hass.states.get(eid).attributes, entity_id=["switch.second"])
        )
    if issue in {"address", "prefix"}:
        create(rt.hass, "light", "second", "Friday" if issue == "address" else "Hin", "Flur")
        await rt.catalog.rebuild()
    first = await ask(ORDER)
    await ask("Ja")
    assert not calls and rt.hass.states.is_state(eid, "off"), first
    assert not rt.planner.tasks and not rt.db.jobs


@pytest.mark.parametrize(
    "after", ["Einschalten", "Ausschalten", "Ja", "Abbrechen", "revoke", "duplicate", "purpose", "group"]
)
async def test_switch_direction(installed, after):
    rt, eid, calls, ask = await setup(installed)
    if after == "Ausschalten":
        rt.hass.states.async_set(eid, "on", dict(rt.hass.states.get(eid).attributes))
    reply = await ask(ASK)
    assert "Leselicht" in reply and "an oder aus" in reply and not calls, reply
    assert not session(installed, "framed").pending
    if after == "revoke":
        await grant(rt, installed[2].id, [eid], "revoke")
    elif after == "duplicate":
        create(rt.hass, "switch", "second", "Leselicht", "Flur")
        await rt.catalog.rebuild()
    elif after == "purpose":
        from custom_components.friday_local import admin

        plan = await admin.prepare(rt, installed[2].id, "selected", "control", [eid], purpose="decoration")
        await admin.apply(rt, installed[2].id, plan["token"])
    elif after == "group":
        rt.hass.states.async_set(
            eid, "off", dict(rt.hass.states.get(eid).attributes, entity_id=["switch.second"])
        )
    out = await ask(after if after in {"Einschalten", "Ausschalten", "Ja", "Abbrechen"} else "Einschalten")
    expected = {"Einschalten": "turn_on", "Ausschalten": "turn_off"}.get(after)
    assert [row[:2] for row in calls] == ([(expected, eid)] if expected else []), out
    assert not rt.db.jobs and not rt.planner.tasks and not rt.paid.calls


@pytest.mark.parametrize("change", ["purpose", "duplicate", "block", "group", "session", "stable"])
@pytest.mark.parametrize("line", [ORDER, "Leselicht an, bitte", "Einschalten"])
async def test_last_check_at_hardware_slot(installed, change, line):
    """Edit the environment only after parsing, just before the HA service."""
    from unittest.mock import patch

    from custom_components.friday_local import admin

    rt, eid, calls, ask = await setup(installed)
    owner = installed[2].id
    visited = []

    class Gate:
        async def __aenter__(self):
            visited.append(True)
            if change == "purpose":
                plan = await admin.prepare(rt, owner, "selected", "control", [eid], purpose="decoration")
                await admin.apply(rt, owner, plan["token"])
            elif change == "duplicate":
                create(rt.hass, "light", "second", "Leselicht", "Arbeitszimmer")
                await rt.catalog.rebuild()
            elif change == "block":
                await grant(rt, owner, [eid], "block")
            elif change == "group":
                rt.hass.states.async_set(
                    eid, "off", dict(rt.hass.states.get(eid).attributes, entity_id=["switch.second"])
                )
            elif change == "session":
                session(installed, "framed").invalidated = True

        async def __aexit__(self, *args):
            pass

    if line == "Einschalten":
        assert "an oder aus" in await ask(ASK)
        assert not calls
    with patch.object(rt, "hardware_slots", Gate()):
        response = await ask(line)
    assert visited == [True], response
    expected = [("turn_on", eid)] if change == "stable" else []
    assert [row[:2] for row in calls] == expected, response
    assert rt.hass.states.is_state(eid, "on" if expected else "off")
    assert not rt.paid.calls and not rt.db.jobs and not rt.planner.tasks


@pytest.mark.parametrize(
    "reply", ["Wie hell ist es?", "Wie viel Kelvin hat es?", "Ist es an?", "Wie viel Prozent hat es noch?"]
)
async def test_lighting_switch_has_no_light_level(installed, reply):
    rt, eid, calls, ask = await setup(installed)
    request = server(rt, selection(ON))
    assert "an oder aus" in await ask(ASK)
    out = await ask(reply)
    assert "Kelvin" not in out and "%" not in out and not calls, out
    if reply == "Ist es an?":
        assert "ausgeschaltet" in out
    await ask("Ja")
    assert not calls and not request.called and rt.hass.states.is_state(eid, "off")
