"""German turns around a confirmed lamp, through Assist and the real service registry."""

import pytest
from homeassistant.helpers import entity_registry as er
from test_household import create, grant
from test_v014 import lamp
from test_v022_unit_dialog import session
from test_v023_dialog import lit
from test_v023_meaning import server

BRIGHT = [
    "Wie viel Prozent hat sie?",
    "Weißt du, wie hell sie gerade leuchtet?",
    "Wie hell ist sie denn zurzeit?",
    "Kannst du mir mal sagen, wie hell das Fensterlicht ist?",
    "Auf wie viel Prozent steht sie eigentlich?",
    "Wie stark ist sie gedimmt?",
    "Und wie hell?",
    "Und die Helligkeit?",
    "Sag mir bitte mal, wie hell es leuchtet.",
    "Wie hell ist denn das Fensterlicht?",
    "Wie hoch ist ihre Leuchtkraft gerade?",
    "Was zeigt die Helligkeit vom Fensterlicht an?",
    "Und auf wie viel Prozent ist das Fensterlicht gedimmt?",
]
TEMP = [
    "Und wie viel Kelvin hat die denn jetzt?",
    "Wie warm ist die gerade?",
    "Welche Lichtfarbe ist beim Fensterlicht eingestellt?",
    "Kannst du mir sagen, welche Farbtemperatur sie hat?",
    "Wie viel Kelvin sind das gerade?",
    "Wie viel Kelvin sind eingestellt?",
    "Und ihre Farbtemperatur?",
    "Wie warm leuchtet sie eigentlich im Moment?",
    "Auf wie viel Kelvin steht das Fensterlicht gerade?",
    "Wie kalt leuchtet die denn?",
]
BOTH = [
    "Helligkeit und Farbtemperatur?",
    "Wie hell und wie warm leuchtet sie?",
    "Sag mal wie hell und warm das Fensterlicht ist",
    "Kannst du mir Helligkeit und Lichtfarbe vom Fensterlicht nennen?",
    "Welche Farbtemperatur und Helligkeit hat sie gerade?",
    "Wie warm und hell leuchtet das Fensterlicht?",
]


@pytest.mark.parametrize("line", BRIGHT + TEMP + BOTH)
async def test_live_values_then_continue(installed, line):
    rt, eid, calls, ask = await lit(installed)
    request = server(rt)
    answer = await ask(line)
    assert ("80 %" in answer) == (line in BRIGHT + BOTH), answer
    assert ("3860 Kelvin" in answer) == (line in TEMP + BOTH), answer
    assert "Fensterlicht" in answer and "°C" not in answer and not calls and not request.called, answer
    assert not session(installed).pending
    out = await ask("Mach sie bitte wieder aus")
    assert [c[:2] for c in calls] == [("turn_off", eid)] and not request.called, out


@pytest.mark.parametrize(
    "line",
    [
        "Ist sie an?",
        "Leuchtet das Fensterlicht?",
        "Ist das Fensterlicht schon an?",
        "Ist sie immer noch an?",
        "Leuchtet sie denn immer noch?",
        "Weißt du, ob sie gerade an ist?",
    ],
)
async def test_keep_only_same_control_after_state(installed, line):
    rt, eid, calls, ask = await lit(installed)
    response = await ask(line)
    assert not calls and "eingeschaltet" in response, response
    assert session(installed).action == ""
    reply = await ask("Mach sie bitte wieder aus")
    assert [c[:2] for c in calls] == [("turn_off", eid)] and not rt.provider.calls, reply


@pytest.mark.parametrize(
    "line,value",
    [
        ("Mach sie mal nen Ticken heller", 85),
        ("Dimm sie mal ein Stück runter", 75),
        ("Könntest du sie für mich ein klein wenig heller machen?", 85),
        ("Dann mach sie doch bitte etwas kühler", 4025),
        ("Dann bitte noch ein bisschen heller", 85),
        ("Und dann bitte noch etwas wärmer", 3695),
        ("Dimm die noch ein kleines bisschen rauf", 85),
        ("Könntest du sie ein bisschen runterdimmen?", 75),
        ("Kannst du sie für mich noch einen Tick heller machen?", 85),
        ("Würdest du sie mal ein wenig dunkler machen?", 75),
        ("Mach sie mal 'nen Tick dunkler", 75),
        ("Mach sie mal einen Ticken kälter", 4025),
        ("Jetzt ein kleines bisschen dunkler bitte", 75),
        ("Und jetzt ein Stück wärmer, bitte", 3695),
        ("Dimm sie bitte einen Hauch runter", 75),
        ("Die ist mir zu hell, mach sie bitte etwas dunkler", 75),
    ],
)
async def test_natural_changes(installed, line, value):
    rt, eid, calls, ask = await lit(installed)
    answer = await ask(line)
    key = "brightness_pct" if value <= 100 else "color_temp_kelvin"
    assert len(calls) == 1 and calls[0][:2] == ("turn_on", eid) and calls[0][3].get(key) == value, (
        answer,
        calls,
    )
    assert not rt.provider.calls and not rt.planner.tasks


