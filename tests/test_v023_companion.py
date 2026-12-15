"""R23-06. Real Assist routing, synthetic registrations and explicit category grants."""

import pytest
from homeassistant.auth.const import GROUP_ID_USER
from homeassistant.helpers import entity_registry as er
from test_household import grant, say
from test_runtime import message
from test_v020 import fixture_device
from test_v021_devices import dialogue
from test_v022_personal import add_sensor, household


@pytest.mark.parametrize(
    ("line", "answer"),
    [
        ("Wie voll ist Handy?", "71 %"),
        ("Wie voll ist das Tablet gerade?", "39 %"),
        ("Wie viel Akku hat Tablet?", "39 %"),
        ("Wie viele Prozent hat das Handy noch?", "71 %"),
        ("Lädt Handy?", "Quarz wird geladen"),
        ("Wird das Tablet geladen?", "Basalt wird geladen"),
        ("Wie voll ist Hnady?", "71 %"),
    ],
)
async def test_private_shorthand(installed, line, answer):
    rt, *_, ask = await household(installed)
    reply = await ask(line)
    assert answer in reply, reply
    assert not rt.provider.calls


@pytest.mark.parametrize(
    "line",
    [
        "Wie voll ist Handy von Emil?",
        "Wie voll ist sein Tablet?",
        "Lädt das Handy nebenan?",
        "Lädt Tablet oder Handy?",
        "Wie voll ist Handy von meiner Frau?",
        "Lädt Pauls Handy?",
        "Wie voll ist Handy im Flur?",
        "Was weißt du über Handy?",
    ],
)
async def test_no_neutral_owner_guess(installed, line):
    rt, *_, ask = await household(installed)
    reply = await ask(line)
    assert all(value not in reply for value in ("71 %", "39 %", "Basalt", "Quarz")), reply
    assert not rt.provider.calls


@pytest.mark.parametrize(
    ("battery", "binary", "plug", "expected", "missing"),
    [
        ("charging", "on", "usb", "wird geladen", "nicht geladen"),
        ("not_charging", "off", "ac", "nicht geladen", "wird geladen"),
        ("discharging", "off", "wireless", "nicht geladen", "wird geladen"),
        ("full", "off", "ac", "voll", "wird geladen"),
        ("unknown", "on", "usb", "wird geladen", "nicht geladen"),
        ("unknown", "unknown", "usb", "unklar", "wird geladen"),
        ("unavailable", "unavailable", "none", "unklar", "nicht geladen"),
        ("usb", "unavailable", "usb", "unklar", "wird geladen"),
        ("charging", "off", "usb", "widersprechen", "wird geladen"),
        ("not_charging", "on", "ac", "widersprechen", "wird geladen"),
        ("charging", "on", "none", "widersprechen", "wird geladen"),
        ("full", "on", "wireless", "widersprechen", "wird geladen"),
    ],
)
async def test_typed_charge_sources(installed, battery, binary, plug, expected, missing):
    h, _, _ = installed
    rt, _, phone, ids, *_, ask = await household(installed)
    add_sensor(h, phone, "battery_state", "Mode", battery)
    add_sensor(h, phone, "charger_type", "Port", plug)
    h.states.async_set(ids[1], binary, {"device_class": "battery_charging"})
    await rt.catalog.rebuild()
    text = await ask("Wird mein Handy gerade geladen?")
    assert expected in text and missing not in text and "Quarz" in text, text
    assert not any(term in text for term in ("Mode", "Port", "Basalt", "1.", "2.")), text
    assert {"usb": "USB", "wireless": "kabellos", "ac": "Netzteil", "none": "kein Ladegerät"}[
        plug
    ] in text, text
    values = await ask("Und die aktuellen Werte?")
    assert values.count("Ladezustand") == 1 and values.count("Ladeart") == 1, values
    if "widersprechen" in text:
        assert "widersprüchlich" in values
    assert not rt.provider.calls


async def test_disconnected_and_revoked_categories(installed):
    h, _, owner = installed
    rt, _, phone, ids, *_, ask = await household(installed)
    connector = add_sensor(h, phone, "charger_type", "Port", "usb")
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [ids[1]], "block")
    text = await ask("Lädt mein Handy?")
    assert "USB" in text and "unklar" in text and "wird geladen" not in text, text
    assert "USB" in await ask("Und die Ladeart?")
    await grant(rt, owner.id, [connector], "block")
    assert "USB" not in await ask("Welche Ladeart nutzt mein Handy?")
    assert "USB" not in await ask("Lädt mein Handy?")
    assert not rt.provider.calls


