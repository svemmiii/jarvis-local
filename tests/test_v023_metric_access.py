"""Complementary direct read, ambiguity and revocation tests for stand 06."""

import pytest
from test_household import create, grant
from test_v021_devices import dialogue


@pytest.mark.parametrize(
    "line",
    [
        "Wie ist der Zustand von sensor.foyer_feuchtezunahme?",
        "Wie hoch ist der Feuchteanstieg im Foyer?",
        "Lies sensor.foyer_feuchtezunahme vor",
    ],
)
async def test_named_trend(installed, line):
    h, entry, owner = installed
    rt = entry.runtime_data
    probe = create(h, "sensor", "foyer_feuchtezunahme", "Feuchteanstieg", "Foyer", "humidity", "%", "8")
    main = create(h, "sensor", "foyer_wert", "Raumfeuchte", "Foyer", "humidity", "%", "49")
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [probe, main], "read_only")
    ask = dialogue(installed)
    reply = await ask(line)
    print(line, reply)
    assert "8 %" in reply and "49 %" not in reply
    assert not rt.provider.calls


@pytest.mark.parametrize("mode", ["removed", "tie", "denied", "different"])
async def test_focus(installed, mode):
    h, entry, owner = installed
    rt = entry.runtime_data
    keys = []
    for n, (area, t, hum) in enumerate([("Atelier", 22, 65), ("Empore", 22 if mode == "tie" else 19, 52)]):
        keys.append(create(h, "sensor", "at" + str(n), "Lufttemperatur", area, "temperature", "°C", str(t)))
        keys.append(create(h, "sensor", "ah" + str(n), "Luftfeuchte", area, "humidity", "%", str(hum)))
    await rt.catalog.rebuild()
    await grant(rt, owner.id, keys, "read_only")
    ask = dialogue(installed)
    first = await ask("Welcher Raum ist am wärmsten?")
    if mode == "removed":
        h.states.async_remove(keys[1])
    if mode == "denied":
        await grant(rt, owner.id, [keys[1]], "block")
    line = "Und wie feucht ist es auf der Empore?" if mode == "different" else "Und wie feucht?"
    result = await ask(line)
    print(mode, first, line, result)
    if mode == "different":
        assert "52 %" in result and "65 %" not in result
    else:
        assert "52 %" not in result and "65 %" not in result
    assert not rt.provider.calls
