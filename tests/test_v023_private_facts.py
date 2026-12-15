"""A polite personal statement must never become input to free-form prose."""

import pytest
from test_v014 import lamp
from test_v022_interpreter import selection
from test_v022_unit_dialog import session
from test_v023_meaning import ON, server

REQUEST = "Kannst du dir bitte merken, dass meine Lieblingsfrucht Birne ist?"


@pytest.mark.parametrize("intro", ["Kannst du dir bitte", "Würdest du dir", "Könntest du bitte dir"])
@pytest.mark.parametrize("consent", ["Ja", "Ja, mach das."])
async def test_local_fact_cycle(installed, intro, consent):
    rt, _, calls, ask = await lamp(installed)
    request = server(rt, selection(ON))
    assert "Birne" in await ask(f"{intro} merken, dass meine Lieblingsfrucht Birne ist?")
    assert not rt.journal.data["facts"] and session(installed).pending["type"] == "remember"
    await ask(consent)
    assert len(rt.journal.data["facts"]) == 1
    assert "Birne" in await ask("Was ist denn meine Lieblingsfrcuht?")
    assert "Birne" in await ask("Wie lautet denn meine Lieblingsfrucht?")
    for line in (
        "Vergiss meine Lieblingsfrcuht wieder.",
        "Vergiss meine Lieblingsfrucht nicht wieder.",
        "Vergiss meine Lieblingsfrucht wieder?",
    ):
        await ask(line)
        assert len(rt.journal.data["facts"]) == 1
    await ask("Vergiss meine Lieblingsfrucht wieder.")
    assert not rt.journal.data["facts"]
    assert "keine bestätigte" in await ask("Wie lautet denn meine Lieblingsfrucht?")
    assert not calls and not request.called and not rt.paid.calls


@pytest.mark.parametrize(
    "bad",
    [
        "Kannst du dir merken, dass mein Passwort Test ist?",
        "Kannst du dir merken, dass meine Lieblingsfarbe Rot ist und das Licht anmachen?",
        "Kannst du dir bitte nicht merken, dass meine Lieblingsfarbe Blau ist?",
        "Würdest du dir merken, dass mein Timer Grün ist?",
        "Könntest du dir den Inhalt merken?",
        "Kannst du dir merken, wie meine Lieblingsfarbe heißt?",
        "Was ist denn mein Lieblingswort oder meine Lieblingszahl?",
        "Wie lautet denn meine Lieblingsfarbe auf dem Bild von gestern noch mal?",
    ],
)
async def test_unresolved_fact_never_goes_to_prose(installed, bad):
    rt, _, calls, ask = await lamp(installed)
    request = server(rt, selection(ON))
    await ask(bad)
    assert not session(installed).pending
    await ask("Ja")
    assert not rt.journal.data["facts"] and not calls and not request.called and not rt.paid.calls


@pytest.mark.parametrize(
    "reply",
    [
        "Ja, mach das?",
        "„Ja, mach das.“",
        "Ja, mach das nicht",
        "Nein",
        "Ja, mach das und schalte das Licht ein",
    ],
)
async def test_no_implicit_consent(installed, reply):
    rt, _, calls, ask = await lamp(installed)
    await ask(REQUEST)
    await ask(reply)
    await ask("Ja")
    assert not rt.journal.data["facts"] and not calls


@pytest.mark.parametrize("change", ["disabled", "revoked", "revision", "expired"])
async def test_confirmation_must_still_be_valid(installed, change):
    rt, _, calls, ask = await lamp(installed)
    await ask(REQUEST)
    if change == "revoked":
        rt.rights_revision += 1
    elif change == "disabled":
        rt.settings["memory_write"] = False
    elif change == "revision":
        rt.journal.data["revision"] = "changed-after-preview"
    else:
        session(installed).pending["expires"] = 0
    await ask("Ja, mach das.")
    assert not calls and not rt.journal.data["facts"]


@pytest.mark.parametrize(
    "other", ["meine Lieblingsfrucht wieder ist Apfel", "meine Lieblingsfrucht ist Apfel"]
)
async def test_literal_longer_key_and_duplicates_block_deletion(installed, other):
    rt, _, calls, ask = await lamp(installed)
    await ask(REQUEST)
    await ask("Ja")
    await ask(f"Merke dir, dass {other}.")
    await ask("Ja")
    assert len(rt.journal.data["facts"]) == 2
    await ask("Vergiss meine Lieblingsfrucht wieder.")
    await ask("Ja")
    assert not calls and len(rt.journal.data["facts"]) == 2