@pytest.mark.parametrize(
    "line",
    [
        "Sie ist mir zu hell",
        "Das Licht blendet mich",
        "Wie macht man sie etwas dunkler?",
        "Und dann vielleicht ein bisschen wärmer",
        "Nicht noch heller machen",
        "Mach sie nciht etwas dunkler",
        "Dimm sie erst später ein Stück runter",
        "Und dann schalt sie aus und mach sie heller",
        "Mach sie etwas dunkler oder heller",
        "„Mach sie mal nen Ticken heller“",
        "Wenn es zu dunkel ist dann bitte ein wenig heller",
        "Ist sie denn ein wenig heller?",
        "Mach sie aus und dann noch etwas heller",
        "Wann wird sie etwas dunkler?",
        "Dimm sie um 2,7 Prozent runter",
        "Mach sie morgen noch etwas wärmer",
        "Ich sagte dann mach sie bitte ein wenig kühler",
        "Wäre es schöner wenn sie etwas heller wäre?",
        "Dimm sie mal ein Stück runter?",
        "Und dann bitte irgendwann ein wenig wärmer",
        "Nicht die, eine andere etwas dunkler",
    ],
)
async def test_no_write_from_description_or_unsafe_request(installed, line):
    rt, _, calls, ask = await lit(installed)
    out = await ask(line)
    await ask("Ja")
    assert not calls and not rt.planner.tasks and not rt.db.jobs, (line, out, calls)


@pytest.mark.parametrize("mode", ["rgb", None, "off", "unknown", "unavailable", "stale", "no_brightness"])
async def test_two_values_independent_evidence(installed, mode):
    rt, eid, calls, ask = await lit(installed)
    state = rt.hass.states.get(eid)
    status = mode if mode in {"off", "unknown", "unavailable"} else "on"
    attrs = dict(state.attributes)
    if mode == "stale":
        attrs["color_temp_kelvin"] = 6000
    elif mode == "no_brightness":
        attrs["brightness"] = None
    else:
        attrs["color_mode"] = mode
    rt.hass.states.async_set(eid, status, attrs)
    result = await ask("Wie hell und wie warm leuchtet sie?")
    assert ("80 %" in result) == (status == "on" and mode != "no_brightness"), result
    assert ("3860 Kelvin" in result) == (mode == "no_brightness"), result
    assert "6000" not in result and "°C" not in result and not calls and not rt.provider.calls


@pytest.mark.parametrize(
    "case", ["other", "topic", "group", "revoke", "identity", "expire", "collision", "changed", "read_only"]
)
async def test_context_is_not_a_grant(installed, case):
    rt, eid, calls, ask = await lamp(installed)
    h, _, user = installed
    second = create(h, "light", "other", "Sie" if case == "collision" else "Leselicht", "Ost", value="on")
    await rt.catalog.rebuild()
    await grant(rt, user.id, [second], "read_only")
    if case == "read_only":
        await ask("Ist das Fensterlicht an?")
    else:
        await ask("Schalte das Fensterlicht ein")
    calls.clear()
    if case == "topic":
        await ask("Was ist 17 plus 12?")
    if case == "group":
        session(installed).ids *= 2
    if case == "revoke":
        await grant(rt, user.id, [eid], "block")
    if case == "identity":
        er.async_get(h).async_update_entity(eid, new_unique_id="replacement")
    if case == "expire":
        session(installed).updated = 0
    if case == "changed":
        await ask("Leuchtet das Leselicht?")
    cid = "new" if case == "other" else "chat14"
    out = await ask("Weißt du, wie hell sie gerade leuchtet?", cid)
    await ask("Und dann bitte noch etwas heller", cid)
    await ask("Ja", cid)
    assert not calls and not rt.planner.tasks, (case, out, calls)
