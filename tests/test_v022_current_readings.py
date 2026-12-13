"""X02/X04/X07/X12. Exact state reads, measured values and conversational isolation."""

import pytest
from homeassistant.helpers import entity_registry as er
from test_household import create, grant
from test_v014 import lamp
from test_v021_devices import dialogue
from test_v022_personal import household

from custom_components.friday_local import context, router
from custom_components.friday_local.model import Rejected


@pytest.mark.parametrize(
    "line",
    [
        "Ist das Fensterlicht an?",
        "Ist die Fensterlicht momentan in Betrieb?",
        "Prüfe, ob das Fensterlicht an ist.",
        "Welchen Schaltzustand hat das Fensterlicht?",
        "Brennt das Fensterlicht zurzeit?",
        "Leuchtet das Fensterlicht gerrade?",
        "Ist bei Fensterlicht der Strom eingeschaltet?",
        "Is the Fensterlicht on?",
        "Check whether Fensterlicht is lit now.",
        "What's the current state of Fensterlicht?",
    ],
)
async def test_literal_is_live_and_read_only(installed, monkeypatch, line):
    rt, eid, calls, ask = await lamp(installed)
    await grant(rt, installed[2].id, [eid], "read_only")

    def unexpected(*args, **kwargs):
        pytest.fail("state question reached manual routing")

    monkeypatch.setattr(router.spoken, "manual", unexpected)
    assert "ausgeschaltet" in await ask(line)
    rt.hass.states.async_set(eid, "on", dict(rt.hass.states.get(eid).attributes))
    assert "eingeschaltet" in await ask(line)
    assert not calls and not rt.provider.calls
    await grant(rt, installed[2].id, [eid], "block")
    assert "Fensterlicht" not in await ask(line)
    assert not calls and not rt.provider.calls


@pytest.mark.parametrize("change", ["renamed", "offline", "duplicate", "revoked"])
async def test_lamp_changes(installed, change):
    rt, eid, log, ask = await lamp(installed)
    h, _, user = installed
    assert "ausgeschaltet" in await ask("Ist das Fensterlicht an?")
    if change == "renamed":
        er.async_get(h).async_update_entity(eid, name="Neuer Name")
    elif change == "offline":
        h.states.async_set(eid, "unavailable")
    elif change == "duplicate":
        other = create(h, "light", "other", "Fensterlicht", "Dach", value="on")
        await rt.catalog.rebuild()
        await grant(rt, user.id, [other], "block")
    else:
        await grant(rt, user.id, [eid], "block")
    out = await ask("Ist das Fensterlicht an?")
    assert "ausgeschaltet" not in out and "eingeschaltet" not in out, out
    assert not log


@pytest.mark.parametrize(
    ("line", "expected"),
    [
        ("Wie hell leuchtet sie jetzt genau?", "80%"),
        ("Mit welcher Helligkeit strahlt es momentan?", "80%"),
        ("Zeige mir ihre aktuelle Helligkeit.", "80%"),
        ("Auf wieviel Prozent ist sie jetzt eingestellt?", "80%"),
        ("Wie steht es bei ihr um die Helligkeit?", "80%"),
        ("Nenne die gegenwärtige Farbtemperatur.", "3913"),
        ("Wie viel Kelvin hat sie zurzeit?", "3913"),
        ("Was ist die Farbtemperatur davon?", "3913"),
        ("Wie ist ihre Lichtfarbe in Kelvin?", "3913"),
        ("Welche Kelvinzahl hat sie gerade?", "3913"),
        ("Auf welche Farbtemperatur ist die jetzt eingestellt?", "3913"),
    ],
)
async def test_measured_after_switch(installed, line, expected):
    rt, eid, calls, ask = await lamp(installed)
    await ask("Schalte Fensterlicht ein")
    h = rt.hass
    base = {**h.states.get(eid).attributes, "brightness": 204, "color_temp_kelvin": 3913}
    h.states.async_set(eid, "on", {**base, "color_mode": "color_temp"})
    out = await ask(line)
    assert expected in out.replace(" ", ""), out
    h.states.async_set(eid, "on", {**base, "brightness": 51, "color_mode": "rgb"})
    out = await ask(line)
    assert "20 %" in out if expected == "80%" else "3913" not in out, out
    h.states.async_set(eid, "on", base)
    if expected == "3913":
        assert "3913" not in await ask(line)
    assert len(calls) == 1 and not rt.provider.calls


async def climate(installed):
    h, entry, user = installed
    rt = entry.runtime_data
    ids = [
        create(h, "sensor", f"air_{pos}", "Raumluft", room, kind, unit, value)
        for pos, (room, kind, unit, value) in enumerate(
            (
                ("Atelier", "temperature", "°C", "19"),
                ("Turmzimmer", "temperature", "°C", "26"),
                ("Atelier", "humidity", "%", "46"),
                ("Turmzimmer", "humidity", "%", "52"),
                ("Turmzimmer", "carbon_dioxide", "ppm", "923"),
            )
        )
    ]
    await rt.catalog.rebuild()
    await grant(rt, user.id, ids, "read_only")
    return rt, ids, dialogue(installed, "read19")


@pytest.mark.parametrize(
    ("line", "value"),
    [
        ("Was meldet das Thermometer im Turmzimmer?", "26"),
        ("Was zeigt mir das Thermometer im Turmzimmer gerade an?", "26"),
        ("Lies mir die gemessene Temperatur im Turmzimmer ab", "26"),
        ("Was ist mit dem Turmzimmer, wie warm ist es dort?", "26"),
        ("Im Turmzimmer möchte ich die Luftfeuchtigkeit wissen.", "52"),
        ("Read out the CO₂ value in the Turmzimmer.", "923"),
    ],
)
async def test_direct_room(installed, line, value):
    rt, _, ask = await climate(installed)
    out = await ask(line)
    assert value in out, out
    assert not rt.provider.calls


