"""Synthetic questions about existing data must stay local."""

import pytest
from test_v014 import lamp
from test_v022_interpreter import selection
from test_v022_personal import household
from test_v023_meaning import ON, server


@pytest.mark.parametrize(
    "subject,word", [("Lieblingsfarbe", "Indigo"), ("Testwort", "Linde"), ("Lieblingsziel", "Rom")]
)
@pytest.mark.parametrize("start", ["Was weißt du noch über", "Was weißt du denn zu"])
async def test_local_subject(installed, subject, word, start):
    rt, _, calls, ask = await lamp(installed)
    request = server(rt, selection(ON))
    prefix = "meine" if subject == "Lieblingsfarbe" else "mein"
    phrase = f"{prefix} {subject}"
    question = f"{start} {phrase}?"
    assert "keine bestätigte" in await ask(question)
    await ask(f"Merke dir bitte, dass {phrase} {word} ist.")
    await ask("Ja")
    assert word in await ask(question)
    await ask(f"Bitte vergiss {phrase}.")
    assert not rt.journal.data["facts"]
    assert "keine bestätigte" in await ask(question)
    assert not request.called and not calls and not rt.paid.calls


@pytest.mark.parametrize(
    "line",
    [
        "Wie siehts mit dem Tablett aus?",
        "Wie sieht’s denn mit meinem Tablet aus?",
        "Und wie schaut es mit dem iPad aus?",
    ],
)
async def test_scoped_device(installed, line):
    rt, _, _, _, _, _, ask = await household(installed)
    request = server(rt, selection(ON))
    assert "71 %" in await ask("Wie voll ist mein Handy?")
    assert "39 %" in await ask(line)
    assert not request.called and not rt.paid.calls


@pytest.mark.parametrize("line", ["Wie siehts mit dem Tablett aus?", "Wie schaut es mit dem iPad aus?"])
async def test_no_device_context(installed, line):
    rt, _, _, _, _, _, ask = await household(installed)
    request = server(rt, selection(ON))
    response = await ask(line)
    assert "39" not in response and "71" not in response and "Basalt" not in response, response
    assert not request.called and not rt.paid.calls, response


async def test_private_read_disabled(installed):
    rt, _, calls, ask = await lamp(installed)
    request = server(rt, selection(ON))
    await ask("Merke dir, dass mein Grußwort Abendrot ist.")
    await ask("Ja")
    assert len(rt.journal.data["facts"]) == 1
    rt.settings["memory_read"] = False
    for line in ("Was weißt du noch über mein Grußwort?", "Was ist mein Grußwrot?"):
        assert "Abendrot" not in await ask(line)
    assert not request.called and not rt.paid.calls and not calls
