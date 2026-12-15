"""Development dialogues outside the holdout. Run explicitly with pytest -qs tests/probe_personal_023.py."""

from copy import deepcopy

import pytest
from test_v014 import lamp
from test_v021_devices import dialogue
from test_v022_personal import add_sensor, household


async def test_device_switch_and_topic_change(installed):
    h, _, _ = installed
    rt, _, phone, _, _, _, ask = await household(installed)
    add_sensor(h, phone, "battery_state", "Battery state", "charging")
    add_sensor(h, phone, "charger_type", "Charger type", "usb")
    await rt.catalog.rebuild()
    for question, wanted in (
        ("Wie voll ist Handy?", "71 %"),
        ("Was kannst du mir alles über mein Handy sagen?", "Ladeart"),
        ("Wird es gerade geladen?", "wird geladen"),
        ("Womit wird es geladen?", "USB"),
        ("Wie voll ist mein Tablet?", "39 %"),
        ("Was kannst du darüber alles sagen?", "Basalt"),
        ("Welche Werte kannst du mir davon zeigen?", "39 %"),
    ):
        result = await ask(question)
        assert wanted in result, (question, result)
    await ask("Wie ist das Wetter?")
    assert "Basalt" not in await ask("Was kannst du darüber alles sagen?")
    text = await ask("Wie voll ist das Handy von meiner Schwester?")
    assert not any(token in text for token in ("Quarz", "Basalt", "71 %", "39 %"))
    assert not rt.provider.calls


async def remember(ask, rt, fact):
    before = len(rt.journal.data["facts"])
    await ask("Merke dir, dass " + fact)
    assert len(rt.journal.data["facts"]) == before
    await ask("Ja")
    assert len(rt.journal.data["facts"]) == before + 1


async def test_note_and_deletion_survive_reload(installed):
    h, entry, _ = installed
    rt, _, calls, ask = await lamp(installed)
    await remember(ask, rt, "mein Glücksstein ein Rubin ist")
    await remember(ask, rt, "mein Lieblingsobst die Aprikose ist")
    assert "Rubin" in await ask("Weißt du noch, wie mein Glücksstein heißt?")
    await ask("Vergiss mein Lieblingsobst nicht")
    assert "Aprikose" in await ask("Was ist mein Lieblingsobst?")
    await ask("Vergiss mein Lieblingsobst")
    assert len(rt.journal.data["facts"]) == 1
    assert not rt.provider.calls and not calls
    assert await h.config_entries.async_reload(entry.entry_id)
    again = dialogue(installed, "after-reload")
    assert "Rubin" in await again("Wie heißt mein Glücksstein?")
    assert "keine bestätigte" in await again("Was ist mein Lieblingsobst?")
    assert not entry.runtime_data.provider.calls and not calls


@pytest.mark.parametrize(
    ("fact", "question", "value"),
    [
        ("ich am liebsten Oolong trinke", "Was trinke ich am liebsten?", "Oolong"),
        ("mein Lieblingsobst die Aprikose ist", "Welches Obst mag ich am liebsten?", "Aprikose"),
    ],
)
async def test_preference_paraphrase(installed, fact, question, value):
    rt, _, calls, ask = await lamp(installed)
    await remember(ask, rt, fact)
    result = await ask(question)
    assert not calls and not rt.provider.calls
    assert value in result, result


async def test_delete_just_one_preference(installed):
    rt, _, calls, ask = await lamp(installed)
    await remember(ask, rt, "mein Lieblingsobst die Aprikose ist")
    await remember(ask, rt, "meine Lieblingsinsel Föhr ist")
    before = deepcopy(rt.journal.data["facts"])
    await ask("Vergiss nicht, welches Obst ich am liebsten mag")
    assert rt.journal.data["facts"] == before
    text = await ask("Vergiss bitte, welches Obst ich am liebsten mag")
    assert not rt.provider.calls and not calls
    expected = {key: row for key, row in before.items() if "Föhr" in row["text"]}
    assert len(expected) == 1 and rt.journal.data["facts"] == expected, text


async def test_named_countdown_pronoun_chain(installed):
    rt, _, calls, ask = await lamp(installed)
    rt.settings.update(everyday=True, jobs=True, diagnostic_trace=True)
    await ask("Timer für zwei Minuten für meine Orchideen")
    (key,) = rt.db.jobs
    assert rt.db.jobs[key]["name"] == "Orchideen"
    due = rt.db.jobs[key]["due"]
    assert "Orchideen" in await ask("Wie viel Zeit habe ich noch?")
    await ask("Verlängere ihn um eine Minute")
    assert list(rt.db.jobs) == [key] and abs(rt.db.jobs[key]["due"] - due - 60) < 1
    reply = await ask("Kannst du ihn pausieren?")
    assert list(rt.db.jobs) == [key] and rt.db.jobs[key]["status"] == "paused", reply
    await ask("Setz ihn wieder fort")
    assert list(rt.db.jobs) == [key] and rt.db.jobs[key]["status"] == "active"
    before = deepcopy(rt.db.jobs)
    await ask("Bitte nicht abbrechen")
    assert rt.db.jobs == before and not rt.journal.data["receipts"]
    await ask("Ich brauche den Timer nicht mehr, lösche ihn bitte")
    assert not rt.db.jobs and key in rt.journal.data["receipts"]
    assert not calls and not rt.provider.calls