@pytest.mark.parametrize(
    "line",
    [
        "Wie sieht das damit im Turmzimmer aus?",
        "Denselben Wert für das Turmzimmer vorlesen",
        "Noch mal dasselbe aber im Turmzimmer",
        "Jetzt würde mich das im Turmzimmer interessieren.",
        "Kannst du das im Turmzimmer nachsehen?",
        "Im Turmzimmer diesen Messwert vorlesen",
        "Was wird stattdessen im Turmzimmer gemessen?",
    ],
)
async def test_reuse_only_the_metric(installed, line):
    rt, ids, ask = await climate(installed)
    assert "19" in await ask("Temperatur im Atelier")
    assert "26" in await ask(line)
    assert "46" in await ask("Luftfeuchte im Atelier")
    current = rt.hass.states.get(ids[3])
    rt.hass.states.async_set(ids[3], "58", dict(current.attributes))
    out = await ask(line)
    assert "58" in out and "26" not in out, out
    assert not rt.provider.calls


@pytest.mark.parametrize("mode", ["no_previous", "other", "lost", "revoked", "ambiguous"])
async def test_no_broadening(installed, mode):
    rt, ids, ask = await climate(installed)
    if mode != "no_previous":
        assert "19" in await ask("Temperatur im Atelier")
    if mode == "other":
        ask = dialogue(installed, "unrelated")
    if mode in {"lost", "revoked"}:
        await grant(rt, installed[2].id, [ids[1 if mode == "revoked" else 0]], "block")
    if mode == "ambiguous":
        from homeassistant.helpers import area_registry as ar

        areas = ar.async_get(rt.hass)
        areas.async_update(areas.async_get_area_by_name("Atelier").id, aliases={"Turmzimmer"})
    out = await ask("Dasselbe im Turmzimmer")
    assert "26" not in out and "19" not in out, out
    assert not rt.provider.calls


@pytest.mark.parametrize(
    ("line", "answer"),
    [
        ("Bekommt es Strom, wird es geladen?", "geladen"),
        ("Ist es zurzeit am Strom?", "geladen"),
        ("Läuft dort der Ladevorgang?", "geladen"),
        ("Könntest du mir sagen, ob es noch lädt?", "geladen"),
        ("Could you tell me if it's charging?", "geladen"),
        ("Welchen Stand haben die Werte gerade?", "71"),
        ("Dazu möchte ich die aktuellen Messwerte sehen.", "71"),
        ("Lies mir die Sensorwerte einmal vor", "71"),
        ("Welche Messwerte meldet es gerade?", "71"),
        ("Nenne mir dazu alle aktuellen Sensorwerte.", "71"),
    ],
)
async def test_mobile_metric(installed, line, answer):
    rt, *_, ask = await household(installed)
    assert "Quarz" in await ask("Was weißt du über mein Handy?")
    out = await ask(line)
    assert answer in out and "Quarz" in out and "Basalt" not in out, out
    assert not rt.provider.calls


@pytest.mark.parametrize(
    "line",
    [
        "Was sagt der gleiche Wert bei meinem Tablet?",
        "Das Gleiche wüsste ich gern vom eigenen Tablet.",
        "Wie sieht das bei meinem Tablet aus?",
        "Jetzt interessiert mich das auf meinem Tablet.",
        "Ziehe mein Tablet zum Vergleich heran.",
        "Same question for my tablet.",
    ],
)
async def test_own_second_device(installed, line):
    rt, *_, ask = await household(installed)
    assert "71" in await ask("Wie viel Akku hat mein Handy?")
    out = await ask(line)
    assert "39" in out and "Basalt" in out and "71 %" not in out, out
    assert not rt.provider.calls


@pytest.mark.parametrize(
    "line",
    [
        "Wie sieht das bei deinem Tablet aus?",
        "Zeig mir dazu die Messwerte von Max.",
        "Was sagt derselbe Wert bei dem Handy meines Nachbarn?",
        "Und ist der Fernseher am Strom?",
        "Dazu will ich die Werte der Klimaanlage sehen.",
        "Welche Werte meldet die Garage momentan?",
        "Tell me if the scooter is charging.",
    ],
)
async def test_device_switch_or_foreign(installed, line):
    rt, *_, ask = await household(installed)
    assert "71" in await ask("Wie voll ist mein Handy?")
    out = await ask(line)
    assert not any(part in out for part in ("Quarz", "Basalt", "71 %", "39 %")), out
    assert not rt.paid.calls


def test_context_shared_values_do_not_change_capacity(monkeypatch):
    s = context.Session()
    token = "shared_" + "ä" * 1000
    for i in range(20):
        s.window.append(context.CompletedPair(i, i, token))
    exact = s.usage()
    monkeypatch.setattr(context, "MAX_CONTEXT", exact)
    assert s._fits() and s.usage() == exact
    monkeypatch.setattr(context, "MAX_CONTEXT", exact - 1)
    assert not s._fits()
    with pytest.raises(Rejected):
        s.remember("same", token)
    assert not s.refs


def test_nested_size_never_underestimated():
    s = context.Session()
    s.window.append(context.CompletedPair(1, None, ["x" * 68000]))
    assert not s._fits()
