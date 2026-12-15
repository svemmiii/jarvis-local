"""A23-23/24. Public Assist development dialogues, not a held-out language score.
Run explicitly with python -m pytest -qs tests/test_v023_metrics.py.
"""

from datetime import UTC, datetime, timedelta
from unittest.mock import patch

import pytest
from homeassistant.helpers import entity_registry as er
from homeassistant.util.dt import get_default_time_zone
from test_household import create, grant
from test_v021_devices import dialogue
from test_v021_sources import start


@pytest.mark.parametrize(
    ("key", "label", "value"),
    [
        ("humidity_change", "Feuchteanstieg 5 Minuten", "0"),
        ("rate_15", "Anstieg der Luftfeuchtigkeit in 15 Minuten", "7"),
        ("tendency", "Feuchteänderung letzte Stunde", "9"),
        ("setpoint", "Sollwert Luftfeuchte", "74"),
        ("air_target", "Zielfeuchte", "72"),
        ("forecast", "Feuchteprognose", "81"),
        ("device_delta", "Differenz zur Außenluft", "14"),
        ("other", "Wohnmobil Luftfeuchte", "87"),
    ],
)
async def test_indoor_humidity(installed, key, label, value):
    h, entry, owner = installed
    rt = entry.runtime_data
    probe = create(h, "sensor", key, label, "Atelier", "humidity", "%", value)
    indoor = create(h, "sensor", "internal", "Raumfeuchte", "Atelier", "humidity", "%", "56")
    other = create(h, "sensor", "upper", "Raumfeuchte", "Dachstube", "humidity", "%", "62")
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [probe, indoor, other], "read_only")
    text = await dialogue(installed)("Wie feucht ist es im Atelier?")
    print(key, text)
    assert "56 %" in text and value + " %" not in text and "62 %" not in text, text
    assert "auffällig" not in text and not rt.provider.calls


async def test_internal_temperature(installed):
    h, entry, owner = installed
    rt = entry.runtime_data
    ids = [
        create(h, "sensor", f"probe_{n}", label, area, "temperature", "°C", str(val))
        for n, (label, area, val) in enumerate(
            [
                ("Raumtemperatur", "Atelier", 22),
                ("CPU Temperatur", "Atelier", 43),
                ("Außentemperatur", "Atelier", 12),
                ("Solltemperatur", "Atelier", 23),
                ("Raumtemperatur", "", 25),
                ("Raumtemperatur", "Nebenraum", 19),
            ]
        )
    ]
    await rt.catalog.rebuild()
    await grant(rt, owner.id, ids, "read_only")
    text = await dialogue(installed)("Wie warm ist es im Atelier?")
    print("temperature", text)
    assert "22 °C" in text and not any(v in text for v in ("43", "12", "23", "25", "19")), text
    assert not rt.provider.calls


@pytest.mark.parametrize("line", ["Und wie feucht?", "Und wie feucht ist es dort?"])
async def test_warmest_then_humidity(installed, line):
    h, entry, owner = installed
    rt = entry.runtime_data
    ids = []
    for i, (room, temp, hum) in enumerate([("Atelier", 24, 53), ("Empore", 19, 62)]):
        ids.append(create(h, "sensor", f"t_{i}", "Lufttemperatur", room, "temperature", "°C", str(temp)))
        ids.append(create(h, "sensor", f"h_{i}", "Luftfeuchte", room, "humidity", "%", str(hum)))
    await rt.catalog.rebuild()
    await grant(rt, owner.id, ids, "read_only")
    ask = dialogue(installed)
    first = await ask("Welcher Raum ist am wärmsten?")
    assert "Atelier" in first and "24" in first, first
    reply = await ask(line)
    print(first, line, reply)
    clarify = "?" in reply and "Atelier" in reply and "feucht" in reply.casefold()
    assert "62 %" not in reply and ("53 %" in reply or clarify), reply
    assert not rt.provider.calls


@pytest.mark.parametrize("installed", ["recorder"], indirect=True)
@pytest.mark.parametrize(
    "follow",
    [
        "Und der höchste Wert gestern?",
        "Was war der höchste Wert gestern?",
        "Und der Höchstwert gestern?",
        "Wie hoch war CO₂ gestern maximal?",
    ],
)
async def test_change_only_aggregation(installed, follow):
    h, entry, owner = installed
    rt = entry.runtime_data
    db = await start(h)
    today = datetime.now(get_default_time_zone()).replace(hour=0, minute=0, second=0, microsecond=0)
    ids = []
    for n, (kind, unit, label, values) in enumerate(
        [
            ("carbon_dioxide", "ppm", "Raumluft", ["460", "600", "900", "790"]),
            ("temperature", "°C", "Raumtemperatur", ["18", "20", "22", "21"]),
        ]
    ):
        with patch.object(er, "utcnow", return_value=datetime.now(UTC) - timedelta(days=6)):
            key = create(
                h, "sensor", f"archive_{n}", label, "Atelier", kind, unit, "403" if n == 0 else "17"
            )
        ids.append(key)
        for hours, value in zip((50, 25, 12, 0), values, strict=True):
            h.states.async_set(
                key,
                value,
                {"device_class": kind, "unit_of_measurement": unit},
                timestamp=(today - timedelta(hours=hours)).timestamp(),
            )
    await db.async_block_till_done()
    await rt.catalog.rebuild()
    await grant(rt, owner.id, ids, "read_only")
    rt.settings.update(diagnostic_trace=True)
    ask = dialogue(installed)
    first = await ask("Wie hoch war CO₂ gestern im Durchschnitt?")
    print("mean", first)
    assert "750 ppm" in first, first
    high = await ask(follow)
    print(follow, high)
    assert "900 ppm" in high and "12:00" in high, high
    when = await ask("Und wann war das?")
    assert "12:00" in when and not rt.traces[-1][1].get("recorder_called"), when
    now = await ask("Und heute?")
    print("today", now)
    assert "Maximum" in now and "790 ppm" in now and f"({today:%d.%m.%Y} 00:00" in now, now
    temp = await ask("Wie warm war es gestern im Atelier?")
    assert "21 °C" in temp, temp
    previous = await ask("Und vorgestern?")
    print("previous", previous)
    assert "18,08 °C" in previous and "ppm" not in previous and not rt.provider.calls, previous
