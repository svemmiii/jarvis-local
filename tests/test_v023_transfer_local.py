"""Probe fresh readings, protected subjects, a scoped timer veto and local fractions."""

from copy import deepcopy

import pytest
from test_v014 import lamp
from test_v022_interpreter import selection
from test_v022_unit_dialog import session
from test_v023_meaning import ON, server
from test_v023_opening_dialog import contacts


@pytest.mark.parametrize("prep", ["zu meinem", "zu meinen", "über meinen", "zu meiner"])
async def test_personal_cases(installed, prep):
    rt, _, calls, ask = await lamp(installed)
    request = server(rt, selection(ON))
    await ask("Merke dir bitte, dass mein Lieblingsduft Jasmin ist.")
    await ask("Ja")
    question = f"Was weißt du denn noch {prep} Lieblingsduft?"
    assert "Jasmin" in await ask(question)
    await ask("Vergiss meinen Lieblingsduft.")
    assert not rt.journal.data["facts"]
    assert "keine bestätigte" in await ask(question)
    assert not request.called and not calls and not rt.paid.calls


@pytest.mark.parametrize(
    "label",
    [
        "Wetter",
        "Lieblingswort und meinen Wohnort",
        "ganz besonders langen und mehrdeutigen persönlichen Begriff",
    ],
)
async def test_no_prose_for_rejected_subject(installed, label):
    rt, _, calls, ask = await lamp(installed)
    request = server(rt, selection(ON))
    await ask(f"Was weißt du noch alles zu meinem {label}?")
    assert not request.called and not calls and not rt.paid.calls


@pytest.mark.parametrize("purpose", ["Reis", "Kaffee"])
async def test_preceding_purpose_and_veto(installed, purpose):
    rt, _, calls, ask = await lamp(installed)
    rt.settings.update(everyday=True, jobs=True)
    await ask(f"Stell für den {purpose} bitte einen Timer auf sieben Minuten.")
    (key,) = rt.db.jobs
    assert rt.db.jobs[key]["name"] == purpose
    assert "7 Minuten" in await ask("Wie lange läuft der denn noch?")
    before = deepcopy(rt.db.jobs)
    stamp = session(installed).refs["reviewed_timer"][0]
    assert "unverändert" in await ask(f"Den Timer für den {purpose} auf keinen Fall stoppen.")
    assert session(installed).refs["reviewed_timer"][0] == stamp
    assert rt.db.jobs == before and not rt.journal.data["receipts"]
    await ask("Ich brauch den nicht mehr, brich ihn bitte ab.")
    assert not rt.db.jobs and rt.journal.data["receipts"][key]["status"] == "cancelled"
    assert "keine Timer" in await ask("Hab ich aktuell einen Timer laufen?")
    assert not calls and not rt.provider.calls


@pytest.mark.parametrize("mismatch", ["other", "second"])
async def test_veto_does_not_create_new_reference(installed, mismatch):
    rt, _, calls, ask = await lamp(installed)
    rt.settings.update(everyday=True, jobs=True)
    if mismatch == "second":
        await ask("Stell einen Timer auf neun Minuten.")
    await ask("Stell für den Reis bitte einen Timer auf sieben Minuten.")
    await ask("Wie lange läuft der Reis Timer noch?")
    before = deepcopy(rt.db.jobs)
    assert len(before) == (1 if mismatch == "other" else 2)
    noun = "Tee" if mismatch == "other" else "Reis"
    await ask(f"Den Timer für den {noun} bitte nicht stoppen.")
    await ask("Ich brauch den nicht mehr, brich ihn bitte ab.")
    assert rt.db.jobs == before and not calls and not rt.journal.data["receipts"]


async def test_observe_current_openings(installed):
    rt, left, _, _, ask = await contacts(installed)
    assert "Dachfenster" in await ask("Welche Fenster stehen offen?")
    rt.hass.states.async_set(left, "off", dict(rt.hass.states.get(left).attributes))
    assert "ein Fenster" in await ask("Ist gerade noch eins davon offen?")
    assert "geschlossen" in await ask("Meldet das Dachfenster noch offen?")
    assert not rt.provider.calls and not rt.planner.tasks


async def test_fraction_options_do_not_choose_a_result(installed):
    rt, _, calls, ask = await lamp(installed)
    request = server(rt, selection(ON))
    assert "45 Minuten" in await ask("Könntest du mir eine Dreiviertelstunde in Minuten umrechnen?")
    assert "40" in await ask("Was ergibt fünf mal acht?")
    answer = await ask("Und davon die Hälfte oder das Doppelte?")
    assert "Rechenoperation" in answer and "20" not in answer and "80" not in answer
    assert not request.called and not calls
