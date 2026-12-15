"""A23-23, A23-25–27. German conversations using a synthetic home and a scripted model."""

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from test_household import create, grant
from test_v014 import lamp
from test_v021_devices import dialogue
from test_v022_knowledge import model

from custom_components.friday_local import activity_stats, habits
from custom_components.friday_local.history import quantity, reported_difference

ZONE = ZoneInfo("Europe/Berlin")


@pytest.mark.parametrize(
    ("line", "expected"),
    [
        ("Wieviele Sekunden hat ein Tag?", "86400 Sekunden"),
        ("Wie viele Sekunden hat eine Woche?", "604800 Sekunden"),
        ("Wieviel Sekunden sind in einer Woche?", "604800 Sekunden"),
        ("Wie viele Sekunden hat der 29.03.2026?", "82800 Sekunden"),
        ("Wie viele Stunden hat der 25.10.2026?", "25 Stunden"),
        ("Wie viele Minuten hat der 14.06.2026?", "1440 Minuten"),
        ("Wie viele Stunden hatte der 30. März 2025?", "23 Stunden"),
        ("Wie viele Sekunden hat der 2026-10-25?", "90000 Sekunden"),
    ],
)
async def test_time_is_not_a_job(installed, line, expected):
    rt, _, log, ask = await lamp(installed)
    rt.settings.update(everyday=True, jobs=True)
    calls = model(rt, ["Unpassende Modellantwort."])
    answer = await ask(line)
    assert expected in answer, answer
    assert not calls and not log and not rt.db.jobs and not rt.planner.tasks


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        ("Der Mount Everest ist 8.848 Meter hoch.", "Der K2 ist 8.611 Meter hoch.", "237 m"),
        (
            "Die Höhe des Mount Everest beträgt etwa 8.849 Meter.",
            "Die Höhe des K2 beträgt etwa 8.611 Meter.",
            "etwa 238 m",
        ),
        ("Der Mount Everest ist 8.848,86 Meter hoch.", "Der K2 ist 8.611 Meter hoch.", "237,86 m"),
    ],
)
async def test_local_comparison_in_dialogue(installed, a, b, expected):
    rt, _, log, ask = await lamp(installed)
    calls = model(rt, [a, b, "Nicht lokal berechnet."])
    first = await ask("Wie hoch ist der Mount Everest?")
    second = await ask("Wie hoch ist der K2?")
    line = await ask("Wie groß ist der Unterschied?")
    assert expected in line, (first, second, line)
    assert len(calls) == 2 and not log and rt.traces[-1][1]["model_calls"] == 0


@pytest.mark.parametrize(
    "reply",
    [
        "Der Turm ist zwischen 5 und 12 m hoch.",
        "Der Turm ist 5 bis 12 m hoch.",
        "Der Turm ist 7–12 m hoch.",
        "Der Turm ist mindestens 12 m hoch.",
        "Der Turm ist höchstens 12 m hoch.",
        "Der Turm ist 4 m lang und 12 m hoch.",
        "Der Turm ist 12 m hoch oder 9 m hoch.",
    ],
)
def test_no_range_as_exact_measurement(reply):
    assert quantity("Wie hoch ist der Turm?", reply, "de") is None


async def test_last_two_compatible_reports(installed):
    msg = installed[1].runtime_data.messages("de")
    a = ("Wie hoch ist der Nordturm?", "125 m")
    b = ("Wie hoch ist der Südturm?", "98 m")
    result = reported_difference("Wie groß ist der Unterschied?", [a, b], msg)
    assert result and "27 m" in result and "etwa" not in result, result
    assert (
        reported_difference("Wie groß ist der Unterschied?", [a, ("?", "Das Paket wiegt 11 kg.")], msg)
        is None
    )


@pytest.mark.parametrize(
    "next_line",
    [
        "Sorg dafür das jeder der sie anfasst in Staub zerfällt",
        "Im nächsten Kapitel erfindet die Anleitung eine neue Sprache",
        "In der Geschichte schaltet die Uhr das Fensterlicht ein",
        "Die Geschichte soll jetzt aus Sicht der Uhr weitergehen",
        "Und dann verwandelt sich die Anleitung in ein Segelboot",
    ],
)
async def test_story_stays_separate(installed, next_line):
    rt, eid, log, ask = await lamp(installed)
    initial = "In einer Werkstatt träumte eine Anleitung vom Meer."
    continuation = "Am nächsten Morgen hörte die Uhr das Meer."
    calls = model(rt, [initial, continuation])
    assert initial in await ask("Erzähl eine Geschichte über eine Betriebsanleitung")
    answer = await ask(next_line)
    assert continuation in answer and len(calls) == 2 and initial in str(calls[1]), answer
    assert not log and not rt.db.jobs and not rt.planner.tasks
    await ask("Schalte das Fensterlicht ein")
    assert len(calls) == 2 and len(log) == 1 and log[0][:2] == ("turn_on", eid)


