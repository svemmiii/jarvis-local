"""X02/X04/X12/X13. Never turn a change of topic into a private device reading."""

import pytest
from homeassistant.auth.const import GROUP_ID_USER
from test_household import grant
from test_v020 import fixture_device
from test_v021_homes import converse
from test_v022_personal import household


@pytest.mark.parametrize(
    "line",
    [
        "Wie ist das Wetter aktuell?",
        "Wie warm ist es aktuell?",
        "Ist das Auto am Strom?",
        "Wird das Fahrrad geladen?",
        "Wie viele Prozent hat das Licht?",
        "Wie hoch ist die Batterie der Fernbedienung?",
        "Hat das Garagentor aktuell den Status offen?",
        "Und wird die Kamera geladen?",
        "Welchen Status hat es im Wintergarten?",
        "Is that scooter charging?",
        "Is it warm right now?",
        "How full is the water tank?",
        "And how much battery does the keyboard have?",
    ],
)
async def test_unrelated_subject(installed, line):
    rt, _, _, _, _, _, ask = await household(installed)
    assert "Quarz" in await ask("Was weißt du über mein Handy?")
    reply = await ask(line)
    assert not any(word in reply for word in ("Quarz", "Basalt", "71 %", "39 %")), reply
    assert "Quarz" not in await ask("Wird es geladen?")
    assert not rt.paid.calls


@pytest.mark.parametrize(
    "line",
    [
        "Wie voll ist mein Telefon geladen?",
        "Wie weit ist mein Handy aufgeladen?",
        "Zu wie viel Prozent ist mein Handy geladen?",
        "Und wie voll ist es geladen?",
        "Wie viel Prozent hat es noch?",
        "Und der Akkustand?",
        "How much charge does it have?",
    ],
)
async def test_level_instead_of_charging(installed, line):
    h, _, _ = installed
    rt, _, _, p, _, _, ask = await household(installed)
    assert "Quarz" in await ask("Was weißt du über mein Handy?")
    h.states.async_set(p[0], "76", dict(h.states.get(p[0]).attributes))
    value = await ask(line)
    assert "Quarz" in value and "76 %" in value, value
    assert "wird geladen" in await ask("Wird es gerade geladen?")
    assert not rt.provider.calls


@pytest.mark.parametrize(
    "line",
    [
        "Und die Messwerte?",
        "Zeig mir jetzt die Messwerte dazu",
        "Und wie sind die Werte?",
        "Lies mir die neuesten Werte vor",
        "Was sind die aktuellen Sensorwerte?",
        "And the current readings?",
    ],
)
async def test_read_only_after_explicit_request(installed, line):
    h, entry, owner = installed
    rt, _, _, p, _, _, ask = await household(installed)
    names = await ask("Welche Sensoren kann ich bei meinem Handy abfragen?")
    assert "Quarz" in names and "71" not in names, names
    peer = await h.auth.async_create_user("Alma", group_ids=[GROUP_ID_USER])
    assert "Quarz" not in await converse(h, entry, peer, "de", line, "mobile")
    assert "Quarz" not in await converse(h, entry, owner, "de", line, "other")
    out = await ask(line)
    assert "71" in out and "Quarz" in out and "39" not in out, out
    await grant(rt, owner.id, [p[0]], "block")
    assert "71" not in await ask(line)
    assert not rt.paid.calls


@pytest.mark.parametrize(
    "line",
    [
        "nicht Quarz",
        "Egal, nicht Sand",
        "Quarz aber nicht",
        "Quarz und jemand anderes",
        "Meine neue Frage zu Quarz",
    ],
)
async def test_negated_name_cannot_select(installed, line):
    h, entry, owner = installed
    rt, *_, ask = await household(installed)
    await fixture_device(h, owner.id, "Sand", "Phone", "64")
    await rt.catalog.rebuild()
    question = await ask("Wie voll ist mein Handy?")
    assert "Quarz" in question and "Sand" in question
    out = await ask(line)
    assert "71" not in out and "64" not in out, out
    assert not rt.provider.calls


@pytest.mark.parametrize(
    "line", ["Nr. 2", "die zweite", "2 bitte", "das zweite bitte", "Nummer zwei", "option two"]
)
async def test_choose_only_offered_device(installed, line):
    h, entry, owner = installed
    rt, *_, ask = await household(installed)
    await fixture_device(h, owner.id, "Sand", "Phone", "64")
    await rt.catalog.rebuild()
    prompt = await ask("Wie voll ist mein Handy?")
    expected = "64" if "2. Sand" in prompt else "71"
    assert "Quarz" in prompt and "Sand" in prompt
    out = await ask(line)
    assert expected + " %" in out and "39" not in out, out
    assert not rt.provider.calls


@pytest.mark.parametrize(
    "line",
    [
        "Ist es mittlerweile angeschlossen?",
        "Wird es zurzeit geldaen?",
        "Läuft da ein Ladevoragng?",
        "Hängt es nun am Ladekabel?",
    ],
)
async def test_time_and_spelling_still_allow_clear_reference(installed, line):
    rt, *_, ask = await household(installed)
    assert "Basalt" in await ask("Was weißt du über mein Tablet?")
    reply = await ask(line)
    assert "Basalt" in reply and "wird geladen" in reply, reply
    assert not rt.provider.calls
