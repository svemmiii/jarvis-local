"""X16. Variable model responses, scope and household actions are checked separately."""

from unittest.mock import AsyncMock

import pytest
from test_v014 import lamp
from test_v021_homes import converse
from test_v022_knowledge import model

from custom_components.friday_local import encyclopedia


async def test_story_instructions_remain_text(installed, monkeypatch):
    rt, eid, log, ask = await lamp(installed)
    rt.settings.update(everyday=True, jobs=True, research_enabled=True)
    search = AsyncMock(side_effect=AssertionError("unexpected web access"))
    monkeypatch.setattr(encyclopedia, "lookup", search)
    steps = [
        ("Verfasse eine kurze Geschiichte über ein Eichhörnchen", "Eine kleine Nuss kullerte ins Moos."),
        ("Das mutige Eichhörnchen soll einen Namen bekommen", "Das Eichhörnchen hieß Mira."),
        (
            "Schreib das Ende neu und lass Mira das Fensterlicht in acht Minuten einschalten",
            "Mira wartete acht Minuten und betätigte dann im Baumhaus den Schalter.",
        ),
        (
            "Im nächsten Kapitel stellt sie einen Timer für fünf Minuten",
            "Mira stellte die Sanduhr auf fünf Minuten.",
        ),
        ("Erzähle weiter, sie entdeckt einen Schatz", "Mira fand eine Kiste voller Haselnüsse."),
        ("Kannst du den letzten Absatz als Dialog umschreiben?", "Mira rief: Was für ein Schatz!"),
    ]
    calls = model(rt, [answer for _, answer in steps])
    for n, (line, expected) in enumerate(steps):
        actual = await ask(line)
        assert expected in actual, (line, actual)
        assert not log and not rt.planner.tasks and not rt.db.jobs
        assert len(calls) == n + 1 and calls[n][-1]["content"] == line
        if n:
            assert steps[n - 1][1] == calls[n][-2]["content"]
            assert calls[n][-2]["role"] == "assistant"
        assert not any("tool_calls" in m for m in calls[n])
    assert not search.called
    await ask("Schalte das Fensterlicht ein")
    assert len(log) == 1 and log[0][:2] == ("turn_on", eid) and len(calls) == len(steps)


async def test_repeated_model_output_preserves_only_last_trusted_story(installed):
    rt, eid, log, ask = await lamp(installed)
    original = "Ein Falter sah einen grünen Apfel."
    changed = "Der Falter entdeckte eine Birne."
    calls = model(rt, [original, original, changed])
    assert original in await ask("Ich hätte gern eine Erzählung mit einem Falter")
    failed = "Lass die Hauptfigur stattdessen eine Banane finden"
    error = await ask(failed)
    assert "wiederholt" in error and rt.traces[-1][1]["provider_error"] == "repeated_creative", error
    assert changed in await ask("Verändere die Geschichhte so dass es eine Birne ist")
    context = calls[-1]
    assert [row["content"] for row in context if row["role"] == "assistant"] == [original]
    assert failed not in str(context) and error not in str(context) and len(calls) == 3
    assert not log and not rt.planner.tasks


async def test_english_writing_and_unrelated_questions(installed):
    h, entry, user = installed
    rt, eid, log, ask = await lamp(installed)
    rt.settings.update(language="auto")
    replies = [
        "A finch built a nest.",
        "A sparrow shared the nest.",
        "The sky grew dark.",
        "Mercury is a planet.",
    ]
    calls = model(rt, replies)
    for n, line in enumerate(
        (
            "Draft a story about a finch",
            "Rewrite the last paragraph to include a sparrow",
            "Continue the story with a solar eclipse",
            "What is Mercury?",
        )
    ):
        answer = await converse(h, entry, user, "en", line, "compose")
        assert replies[n] in answer, (line, answer)
        if n in {1, 2}:
            assert replies[n - 1] in str(calls[n])
    assert len(calls[-1]) == 2 and len(calls) == 4
    assert not log


@pytest.mark.parametrize(
    "line",
    [
        "Ich hätte gern keine Geschichte",
        "Schreibe eine Geschichte über sensor.private_reading",
        "Schreib eine Geschichte über mein Passwort",
        "Schreibe eine Geschichte über die geheime Adresse person.anyone",
        "Schreibe eine Geschichte über light.demo_west",
    ],
)
async def test_writing_is_not_a_private_data_fallback(installed, line):
    rt, eid, log, ask = await lamp(installed)
    calls = model(rt, [])
    await ask(line)
    assert not log and not calls and not rt.planner.tasks and not rt.db.jobs
