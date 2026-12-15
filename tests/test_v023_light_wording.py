"""Light dialogue. Verify effective HA target, no stale reading and no side effects on ambiguity."""

import pytest
from test_household import create, grant
from test_v022_unit_dialog import session
from test_v023_dialog import lit


@pytest.mark.parametrize(
    "line, expected",
    [
        ("Wie sieht’s denn momentan mit ihrer Helligkeit aus?", "80 %"),
        ("Wie sieht's mit der Helligkeit vom Fensterlicht aus?", "80 %"),
        ("Wie sieht es gerade mit seiner Leuchtkraft aus?", "80 %"),
        ("Und auf welcher Helligkeitsstufe ist sie jetzt?", "80 %"),
        ("Auf welcher Dimmstufe steht das Fensterlicht?", "80 %"),
        ("Auf welcher Stufe ist ihre Helligkeit momentan?", "80 %"),
        ("Was hat sie momentan für eine Farbtemperatur?", "3860 Kelvin"),
        ("Was hat das Fensterlicht für eine Lichtfarbe?", "3860 Kelvin"),
        ("Wie sieht es denn mit ihrer Farbtemperatur aus?", "3860 Kelvin"),
        ("Was hat sie derzeit für eine Helligkeitsstufe?", "80 %"),
        ("Auf welcher Helligkeitsstufe leuchtet sie gerade?", "80 %"),
        ("Wie sieht es mit ihrer Helligkeit und Farbtemperatur aus?", "80 %"),
        ("Und wie sieht’s mit ihrer Lichtfarbe und Helligkeit aus?", "3860 Kelvin"),
    ],
)
async def test_live_property(installed, line, expected):
    rt, eid, calls, ask = await lit(installed)
    out = await ask(line)
    assert "Fensterlicht" in out and expected in out, out
    if " und " in line:
        assert "80 %" in out and "3860 Kelvin" in out, out
    assert not calls and not rt.provider.calls and not rt.paid.calls
    assert session(installed).ids[0][0] == eid and not session(installed).action


@pytest.mark.parametrize(
    "line,expected",
    [
        ("Dimm sie jetzt bitte einen Hauch runter", 75),
        ("Bitte noch ein Stückchen heller", 85),
        ("Mach das Ganze bitte einen Tick dunkler", 75),
        ("Dimme sie jetzt mal ein kleines Stück runter", 75),
        ("Stell sie nun ein kleines Stückchen heller", 85),
        ("Dimm das Ganze jetzt bitte einen Hauch rauf", 85),
        ("Mach sie doch jetzt bitte noch ein Stückchen dunkler", 75),
        ("Würdest du sie jetzt noch ein Stückchen heller stellen?", 85),
        ("Mach es jetzt mal einen Tick dunkler", 75),
        ("Bitte noch ein Stückchen dunkler", 75),
    ],
)
async def test_steps(installed, line, expected):
    rt, eid, calls, ask = await lit(installed)
    out = await ask(line)
    assert len(calls) == 1 and calls[0][:2] == ("turn_on", eid), out
    assert calls[0][3]["brightness_pct"] == expected and "color_temp_kelvin" not in calls[0][3]
    assert not rt.provider.calls and not rt.paid.calls and not rt.db.jobs and not rt.planner.tasks


@pytest.mark.parametrize(
    "line",
    [
        "Mach das Ganze bitte nicht einen Tick dunkler",
        "Mach das Ganze in der Küche bitte einen Tick dunkler",
        "Mach das ganze Haus bitte einen Tick dunkler",
        "Mach alle jetzt einen Hauch dunkler",
        "Mach sie vielleicht jetzt ein kleines Stückchen heller",
        "Bitte nicht noch ein Stückchen heller",
        "Bitte nciht noch ein Stückchen heller",
        "Bitte noch ein Stückchen heller oder dunkler",
        "Bitte morgen noch ein Stückchen heller",
        "Bitte noch ein Stückchen heller und dann aus",
        "Dimm sie jetzt bitte einen Hauch runter?",
        "„Dimm sie jetzt bitte einen Hauch runter“",
        "Ich sagte, dimm sie jetzt einen Hauch runter",
        "Bitte noch ein Stückchen heller als in der Küche",
        "Mach die beiden jetzt einen Hauch heller",
        "Mach das Ganze bitte einen Tick dunkler und die andere heller",
        "Was hat sie für eine Helligkeit und mach sie aus",
        "Wie sieht’s mit ihrer Helligkeit aus und dimm sie runter?",
        "Kannst du erklären, was sie für eine Farbtemperatur hat?",
    ],
)
async def test_no_actuation(installed, line):
    rt, _, calls, ask = await lit(installed)
    out = await ask(line)
    await ask("Ja")
    assert not calls and not rt.planner.tasks and not rt.db.jobs and not rt.paid.calls, (out, calls)


