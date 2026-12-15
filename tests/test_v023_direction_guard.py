"""Committed regressions for coincident target and direction mistakes."""

import pytest
from test_v022_unit_dialog import session
from test_v023_dialog import lit


@pytest.mark.parametrize("word", ["anlachen", "auslachen"])
async def test_misspelt_device_cannot_turn_near_word_into_action(installed, word):
    _, _, calls, ask = await lit(installed)
    out = await ask(f"Könntest du das Fernsterlicht {word}?")
    assert "an oder aus" in out and not calls and not session(installed).pending
    await ask("Ja")
    assert not calls and not session(installed).pending


@pytest.mark.parametrize("opening", ["Können Sie", "Könnten Sie", "Würdest du", "Bitte", ""])
@pytest.mark.parametrize("label", ["Fensterlicht", "Fernsterlicht"])
@pytest.mark.parametrize("verb", ["anlachen", "auslachen", "anfachen"])
async def test_other_verbs_are_not_switches(installed, opening, label, verb):
    rt, eid, calls, ask = await lit(installed)
    value = "on" if verb.startswith("aus") else "off"
    rt.hass.states.async_set(eid, value, dict(rt.hass.states.get(eid).attributes))
    suffix = "?" if opening and opening != "Bitte" else ""
    out = await ask(f"{opening} das {label} {verb}{suffix}".strip())
    assert not calls and not session(installed).pending, out
    await ask("Ja")
    assert not calls and not rt.db.jobs and not rt.planner.tasks
    assert not rt.paid.calls and not rt.provider.calls
    await ask(f"Schalte das Fensterlicht {'aus' if value == 'on' else 'ein'}")
    assert len(calls) == 1 and calls[0][:2] == ("turn_off" if value == "on" else "turn_on", eid)


def test_power_infinitive_boundary():
    from custom_components.friday_local.spoken import ENDING, POWER_STEMS, repair

    assert len(POWER_STEMS) == 8
    for verb, prefix in POWER_STEMS.items():
        for i in range(len(prefix)):
            bad = verb[:i] + "x" + verb[i + 1 :]
            assert repair(bad, ENDING) == bad
        assert repair(verb, ENDING) == verb


@pytest.mark.parametrize(
    "line",
    [
        "Würdest du im Saalon das Fensterlicht asnchalten?",
        "Würdest du im Salon das Fernsterlicht asnchalten?",
        "Würdest du im Salon das Fensterlicht anlachen?",
        "Könnten Sie im Salon das Fensterlicht auslachen?",
        "Würdest du im Salon das Fensterlicht nicht asnchalten?",
        "Würdest du im Salon das Fensterlicht asnchalten oder ausschalten?",
    ],
)
async def test_location_never_bypasses_verb_guard(installed, line):
    rt, eid, calls, ask = await lit(installed)
    rt.hass.states.async_set(
        eid, "on" if "auslachen" in line else "off", dict(rt.hass.states.get(eid).attributes)
    )
    out = await ask(line)
    assert not calls and not session(installed).pending, out
    await ask("Ja")
    assert not calls and not rt.planner.tasks and not rt.db.jobs
