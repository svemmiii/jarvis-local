"""X04–X08 and X10. Literal light names, area replies and single-device follow-ups."""

from dataclasses import replace
from time import monotonic

import pytest
from test_household import create, grant
from test_v014 import lamp
from test_v022_schedule_dialog import pair
from test_v022_unit_dialog import session

from custom_components.friday_local import equipment


@pytest.mark.parametrize(
    "line",
    [
        "Schalte im Salon das Fensterlicht für mich ein",
        "Schalt jetzt im Salon das Fensterlicht an!",
        "Würdest du eben das Fensterlicht anschalten?",
        "Würdest du mir im Salon das Fensterlicht einschalten?",
        "Das Fensterlicht für mich einschalten, bitte.",
        "Could you switch the Fensterlicht on for me?",
        "Please switch on the Fensterlicht now",
    ],
)
async def test_exact_power(installed, line):
    rt, eid, log, ask = await lamp(installed)
    out = await ask(line)
    assert [row[:2] for row in log] == [("turn_on", eid)], out
    assert not rt.provider.calls and not rt.planner.tasks


@pytest.mark.parametrize(
    ("line", "field", "value"),
    [
        ("Dimme im Salon das Fensterlicht auf 58 Prozent", "brightness_pct", 58),
        ("Stell mir das Fensterlicht auf 67 Prozent Helligkeit", "brightness_pct", 67),
        ("Kannst du das Fensterlicht jetzt auf 62 Prozent dimmen?", "brightness_pct", 62),
        ("Regle die Helligkeit des Fensterlicht auf 69 Prozent", "brightness_pct", 69),
        ("Das Fensterlicht auf genau 13 Prozent setzen", "brightness_pct", 13),
        ("Mach das Fensterlicht mir 59 Prozent hell", "brightness_pct", 59),
        ("Ändere die Lichtfarbe bei dem Fensterlicht auf 3833 Kelvin", "color_temp_kelvin", 3833),
        ("Setze die Farbtemperatur des Fensterlicht auf 4234 K", "color_temp_kelvin", 4234),
        ("Stelle bei dem Fensterlicht 3433 Kelvin ein", "color_temp_kelvin", 3433),
        ("Gib dem Fensterlicht die Farbtemperatur 3019 Kelvin", "color_temp_kelvin", 3019),
        ("Dim the Fensterlicht to exactly 86 percent for me", "brightness_pct", 86),
        ("Set the colour temperature of the Fensterlicht to 3406 K", "color_temp_kelvin", 3406),
    ],
)
async def test_literal_setting(installed, line, field, value):
    rt, eid, log, ask = await lamp(installed)
    out = await ask(line)
    assert len(log) == 1 and log[0][:2] == ("turn_on", eid), out
    assert log[0][3][field] == value and not rt.provider.calls and not rt.planner.tasks


@pytest.mark.parametrize(
    "line",
    [
        "Schalte im Speicher das Fensterlicht ein",
        "Würdest du das Fensterlicht für mich nicht anschalten?",
        "Schalte im Salon das Fensterlicht an und danach aus",
        "Schalte im Salon das Fensterlicht an?",
        "„Schalte das Fensterlicht für mich an“",
        "Wenn es dunkel ist, schalte im Salon das Fensterlicht ein",
        "Würdest du mir im Salon das Fensterlicht anschalten oder ausschalten?",
        "Schalte im Salon das Fensterlicht für mich nie ein",
        "Dimme im Salon das Fensterlicht auf -12 Prozent",
        "Dimme im Salon das Fensterlicht auf 34,8 Prozent",
        "Stell mir das Fensterlicht auf 158 Prozent Helligkeit",
        "Stell mir das Fensterlicht auf etwa 20 Prozent Helligkeit",
        "Ändere die Lichtfarbe bei dem Fensterlicht auf 5999 Kelvin",
        "Stell mir das Fensterlicht auf 33 Prozent oder 44 Prozent",
        "Stell mir das Fensterlicht auf 2+3 Prozent Helligkeit",
        "Stell mir das Fensterlicht auf 35 Prozent Helligkeit und starte einen Timer",
        "Stell mir das Fensterlicht auf 50 oder 60 Kelvin um",
        "Schalte im Salon das Fensterlicht aus und im Garten ein",
        "Please do not switch on the Fensterlicht for me",
        "Set the colour temperature of the Fensterlicht to -4000 K",
    ],
)
async def test_invalid_or_multiple_requests(installed, line):
    rt, _, log, ask = await lamp(installed)
    out = await ask(line)
    assert not log and not rt.planner.tasks and not rt.db.jobs, (line, out)