async def test_explicit_extra_categories_and_anaphora(installed):
    h, _, owner = installed
    rt, _, phone, ids, tab, t, ask = await household(installed)
    temp = add_sensor(h, tab, "battery_temperature", "Tablet Temperature", "34.2", "°C")
    energy = add_sensor(h, tab, "battery_power", "Power sensor", "4.6", "W")
    network = add_sensor(h, tab, "connection_type", "Connection", "Wi-Fi")
    add_sensor(h, tab, "notification", "Geheim", "Keinesfalls vorlesen")
    await rt.catalog.rebuild()
    assert "Basalt" in await ask("Wie voll ist mein Tablet?")
    text = await ask("Was kannst du darüber alles sagen?")
    assert "Basalt" in text and "Akkustand" in text and "Akkutemperatur" not in text, text
    for eid in (temp, energy, network):
        await grant(rt, owner.id, [eid])
    assert "71 %" in await ask("Wie voll ist mein Handy?")
    assert "39 %" in await ask("Und mein Tablet?")
    text = await ask("Was kannst du mir noch darüber erzählen?")
    assert all(word in text for word in ("Basalt", "Akkutemperatur", "Akkuleistung", "Verbindungstyp")), (
        text
    )
    assert all(word not in text for word in ("34,2", "4,6", "Quarz", "Geheim", "39 %")), text
    values = await ask("Und die Werte?")
    assert all(word in values for word in ("34,2", "4,6", "WLAN", "39 %")), values
    assert "34,2" in await ask("Wie hoch ist die Akkutemperatur meines Tablets?")
    assert "4,6" in await ask("Welche Ladeleistung hat mein Tablet?")
    assert "WLAN" in await ask("Welchen Verbindungstyp hat mein Tablet?")
    h.states.async_set(network, "nicht vorlesen")
    assert "nicht vorlesen" not in await ask("Welchen Verbindungstyp hat mein Tablet?")
    await grant(rt, owner.id, [temp], "block")
    assert "34,2" not in await ask("Welche Temperatur hat mein Tablet?")
    assert not rt.provider.calls


async def test_private_hint_not_reusable(installed):
    h, entry, owner = installed
    rt, _, _, _, _, t, ask = await household(installed)
    peer = await h.auth.async_create_user("Else", group_ids=[GROUP_ID_USER])
    await fixture_device(h, peer.id, "Pappel", "Tablet", "85")
    await rt.catalog.rebuild()
    assert "39 %" in await ask("Wie voll ist Tablet?")
    follow = "Was kannst du darüber alles sagen?"
    assert "Basalt" not in (await say(h, entry, peer.id, follow, "mobile"))[0]
    assert "Basalt" not in await dialogue(installed, "new")(follow)
    assert "Basalt" in await ask(follow)
    await ask("Wie viele Sensoren kennst du?")
    assert "Basalt" not in await ask(follow)
    assert "39 %" in await ask("Wie voll ist mein Tablet?")
    h.states.async_set("person.other", "home", {"user_id": peer.id, "device_trackers": [t[-1]]})
    assert "Basalt" not in await ask(follow)
    assert "85 %" not in await ask("Wie voll ist Tablet?")
    req = message(owner, "Wie voll ist Handy?")
    req.device_id = "kitchen"
    reply, _ = await rt.handle(req, "kitchen")
    assert "71 %" not in reply and "Quarz" not in reply


async def test_untyped_charging_needs_manual_read(installed):
    h, _, user = installed
    rt, _, phone, rows, *_, ask = await household(installed)
    entry = h.config_entries.async_get_entry(phone.config_entry_id)
    row = er.async_get(h).async_get_or_create(
        "binary_sensor",
        "mobile_app",
        "quarz_is_charging",
        original_name="Ladeprüfung",
        config_entry=entry,
        device_id=phone.id,
    )
    h.states.async_set(row.entity_id, "on")
    await rt.catalog.rebuild()
    await grant(rt, user.id, [rows[1]], "block")
    assert "wird geladen" not in await ask("Lädt mein Handy?")
    await grant(rt, user.id, [row.entity_id])
    assert "wird geladen" in await ask("Lädt mein Handy?")
    h.states.async_set(row.entity_id, "on", {"restored": True})
    assert "wird geladen" not in await ask("Lädt mein Handy?")
