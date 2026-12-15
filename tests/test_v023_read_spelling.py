"""R23-02/03/08. Repair one read expression, never a target or a command."""

import unicodedata

import pytest
from test_household import create, grant
from test_v022_unit_dialog import session
from test_v023_dialog import lit
from test_v023_meaning import server

from custom_components.friday_local import live_questions
from custom_components.friday_local.intents import clean

BRIGHT = "Welche Helöligkeit hat das Fensterlicht gersde?"
COLOR = "Welche Farbtemüeratur hat das Fensterlicht ajtuell?"
STATE = "Ist das Fensterlicht der zeit eingescjhaltet?"
PAIR = "Welche Helligkeüt und Farbtemperätur hat das Fensterlicht?"


@pytest.mark.parametrize("form", ["NFC", "NFD"])
@pytest.mark.parametrize(
    "line,required",
    [
        (BRIGHT, ("40 %",)),
        (COLOR, ("3190 Kelvin",)),
        (STATE, ("eingeschaltet",)),
        (PAIR, ("40 %", "3190 Kelvin")),
        ("Welche Helligkeitsstüfe hat das Fensterlicht gerade?", ("40 %",)),
        ("Wie ist die Lichtfärbe vom Fensterlicht?", ("3190 Kelvin",)),
        ("Welche Leuchtkröft hat das Fensterlicht aktuell?", ("40 %",)),
        ("Und wie warm leuchtet das Fensterlicht derzeüt?", ("3190 Kelvin",)),
        ("Ist das Fensterlicht mom entan ausgeschältet?", ("eingeschaltet",)),
        ("Sag mal, ob das Fensterlicht noch angeschaöltet ist.", ("eingeschaltet",)),
    ],
)
async def test_local_read_after_manual_change(installed, form, line, required):
    rt, eid, calls, ask = await lit(installed)
    request = server(rt)
    rt.hass.states.async_set(
        eid, "on", dict(rt.hass.states.get(eid).attributes, brightness=102, color_temp_kelvin=3190)
    )
    out = await ask(unicodedata.normalize(form, line))
    assert "Fensterlicht" in out and all(value in out for value in required), out
    assert "3860" not in out and "80 %" not in out
    assert not session(installed).pending and "direction_target" not in session(installed).refs
    assert not request.called and not rt.paid.answer.called
    await ask("Ja")
    assert not calls and not rt.db.jobs and not rt.planner.tasks


@pytest.mark.parametrize("line", [COLOR, PAIR])
@pytest.mark.parametrize("mode", ["rgb", "unknown", None])
async def test_never_infer_kelvin_from_spelling(installed, mode, line):
    rt, eid, calls, ask = await lit(installed)
    attrs = dict(rt.hass.states.get(eid).attributes, color_mode=mode)
    if mode is None:
        attrs.pop("color_mode")
    rt.hass.states.async_set(eid, "on", attrs)
    result = await ask(line)
    assert "3860" not in result, result
    assert not calls and not rt.provider.calls and not rt.paid.calls


@pytest.mark.parametrize("line", [BRIGHT, COLOR, STATE, PAIR])
@pytest.mark.parametrize("change", ["blocked", "duplicate", "unavailable"])
async def test_no_fallback_to_stale_or_other_device(installed, line, change):
    rt, eid, calls, ask = await lit(installed)
    if change == "blocked":
        await grant(rt, installed[2].id, [eid], "block")
    elif change == "duplicate":
        other = create(
            rt.hass, "light", "other", "Fensterlicht", "Küche", value="on", attrs={"brightness": 255}
        )
        await rt.catalog.rebuild()
        await grant(rt, installed[2].id, [other], "block")
    else:
        rt.hass.states.async_set(eid, "unavailable", dict(rt.hass.states.get(eid).attributes))
    result = await ask(line)
    assert all(
        value not in result
        for value in ("3860", "80 %", "100 %", "meldet eingeschaltet", "meldet ausgeschaltet")
    ), result
    await ask("Ja")
    assert not calls and not rt.planner.tasks and not rt.db.jobs


@pytest.mark.parametrize(
    "line",
    [
        "Welche Helöligkeit hat das Fensetrlicht?",
        "Welche Helöligkeit hat das Fensterlicht nicht?",
        "Welche Helöligkeit hatte das Fensterlicht gestern?",
        "Welche Helöligkeit hat das Fensterlicht morgen?",
        "Welche Farbtemüeratur hat das Fensterlicht bei 4000 Kelvin?",
        "Welche Helöligkeit hat das Fensterlicht und mach es an.",
        "Welche Helöligkeit hat das Fensterlicht und schalte es aus.",
        "Was passiert, wenn ich das Fensterlicht eingescjhaltet lasse?",
        "Ich sagte, welche Helöligkeit hat das Fensterlicht?",
        "„Welche Helöligkeit hat das Fensterlicht?“",
        "Schalte das Fensterlicht nciht auf 40 Prözent.",
        "Bitte das Fensterlicht nicht auf 3190 Kölvin stellen.",
        "Schalte das Fensterlicht eingescjhaltet?",
        "Wie hell ist das Fensterlicht und wie warm ist es im Bad?",
    ],
)
async def test_repairs_cannot_authorize_commands(installed, line):
    rt, _, calls, ask = await lit(installed)
    assert live_questions.lamp_properties(line, clean(line), rt.catalog, focused=True) is None
    assert live_questions.named_light(rt, None, line, clean(line)) is None
    out = await ask(line)
    await ask("Ja")
    assert not calls and not rt.db.jobs and not rt.planner.tasks and not rt.paid.calls, out


@pytest.mark.parametrize("word", ["Helöligkeit", "Helligkeit", "Fensterlicht Gerade", "Friday"])
def test_name_collision_does_not_use_repaired_property(word):
    from types import SimpleNamespace

    from custom_components.friday_local.model import words

    cat = SimpleNamespace(exact_names={"fensterlicht": {"light.a"}, words(word): {"light.b"}})
    raw = "Friday, welche Helöligkeit hat das Fensterlicht gerade?"
    assert live_questions.lamp_properties(raw, clean(raw), cat, focused=False) is None


@pytest.mark.parametrize("phrase", ["Helöligkeit", "Farbtemüeratur", "Helligkeitsstüfe", "Dimmstüfe"])
async def test_property_followup_requires_context(installed, phrase):
    rt, _, calls, ask = await lit(installed)
    line = f"Welche {phrase} hat sie jetzt?"
    missing = await ask(line, "another")
    assert "80 %" not in missing and "3860" not in missing
    result = await ask(line)
    assert (
        "Fensterlicht" in result and ("3860 Kelvin" if phrase == "Farbtemüeratur" else "80 %") in result
    ), result
    assert not calls and not rt.paid.calls
