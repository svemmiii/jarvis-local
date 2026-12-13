"""X12/X13. Omitted possessives must not redirect a stranger's question to my phone."""

from unittest.mock import AsyncMock

import pytest
from test_v020 import fixture_device
from test_v021_devices import dialogue
from test_v022_personal import household

from custom_components.friday_local.model import Rejected


async def test_plural_spacing_and_overview_disclosure(installed):
    rt, actor, phone, p, tablet, t, ask = await household(installed)
    for device, name, battery in (
        ("Tab lets", "Basalt", "39"),
        ("Hand ys", "Quarz", "71"),
        ("Smartph ones", "Quarz", "71"),
    ):
        result = await ask(f"Wie hoch ist der Akkustand meines {device}?")
        assert name in result and battery in result, result
    for request in (
        "Was für Messwerte kannst du von meinem Tablet lesen?",
        "Welche Werte kannst du zu meinem Handy abrufen?",
        "Was weißt du über das Tablet von mir?",
    ):
        result = await ask(request)
        assert "Akku" in result and "71" not in result and "39" not in result, result
    assert "71" in await ask("Gib mir die aktuellen Werte von meinem Handy")
    assert "39" in await ask("Wie viel Akku ist bei meinem Tblet übrig?")
    assert "71" in await ask("Und jetzt denselben Wert fürs Handy")
    assert "71" in await ask("Wie voll ist der Akku von meinem Hadny?")
    assert not rt.provider.calls


@pytest.mark.parametrize(
    "line",
    [
        "Und wie voll ist das Handy von meinem Nachbarn?",
        "Und wie voll ist Marias Smartphone?",
        "Und wie voll ist Alinas Tab let?",
        "Und wie voll ist Pauls Hnady?",
        "Und der Akkustand von meinem Bekannten?",
        "Und das Tablet von meiner Tante?",
        "Und der Akkustand von meinem Onkel?",
        "Was ist mit dem Handy von meinem Kollegen?",
        "Und wie voll ist das Tablet meiner Mitbewohnerin?",
        "Und ist Papas Handy geladen?",
        "And how full is my cousin's tablet?",
        "Was ist mit dem Tablet von der Kollegin?",
        "Und das Handy von meinem Mann?",
        "Und was ist mit meinem Tablet oder dem von meinem Bekannten?",
        "Was ist mit dem Handy von meinem Bruder?",
        "Und ist das Handy von meinem Opa am Ladekabel?",
    ],
)
async def test_foreign_followup_does_not_inherit_owner(installed, line):
    rt, actor, phone, p, tablet, t, ask = await household(installed)
    rt.settings.update(local_url="http://127.0.0.1", local_model="demo")
    rt.provider.request = AsyncMock(side_effect=Rejected("offline"))
    assert "71" in await ask("Wie voll ist mein Telefon?")
    result = await ask(line)
    assert all(x not in result for x in ("39", "71", "Quarz", "Basalt")), (line, result)
    rt.provider.request.assert_not_awaited()


async def test_open_selection_does_not_lend_ownership(installed):
    h, entry, user = installed
    rt, actor, phone, p, tablet, t, ask = await household(installed)
    await fixture_device(h, user.id, "Birke", "Phone", "52")
    await rt.catalog.rebuild()
    say = dialogue(installed, "owned-choice")
    first = await say("Wie voll ist mein Handy?")
    assert "Birke" in first and "Quarz" in first
    other = await say("Papas Handy")
    assert all(item not in other for item in ("71", "52", "Quarz", "Birke")), other
    assert "52" not in await say("Birke")
    await say("Wie voll ist mein Handy?")
    assert "52" in await say("Birke")
