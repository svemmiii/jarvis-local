"""X18. A frame cannot supply consent or override an original private spelling."""

from time import monotonic
from unittest.mock import AsyncMock

import pytest
from test_v014 import lamp
from test_v022_unit_dialog import session

from custom_components.friday_local import encyclopedia
from custom_components.friday_local.intents import clean


@pytest.mark.parametrize(
    ("text", "wanted"),
    [
        ("Suche einen Artikel bei Wikipedia zum Thema Kornblume", "kornblume"),
        ("Könntest du für mich im Internet nach Eisbär suchen?", "eisbaer"),
        ("Schlag den Begriff Löwenzahn im Netz nach", "loewenzahn"),
        ("Bitte recherchiere kurz das Thema Kanaren", "kanaren"),
        ("Was steht in Wikipedia über den Kleinen Bären?", "den kleinen baeren"),
        ("Lies mir den Wikipedia-Artikel über Goldregen", "goldregen"),
        ("Was sagt Wikipeida zum Thema Faltung?", "faltung"),
        ("Such im Netz nach dem Begriff Internetkunst", "internetkunst"),
        ("Search the web for information about quokkas", "quokkas"),
        ("Could you find the Wikipedia entry for marsupials?", "marsupials"),
        ("Find an article about Ammonites on Wikipedia", "ammonites"),
        ("Research the topic of Sapphires online", "sapphires"),
        ("Wie ist das Wetter?", None),
        ("Schalte das Internet ein", None),
        ("Suche den Thermostat", None),
        ("Suche online nicht nach Rotwein", None),
        ("Suche online nach Tau oder Eis", None),
        ("Find my phone", None),
        ("Wenn möglich suche bei Wikipedia nach Regen", None),
        ("Recherchiere " + "a" * 152, None),
        ("Recherchiere " + "ha " * 29, None),
    ],
)
def test_command_boundaries(text, wanted):
    from custom_components.friday_local.search_phrase import lookup_phrase

    assert lookup_phrase(clean(text)) == wanted


@pytest.mark.parametrize(
    "decision", ["nein", "ja", "ja?", "ja aber ohne Netz", "expired", "disabled", "renamed"]
)
async def test_literal_and_consent(installed, monkeypatch, decision):
    rt, _, log, ask = await lamp(installed)
    rt.settings.update(research_enabled=True)
    lookup = AsyncMock(return_value=("Sägefisch", "Ein Fisch. Eine Flosse.", 83))
    monkeypatch.setattr(encyclopedia, "lookup", lookup)
    out = await ask("Schlag bitte im Netz unter Sägefisch nach.")
    slot = session(installed).pending
    assert "sägefisch" in out.lower() and slot["type"] == "public_research", out
    assert slot["term"] == "sägefisch"
    lookup.assert_not_awaited()
    if decision == "expired":
        slot["expires"] = monotonic() - 1
    elif decision == "disabled":
        rt.settings.update(research_enabled=False)
    elif decision == "renamed":
        rt.settings.update(profile_name="Sägefisch")
    await ask("ja" if decision in {"disabled", "expired", "renamed"} else decision)
    await ask("ja")
    if decision == "ja":
        lookup.assert_awaited_once_with("sägefisch", "de")
    else:
        lookup.assert_not_awaited()
    assert not log and not rt.provider.calls


@pytest.mark.parametrize(
    "text",
    [
        "Recherche zu meinem Konto",
        "Recherchiere für mich das Wort Fensterlicht",
        "Suche online nach sensor.test",
        "Lies bei Wikipedia über dein Passwort nach",
        "Suche im Internet nach Baden 42",
        "Recherchiere für mich Lara",
        "Recherchiere das Wort Gastschlüssel",
        "Recherchiere nicht das Thema Amsel",
        "Recherchiere Amsel und schalte die Lampe an",
    ],
)
async def test_local_veto(installed, monkeypatch, text):
    rt, _, log, ask = await lamp(installed)
    rt.settings.update(research_enabled=True, profile_name="Lara")
    lookup = AsyncMock()
    monkeypatch.setattr(encyclopedia, "lookup", lookup)
    await ask(text)
    assert session(installed).pending.get("type") not in {"public_research", "public_status"}
    await ask("ja")
    await ask("ja")
    assert not log
    lookup.assert_not_awaited()


async def test_proper_name_keeps_second_question(installed, monkeypatch):
    rt, _, log, ask = await lamp(installed)
    rt.settings.update(research_enabled=True)
    lookup = AsyncMock()
    monkeypatch.setattr(encyclopedia, "lookup", lookup)
    await ask("Suche bei Wikipedia den Eintrag zu Lise Meitner")
    assert session(installed).pending["type"] == "public_status"
    await ask("ja")
    slot = session(installed).pending
    assert slot["type"] == "public_research" and slot["term"] == "lise meitner"
    await ask("nein")
    lookup.assert_not_awaited()
    assert not log
