"""German surface repairs around a unique light. Assertions inspect actual HA calls."""

import pytest
from test_household import create, grant
from test_v023_dialog import lit


@pytest.mark.parametrize(
    "line,service",
    [
        ("Friday, Mah das Fensterlicht mal eben an", "turn_on"),
        ("Mch das Fensterlicht für mich aus", "turn_off"),
        ("Okay, Schalte das Fensterlicht doch jettzt aus", "turn_off"),
        ("Hey Friday, Mach das Fensterlicht bit te jettz an", "turn_on"),
        ("Kannts du das Fensterlicht mal eben ausmachn?", "turn_off"),
        ("Friday, Kansnt du das Fensterlicht für mich aus machen?", "turn_off"),
        ("Könntest du das Fensterlicht biitte jetzt anmachen?", "turn_on"),
        ("Könnetst du das Fensterlicht für mich bitte anmchen?", "turn_on"),
        ("Hey Friday, Kannst du das Fensterlicht nun botte ausmahcen?", "turn_off"),
        ("Friday, Könntest du das Fensterlicht j etzt anmaxhen?", "turn_on"),
        ("Okay, Kannst du das Fensterlicht doch b itte einschalten?", "turn_on"),
        ("Schallte das Fensterlicht für mich bit te ein", "turn_on"),
        ("Friday, Schalte das Fensterlicht bitte jet zt aus", "turn_off"),
        ("Okay, Könntest du das Fensterlicht bitte jettz einschalt en?", "turn_on"),
        ("Maach das Fensterlicht jwetzt an", "turn_on"),
        ("Hey Friday, Shcalte das Fensterlicht jertzt aus", "turn_off"),
        ("Könntedst du das Fensterlicht für mich ausschlten?", "turn_off"),
        ("Friday, Kannast du das Fensterlicht für mich einscjalten?", "turn_on"),
        ("K annst du das Fensterlicht jetut einschalten?", "turn_on"),
        ("Friday, Kanst du das Fensterlicht mal eben einschalteen?", "turn_on"),
        ("Hey Friday, Schalt sie bitte aus", "turn_off"),
        ("Hallo Friday, schalte es aus", "turn_off"),
        ("Okay, mach sie aus", "turn_off"),
    ],
)
async def test_single_lamp_order(installed, line, service):
    rt, eid, calls, ask = await lit(installed)
    if service == "turn_on":
        rt.hass.states.async_set(eid, "off", dict(rt.hass.states.get(eid).attributes))
    out = await ask(line)
    assert len(calls) == 1 and calls[0][:2] == (service, eid), (line, out, calls)
    assert not rt.paid.calls and not rt.provider.calls and not rt.planner.tasks


@pytest.mark.parametrize(
    "line",
    [
        "Friday, Mch das Fensterlicht nciht aus",
        "Schalte das Fensterlicht jettzt nich aus",
        "Kannst du das Fensterlicht doch biitte niht ausschalten?",
        "Okay, Mah das Fensterlicht nicht an",
        "Mah das Fensterlicht nie an",
        "Mach das Fensterlicht jettzt aus oder an",
        "Wieso schaltest du das Fensterlicht jettzt aus?",
        "Ich sagte, mach das Fensterlicht jettzt aus",
        "„Schalte das Fensterlicht jettzt aus“",
        "Schalte das Fensterlicht jettzt aus?",
        "Schalte das Fensterlicht jettzt nur an",
        "Mah das Fensterlicht morgen an",
        "Mach das Fensterlicht jettzt im Bad aus",
        "Mah das Fensterlicht und den Flur an",
        "Schalte das Fensterlicht jettzt an wenn ich komme",
        "Mah die Fensterlichter mal eben an",
        "Mch das Fensetrlicht jettzt aus",
        "Kannst du das Fensterlicht doch bitte asmachen?",
        "Könntest du das Fensterlicht doch bitte amachen?",
        "Kannst du das Fensterlicht jettzt asschalten?",
        "Kannst du das Fensterlicht jettzt abmachen?",
        "Kannst du das Fensterlicht jettzt anlachen?",
        "Mach das Fensterlicht jettzt au",
        "Macht das Fensterlicht jettzt an?",
        "Mch sie jettzt an",
        "Mach sie mal eben nicht einen Tick dunkler",
        "Dimm sie mal eben einen Hauch runter?",
        "Mach mal eben das ganze Haus dunkler",
        "Mch das Fensterlicht jettzt an und dann wieder aus",
    ],
)
async def test_no_inferred_direction_or_target(installed, line):
    rt, _, calls, ask = await lit(installed)
    out = await ask(line)
    await ask("Ja")
    assert not calls and not rt.planner.tasks and not rt.db.jobs and not rt.paid.calls, (line, out, calls)


@pytest.mark.parametrize("mode", ["blocked", "duplicate", "suffix", "other_chat", "literal_address"])
async def test_lost_or_ambiguous_light(installed, mode):
    rt, eid, calls, ask = await lit(installed)
    if mode == "blocked":
        await grant(rt, installed[2].id, [eid], "block")
    elif mode != "other_chat":
        label = {
            "suffix": "Fensterlicht Jettzt",
            "duplicate": "Fensterlicht",
            "literal_address": "Hey Friday",
        }[mode]
        other = create(rt.hass, "light", "other", label, "Bad")
        await rt.catalog.rebuild()
        await grant(rt, installed[2].id, [other], "control" if mode == "literal_address" else "block")
    if mode in {"literal_address", "other_chat"}:
        out = await ask("Hey Friday, Schalt sie bitte aus", "other")
        await ask("Ja", "other")
    else:
        out = await ask("Friday, Schallte das Fensterlicht jettzt aus")
        await ask("Ja")
    assert not calls, (mode, out, calls)


@pytest.mark.parametrize(
    "line",
    [
        "Dimm sie mal eben einen Hauch runter",
        "Hey Friday, Mach sie mal eben einen Tick dunkler",
        "Stell sie mal eben ein kleines Stück dunkler",
    ],
)
async def test_brief_followup(installed, line):
    rt, eid, calls, ask = await lit(installed)
    out = await ask(line)
    assert len(calls) == 1 and calls[0][:2] == ("turn_on", eid), out
    assert calls[0][3]["brightness_pct"] == 75 and not rt.provider.calls


@pytest.mark.parametrize(
    "line",
    [
        "Hey Friday, Beennt das Fensterlicht aktueell?",
        "Friday, Bennt das Fensterlicht gerade?",
        "Bernnt das Fensterlicht dwnn?",
        "Okay, Btrennt das Fensterlicht derzeit?",
        "Ist das Fensterlicht deenn ein geschaltet?",
        "Ist das Fensterlicht der zeit an?",
        "Welche Hell igkeit hat das Fensterlicht jetzt?",
    ],
)
async def test_imperfect_state_question(installed, line):
    rt, _, calls, ask = await lit(installed)
    out = await ask(line)
    assert "Fensterlicht" in out and ("80 %" if "Hell" in line else "eingeschaltet") in out, out
    assert not calls and not rt.provider.calls