@pytest.mark.parametrize(
    "change", ["new_chat", "topic", "expired", "blocked", "group", "collision", "read_only"]
)
async def test_unique_unchanged_control(installed, change):
    rt, eid, calls, ask = await lit(installed)
    if change == "topic":
        assert "29" in await ask("Was ist 17 plus 12?")
    elif change == "expired":
        session(installed).updated -= 1000
    elif change == "blocked":
        await grant(rt, installed[2].id, [eid], "block")
    elif change == "group":
        state = rt.hass.states.get(eid)
        rt.hass.states.async_set(eid, "on", dict(state.attributes, entity_id=["light.a", "light.b"]))
    elif change == "collision":
        create(rt.hass, "light", "other", "Das Ganze", "Küche")
        await rt.catalog.rebuild()
    elif change == "read_only":
        await ask("Wie hell ist das Fensterlicht?", "other")
    out = await ask(
        "Mach das Ganze bitte einen Tick dunkler",
        "other" if change in {"new_chat", "read_only"} else "chat14",
    )
    assert not calls and not rt.db.jobs and not rt.planner.tasks, (out, calls)


@pytest.mark.parametrize("mode", ["rgb", "off", "missing", "invalid", "unavailable"])
async def test_temperature_does_not_invent_current_white(installed, mode):
    rt, eid, calls, ask = await lit(installed)
    attrs = dict(rt.hass.states.get(eid).attributes)
    if mode == "rgb":
        attrs["color_mode"] = "rgb"
    if mode == "missing":
        del attrs["color_temp_kelvin"]
    if mode == "invalid":
        attrs["color_temp_kelvin"] = 6500
    rt.hass.states.async_set(eid, mode if mode in {"off", "unavailable"} else "on", attrs)
    out = await ask("Wie sieht’s denn mit ihrer Farbtemperatur aus?")
    assert "3860" not in out and "6500" not in out and not calls and not rt.provider.calls, out


@pytest.mark.parametrize(
    "line, expected",
    [
        ("Wie heell ist das Fensterlicht gerade?", "80 %"),
        ("Welche Helligkiet hat das Fensterlicht?", "80 %"),
        ("Wie vile Kelvin hat das Fensterlicht?", "3860 Kelvin"),
        ("Wie warm leuch tet das Fensterlicht momen tan?", "3860 Kelvin"),
        ("Welche Farbtempeartur hat das Fensterlicht aktuel?", "3860 Kelvin"),
        ("Br ennt das Fensterlicht mom entan?", "eingeschaltet"),
        ("Ist das Fensterlicht drnn eingeschaltet?", "eingeschaltet"),
        ("Auf wie viel Prozent steth das Fensterlicht?", "80 %"),
        ("Wie warm isses gerade beim Fensterlicht?", "3860 Kelvin"),
        ("Weißte, wie viel Kelvin das Fensterlicht eigentlich hat?", "3860 Kelvin"),
    ],
)
async def test_exact_object_in_imperfect_read(installed, line, expected):
    rt, _, calls, ask = await lit(installed)
    out = await ask(line)
    assert "Fensterlicht" in out and expected in out, out
    assert not calls and not rt.provider.calls and not rt.paid.calls


@pytest.mark.parametrize(
    "line",
    [
        "Schalte das Fensterlicht jetzt nicht aus",
        "Schalte das Fensterlicht für mich nciht aus",
        "Kannst du das Fensterlicht jetzt ausmachen oder nur lesen?",
        "Würdest du das Fensterlicht für mich ausmachen, wenn ich gehe?",
        "Sag mal, kannst du das Fensterlicht jetzt ausmachen oder ist das gesperrt?",
        "Mach das Fensterlicht für mich aus oder das im Büro",
        "Schalte das Fensterlicht morgen mal eben aus",
        "Schalte das Fensterlicht nach zwei Minuten für mich aus?",
        "Warum machst du das Fensterlicht jetzt aus?",
        "Schalte das Fensterlicht für mich aus und wieder ein",
        "Mach das Fensterlicht für mich aus, wenn es regnet",
        "Kannst du das Fensterlicht auf keinen Fall jetzt für mich ausschalten?",
    ],
)
async def test_particles_never_supersede_constraint(installed, line):
    rt, _, calls, ask = await lit(installed)
    answer = await ask(line)
    await ask("Ja")
    assert not calls and not rt.planner.tasks and not rt.db.jobs, (line, answer, calls)


@pytest.mark.parametrize("suffix", ["jetzt", "mal eben", "für mich"])
async def test_particle_is_part_of_real_label(installed, suffix):
    rt, _, calls, ask = await lit(installed)
    other = create(rt.hass, "light", "other", "Fensterlicht " + suffix, "Küche")
    await rt.catalog.rebuild()
    await grant(rt, installed[2].id, [other], "block")
    answer = await ask("Schalte das Fensterlicht " + suffix + " aus")
    await ask("Ja")
    assert not calls, (answer, calls)
