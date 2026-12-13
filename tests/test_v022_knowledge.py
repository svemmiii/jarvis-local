"""X16, X19 and X21. Assert actual model boundaries and comparison results."""

import pytest
from test_history import payload
from test_household import create, grant
from test_v014 import lamp
from test_v021_devices import dialogue
from test_v021_homes import converse

from custom_components.friday_local.history import quantity, reported_difference


def model(rt, answers):
    rt.settings.update(local_url="http://127.0.0.1", local_model="fixture", diagnostic_trace=True)
    rt.provider.health_supported = False
    calls = []

    async def server(base, path, token, body, timeout):
        calls.append(body["messages"])
        return payload(answers[len(calls) - 1])

    rt.provider.request = server
    return calls


async def test_units_and_ellipses(installed):
    hass, entry, user = installed
    ask = dialogue(installed)
    calls = model(entry.runtime_data, ["Eine Einheit fehlt."])
    assert "86400 Sekunden" in await ask("Wie viele Sekunden hat ein Tag?")
    assert "604800 Sekunden" in await ask("Und eine Woche?")
    assert "180 Sekunden" in await ask("Und drei Minuten?")
    assert "120 Minuten" in await ask("2 Stunden in Minuten")
    assert "10080 Minuten" in await ask("Und eine Woche?")
    for text, value in (("How many seconds are in a day?", "86400"), ("And a week?", "604800")):
        assert value in await converse(hass, entry, user, "en", text, "conversion")
    assert not calls
    await ask("Hallo")
    assert "10080" not in await ask("Und eine Woche?")


async def test_number_context(installed):
    rt, eid, log, ask = await lamp(installed)
    calls = model(rt, ["Der Nordturm ist 1.274,75 Meter hoch.", "Der Südturm ist 952 m hoch."])
    await ask("Wie hoch ist der Nordturm?")
    await ask("Wie hoch ist der Südturm?")
    line = await ask("Wiviel weniger ist das?")
    assert "322,75 m" in line and "rund 323 m" in line and "Nordturm" in line, line
    assert len(calls) == 2 and not log
    assert rt.traces[-1][1]["model_calls"] == 0


@pytest.mark.parametrize(
    ("a", "b", "expect"),
    [
        ("Die Strecke ist 2,5 km lang.", "Der Pfad ist 1500 m lang.", "1000 m"),
        ("Das Paket ist 2 kg schwer.", "Die Kiste wiegt 3000 g.", "1000 g"),
        ("Der Inhalt hat 19 %.", "Der Rest hat 14 %.", "5 Prozentpunkte"),
        ("Der Ofen ist etwa 33 °C warm.", "Der Topf ist 18 °C warm.", "15 °C"),
        ("Das Tal ist 2 km breit.", "Der Turm ist 175 m hoch.", None),
        ("Die Spule hat 23 W.", "Der Stab ist 30 cm lang.", None),
        ("Der Turm ist 14 oder 15 m hoch.", "Die Säule ist 4 m hoch.", None),
    ],
)
async def test_quantities(installed, a, b, expect):
    msg = installed[1].runtime_data.messages("de")
    got = reported_difference("Was ist der Unterschied?", [("?", a), ("?", b)], msg)
    if expect:
        assert got and expect in got, (got, quantity("?", a, "de"))
    else:
        assert got is None


async def test_creative_revision_not_a_command(installed):
    rt, eid, log, ask = await lamp(installed)
    replies = [
        "Im Baum wohnte ein Igel.",
        "Der Igel hatte nun fünf Augen.",
        "Mit fünf Augen entdeckte der Igel den Mond.",
    ]
    calls = model(rt, replies)
    for i, request in enumerate(
        [
            "Schreib eine Geschichte von einem Igel",
            "Sorg dafür dass der Igel 5 Augen hat",
            "Wie geht die Geschichte weiter?",
        ]
    ):
        line = await ask(request)
        assert replies[i] in line, (request, line)
        assert len(calls) == i + 1
        if i:
            assert replies[i - 1] in str(calls[i])
    assert not log


async def test_causal_explanation_does_not_read_window(installed):
    h, entry, user = installed
    rt = entry.runtime_data
    probe = create(
        h, "binary_sensor", "north", "Privater Fensterkontakt", "Galerie", kind="window", value="on"
    )
    await rt.catalog.rebuild()
    await grant(rt, user.id, [probe])
    calls = model(rt, ["Luft kühlt an der Scheibe ab, dabei kondensiert Wasserdampf."])
    line = await dialogue(installed)("Warum bildet sich Kondenswasser am Fenster?")
    assert "kondensiert" in line and len(calls) == 1, line
    assert "Privater" not in str(calls) and probe not in str(calls)


async def test_habit_list_separate_from_preference(installed):
    rt, eid, log, ask = await lamp(installed)
    calls = model(rt, [])
    await ask("Merke dir dass ich kurze Antworten möchte")
    await ask("ja")
    line = await ask("Was hast du über meine Gewohnheiten gespeichert?")
    assert "keine" in line and "Gewohnheiten" in line and "Antworten" not in line, line
    assert not calls and not log