@pytest.mark.parametrize(
    "line",
    [
        "Nimm die im Salon",
        "Ich meine diejenige im Salon",
        "Ich möchte die aus dem Salon",
        "Die Lampe im Salon, bitte",
        "Die Leuhcte im Salon",
        "Im Salon soll es sein",
        "I mean the one in the Salon",
        "Please choose the light in the Salon",
    ],
)
async def test_offered_room(installed, line):
    rt, eid, _, log, ask = await pair(installed)
    await ask("Schalte das Fensterlicht ein")
    assert session(installed).pending["type"] == "select" and not log
    out = await ask(line)
    assert [row[:2] for row in log] == [("turn_on", eid)], out
    await ask(line)
    assert len(log) == 1 and not rt.provider.calls


@pytest.mark.parametrize(
    "line",
    [
        "Ich meine die im Slaon",
        "Ich meine die im Salon und Garten",
        "Die im Salon oder die im Garten",
        "Die im Salon nicht",
        "Nimm die im Salon?",
        "Nimm die im „Salon“",
        "Nimm die im Salon und lösche den Timer",
        "Die im Salon wenn es regnet",
        "Die im Salon später",
        "Nimm die im Waschraum",
        "Die im Salon einschalten und die im Garten ausschalten",
    ],
)
async def test_no_guessing_rooms(installed, line):
    rt, _, _, log, ask = await pair(installed)
    await ask("Schalte das Fensterlicht ein")
    await ask(line)
    await ask("Ja")
    assert not log and not rt.planner.tasks


@pytest.mark.parametrize(
    "change", ["expiry", "revocation", "other_session", "relabel", "same_area", "collision"]
)
async def test_room_scope(installed, change):
    rt, eid, other, log, ask = await pair(installed)
    await ask("Schalte das Fensterlicht ein")
    slot = session(installed).pending
    line = "Nimm die im Salon"
    if change in {"same_area", "collision"}:
        a, b = rt.catalog.items[eid], rt.catalog.items[other]
        b = replace(b, area="Salon") if change == "same_area" else replace(b, aliases=("Salon",))
        assert equipment.choose([a, b], "nimm die im salon", write=True, raw=line) is None
        return
    if change == "expiry":
        slot["expires"] = monotonic() - 1
    elif change == "revocation":
        await grant(rt, installed[2].id, [eid], "block")
    elif change == "relabel":
        from homeassistant.helpers import entity_registry as er

        er.async_get(installed[0]).async_update_entity(eid, name="Umbenannt")
        await rt.catalog.rebuild()
    await ask(line, "new" if change == "other_session" else "chat14")
    assert not log


async def test_prior_is_bound(installed):
    rt, eid, log, ask = await lamp(installed)
    await ask("Schalte Fensterlicht an")
    await ask("Ändere ihre Farbtemperatur auf 3606 Kelvin", "other")
    assert len(log) == 1
    await ask("Ändere ihre Farbtemperatur auf 3606 Kelvin")
    await ask("Mach sie mir 57 Prozent hell")
    await ask("Mach sie für mich wieder aus")
    assert [row[1] for row in log] == [eid] * 4
    assert log[1][3]["color_temp_kelvin"] == 3606 and log[2][3]["brightness_pct"] == 57
    assert log[3][0] == "turn_off" and not rt.provider.calls


async def test_literal_collision_precedes_particles(installed):
    rt, eid, log, ask = await lamp(installed)
    h, _, user = installed
    other = create(h, "light", "other_now", "Fensterlicht jetzt", "Salon")
    await rt.catalog.rebuild()
    await grant(rt, user.id, [other], "block")
    await ask("Schalte das Fensterlicht jetzt ein")
    assert not log and rt.hass.states.get(eid).state == "off"
