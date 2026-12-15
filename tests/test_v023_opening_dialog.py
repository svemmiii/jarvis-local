"""Read predicates with fresh HA state. No test uses an actual home or provider."""

from datetime import datetime, timedelta, timezone

import pytest
from homeassistant.helpers import area_registry as ar
from test_household import create, grant, say
from test_v014 import bind
from test_v022_interpreter import selection
from test_v022_personal import add_sensor
from test_v022_personal import household as personal_home
from test_v022_unit_dialog import session
from test_v023_meaning import ON, server

from custom_components.friday_local import household, live_questions
from custom_components.friday_local.intents import clean


async def contacts(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data
    left = create(hass, "binary_sensor", "roof", "Dachfenster", "Studio", "window", value="on")
    right = create(hass, "binary_sensor", "patio", "Schiebetür", "Salon", "door", value="on")
    door = create(hass, "binary_sensor", "front", "Haustür", "Diele", "door", value="on")
    helper = create(
        hass, "binary_sensor", "group", "Fenster allg.", kind="window", value="on", platform="group"
    )
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [left, door, helper], "read_only")
    await grant(rt, owner.id, [right], "read_only", role="window")

    async def ask(text, cid="chat14"):
        return (await say(hass, entry, owner.id, text, cid))[0]

    return rt, left, right, helper, ask


@pytest.mark.parametrize(
    "line",
    [
        "Kannst du mir kurz sagen, wie viele Fenster offen sind?",
        "Wie viele Fensetr stehen noch offen?",
        "Wie vieele Fenster sind noch offen?",
        "Sag mir bitte die Anzahl der offenen Fenster.",
        "Zeig mir, wie viele Fenster gerade auf sind.",
        "Wie viele Fenster sind im Moment geöffnet?",
    ],
)
async def test_window_count_then_members(installed, line):
    rt, left, _, _, ask = await contacts(installed)
    request = server(rt, selection(ON))
    out = await ask(line)
    assert "Mindestens 2 Fenster" in out and "offen" in out, out
    assert not any(n in out for n in ("Dachfenster", "Haustür", "Schiebetür", "allg."))
    members = await ask("Und welche sind das konkret?")
    assert "Dachfenster" in members and "Schiebetür" in members and "Haustür" not in members
    rt.hass.states.async_set(left, "off", dict(rt.hass.states.get(left).attributes))
    current = await ask("Welche denn?")
    assert "Schiebetür" in current and "Dachfenster" not in current and "Haustür" not in current
    assert not request.called and not rt.paid.calls and not rt.db.jobs and not rt.planner.tasks


@pytest.mark.parametrize(
    "line",
    [
        "Ist mein Dachfenster zu?",
        "Ist das Dachfenster gerade offen oder zu?",
        "Steht das Dachfenster noch auf?",
        "Ist das Dachfenster geschlossen oder geöffnet?",
        "Ist Dachfenster schon wieder geschlossen?",
    ],
)
async def test_explicit_contact_change(installed, line):
    rt, left, right, _, ask = await contacts(installed)
    rt.hass.states.async_set(left, "off", dict(rt.hass.states.get(left).attributes))
    out = await ask(line)
    assert "Dachfenster" in out and "geschlossen" in out and "Schiebetür" not in out, out
    assert "Schiebetür meldet offen" in await ask("Und die Schiebetür?")
    rt.hass.states.async_set(right, "off", dict(rt.hass.states.get(right).attributes))
    assert "Schiebetür meldet geschlossen" in await ask("Und die Schiebetür?")
    assert not session(installed).ids and not session(installed).pending
    assert not rt.provider.calls and not rt.paid.calls


@pytest.mark.parametrize(
    "change", ["unknown", "unavailable", "removed", "collision", "blocked", "class", "stale", "aggregate"]
)
async def test_invalid_contact_never_means_closed(installed, change):
    hass, entry, owner = installed
    rt, left, right, _, ask = await contacts(installed)
    assert "offen" in await ask("Ist das Dachfenster offen?")
    if change == "blocked":
        await grant(rt, owner.id, [right], "block")
    elif change == "removed":
        hass.states.async_remove(right)
    elif change == "collision":
        create(hass, "binary_sensor", "clone", "Schiebetür", "Garten", "door", value="off")
        await rt.catalog.rebuild()
    elif change == "stale":
        hass.states.get(right).last_reported = datetime.now(timezone.utc) - timedelta(days=14)
    else:
        attrs = dict(hass.states.get(right).attributes)
        if change == "class":
            attrs["device_class"] = "moisture"
        if change == "aggregate":
            attrs["entity_id"] = [left]
        hass.states.async_set(right, change if change in {"unknown", "unavailable"} else "off", attrs)
    text = await ask("Ist die Schiebetür noch offen?")
    assert not any(s in text for s in ("geschlossen", "meldet offen", "Haustür", "Dachfenster")), text
    assert not rt.provider.calls and not rt.paid.calls