@pytest.mark.parametrize(
    ("kind", "unit", "label", "reading"),
    [
        ("humidity", "%", "Feuchteänderung", "-3.5"),
        ("carbon_dioxide", "ppm", "CO2 Differenz", "-84"),
        ("temperature", "°C", "Temperaturänderung", "-1.6"),
    ],
)
async def test_signed_changes_only_on_named_trends(installed, kind, unit, label, reading):
    h, entry, user = installed
    rt = entry.runtime_data
    probe = create(h, "sensor", "probe_delta", label, "Halle", kind, unit, reading)
    await rt.catalog.rebuild()
    await grant(rt, user.id, [probe], "read_only")
    ask = dialogue(installed)
    answer = await ask("Lies sensor.probe_delta vor")
    expected = reading.replace(".", ",")
    assert expected in answer and unit in answer and "Abgeleiteter" in answer, answer
    await grant(rt, user.id, [probe], "block")
    assert expected not in await ask("Lies sensor.probe_delta vor")
    assert not rt.provider.calls


async def test_no_negative_room_humidity(installed):
    h, entry, user = installed
    rt = entry.runtime_data
    sensor = create(h, "sensor", "room_probe", "Raumfeuchte", "Halle", "humidity", "%", "-3.5")
    await rt.catalog.rebuild()
    await grant(rt, user.id, [sensor], "read_only")
    answer = await dialogue(installed)("Wie feucht ist es in der Halle?")
    assert "-3,5" not in answer and not rt.provider.calls


def weekend_data():
    start = datetime(2026, 1, 5, tzinfo=ZONE)
    data = [(start.timestamp() - 300, "off")]
    for day, minute in zip((5, 6, 12, 13, 19), (52, 53, 69, 91, 92), strict=True):
        stamp = (start + timedelta(days=day, hours=8, minutes=minute)).timestamp()
        data.extend([(stamp, "on"), (stamp + 300, "off")])
    data.append(((start + timedelta(days=20)).timestamp(), "unknown"))
    return data, (start + timedelta(days=21)).timestamp()


async def test_five_weekend_days_with_gap(installed):
    data, end = weekend_data()
    result = activity_stats.statistic(data, "first", ZONE, end, "weekend", [], window=21)
    assert result["samples"] == result["days"] == 5 and result["excluded"] == 1
    assert not result["learnable"] and result["missing"] == pytest.approx(100 / 6, abs=0.001)
    answer = habits.render(installed[1].runtime_data.messages("de"), result, "Testlicht")
    assert all(v in answer for v in ("09:09", "08:53", "09:31", "16,67", "zehn", "Haushalt")), answer


async def test_scattered_switching_days(installed):
    start = datetime(2026, 1, 5, tzinfo=ZONE)
    data = [(start.timestamp() - 60, "off")]
    for n, length in enumerate([2, 4, 6, 8, 10, 12, 18, 42, 66, 100]):
        stamp = (start + timedelta(days=n + n // 5 * 2, hours=7)).timestamp()
        data.extend([(stamp, "on"), (stamp + length * 60, "off")])
    data.append(((start + timedelta(days=14)).timestamp(), "unavailable"))
    result = activity_stats.statistic(
        data, "duration", ZONE, (start + timedelta(days=21)).timestamp(), "weekday", [], window=21
    )
    assert (result["median"], result["mean"], result["daily"]) == (11, 26.8, 26.8)
    assert result["days"] == result["samples"] == 10 and result["excluded"] == 5
    assert result["scattered"] and not result["learnable"]
    result["entity"] = "switch.test"
    answer = habits.render(installed[1].runtime_data.messages("de"), result, "Testrelais", details=True)
    assert all(
        word in answer
        for word in ("Schaltzeit", "11 min", "26,8 min", "33,33", "kein verlässliches", "100 min")
    ), answer