@pytest.mark.parametrize(
    "line",
    [
        "Wie viele Fensetr sind in der Werkstatt offen?",
        "Kannst du mir sagen wie viele Fenster außer den kleinen offen sind?",
        "Sag wie viele Fenster gestern offen waren",
        "Wie viele Fensetr sind nicht offen?",
        "Wie viele Fensetr sind offen und schalte Licht ein",
        "Welche Fenster und Türen sind offen?",
        "Sind noch irgendwelche Fenster im Raum offen?",
        "Sind noch irgendwelche Fenster im Flur offen?",
        "Sind noch irgendwelche Fenster dort auf?",
        "Wie viele Fensetr sind offen oder zu?",
        "Wie viele Fensetr sind auf wenn ich gehe?",
    ],
)
async def test_unresolved_filter_cannot_be_global(installed, line):
    assert household.opening_survey(installed[0], clean(line)) is None


async def test_real_moment_area_not_global(installed):
    hass, *_ = installed
    ar.async_get(hass).async_get_or_create("Moment")
    assert household.opening_survey(hass, "sind im moment noch irgendwelche fenster auf") is None


@pytest.mark.parametrize(
    "line",
    [
        "Und wieder aus?",
        "Und nun an?",
        "Und erneut ein?",
        "Schalte das Leselicht an oder aus",
        "Mach das Leselicht aus oder an!",
        "Schalt Leselicht ein oder aus?",
    ],
)
async def test_contradictory_request_is_never_an_action(installed, line):
    h, entry, owner = installed
    rt = entry.runtime_data
    key = create(h, "light", "desk", "Leselicht", "Studio", value="off")
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [key], "control")
    calls = []
    bind(h, "light", "turn_on turn_off", calls)

    async def ask(question):
        return (await say(h, entry, owner.id, question, "chat14"))[0]

    await ask("Schalte das Leselicht ein")
    assert calls and calls[-1][:2] == ("turn_on", key)
    calls.clear()
    request = server(rt, selection(ON))
    out = await ask(line)
    assert "an oder aus" in out and "nichts geschaltet" in out and not request.called, out
    assert not session(installed).pending and not session(installed).ids
    assert "direction_target" not in session(installed).refs
    await ask("Ja")
    assert not calls and not rt.planner.tasks and not rt.db.jobs and not rt.paid.calls


@pytest.mark.parametrize(
    "line", ["Wird's geladen?", "Wird’s gerade geladen?", "Und wird’s schon aufgeladen?"]
)
async def test_phone_contraction_stays_private(installed, line):
    h, _, _ = installed
    rt, _, phone, _, _, _, ask = await personal_home(installed)
    add_sensor(h, phone, "battery_state", "Battery state", "charging")
    add_sensor(h, phone, "charger_type", "Charger type", "usb")
    await rt.catalog.rebuild()
    assert "71 %" in await ask("Wie voll ist mein Handy?")
    assert "wird geladen" in await ask(line)
    assert "USB" in await ask("Womit wird es denn geladen?")
    await ask("Was ergibt 2 plus 2?")
    text = await ask(line)
    assert "Quarz" not in text and "USB" not in text and "wird geladen" not in text
    assert not rt.paid.calls


@pytest.mark.parametrize(
    "line", ["Und wie hoch ist er jetzt?", "Und wie ist der Stand aktuell?", "Und wie hoch ist sie nun?"]
)
async def test_one_live_measurement(installed, line):
    h, entry, owner = installed
    rt = entry.runtime_data
    key = create(h, "sensor", "humidity", "Raumfeuchte", "Studio", "humidity", "%", "55")
    delta = create(
        h, "sensor", "delta", "Anstieg der Luftfeuchtigkeit in 15 Minuten", "Studio", "humidity", "%", "7"
    )
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [key, delta], "read_only")

    async def ask(question):
        return (await say(h, entry, owner.id, question, "chat14"))[0]

    assert "55 %" in await ask("Wie hoch ist die Luftfuechtigket im Studio?")
    h.states.async_set(key, "49", dict(h.states.get(key).attributes))
    assert "49 %" in await ask(line)
    await grant(rt, owner.id, [key], "block")
    text = await ask(line)
    assert not any(x in text for x in ("49", "55", "7 %", "Raumfeuchte"))
    assert not rt.provider.calls and not rt.paid.calls


def test_never_repair_a_known_name():
    assert (
        live_questions._repaired_climate("wie hoch ist die luftfuechtigket @", {"luftfuechtigket"}) is None
    )
