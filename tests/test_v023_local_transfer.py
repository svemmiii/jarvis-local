"""Fresh sensor answers, exact writes, arithmetic context and negative memory intent."""

from copy import deepcopy

import pytest
from test_household import create, grant
from test_v014 import lamp
from test_v022_interpreter import selection
from test_v022_unit_dialog import session
from test_v023_framed_light import setup
from test_v023_meaning import ON, server
from test_v023_opening_dialog import contacts


@pytest.mark.parametrize("domain", ["switch", "light"])
@pytest.mark.parametrize("verb", ["Könntest du", "Kannst du", "Würdest du"])
async def test_literal_beneficiary_and_report(installed, domain, verb):
    rt, eid, calls, ask = await setup(installed, domain=domain)
    request = server(rt, selection(ON))
    assert "ausgeschaltet" in await ask("Ich will wissen, ob das Leselicht aus ist.")
    assert not calls
    assert "eingeschaltet" in await ask(f"{verb} mir das Leselicht jetzt einschalten?")
    rt.hass.states.async_set(eid, "off", dict(rt.hass.states.get(eid).attributes))
    assert "ausgeschaltet" in await ask("Ich möchte wissen, ob das Leselicht an ist.")
    assert "nichts geschaltet" in await ask("Dann lass es bitte aus.")
    reply = await ask("Soll ich es aus oder doch an lassen?")
    assert "an oder aus" in reply, reply
    assert not session(installed, "framed").pending
    await ask("Ja")
    assert [row[:2] for row in calls] == [("turn_on", eid)]
    assert not request.called and not rt.paid.calls and not rt.planner.tasks


@pytest.mark.parametrize(
    "bad",
    [
        "Könntest du mir das Leselicht jetzt nicht einschalten?",
        "Könntest du mir das Leselicht jetzt einschalten oder ausschalten?",
        "Könntest du mir das Leselicht jetzt einschalten, wenn es regnet?",
        "Ich will wissen, ob das Leselicht jetzt an ist und schalte es dann ein.",
        "Ich möchte wissen, ob du das Leselicht jetzt einschalten kannst.",
        "„Könntest du mir das Leselicht jetzt einschalten?“",
    ],
)
async def test_no_inferred_switch(installed, bad):
    rt, eid, calls, ask = await setup(installed)
    await ask(bad)
    await ask("Ja")
    assert rt.hass.states.is_state(eid, "off") and not calls and not rt.planner.tasks and not rt.db.jobs


@pytest.mark.parametrize("mode", ["label", "duplicate", "revoke"])
async def test_target_guard(installed, mode):
    rt, eid, calls, ask = await setup(installed, duplicate=mode == "duplicate")
    if mode == "label":
        create(rt.hass, "switch", "exact", "Leselicht Jetzt", "Keller")
        await rt.catalog.rebuild()
    if mode == "revoke":
        await grant(rt, installed[2].id, [eid], "block")
    result = await ask("Könntest du mir das Leselicht jetzt einschalten?")
    await ask("Ja")
    assert rt.hass.states.is_state(eid, "off") and not calls, result


@pytest.mark.parametrize(
    "question",
    [
        "Kannst du mal schauen, ob die Schibeetür auf ist?",
        "Könntest du mal nachschauen, ob die Schiebetür geschlossen ist?",
        "Die Schiebetür ist also zu?",
    ],
)
async def test_contact_fresh(installed, question):
    rt, _, right, _, ask = await contacts(installed)
    request = server(rt, selection(ON))
    assert "Schiebetür meldet offen" in await ask(question)
    rt.hass.states.async_set(right, "off", dict(rt.hass.states.get(right).attributes))
    assert "Schiebetür meldet geschlossen" in await ask(question)
    dialog = session(installed)
    assert not dialog.ids and not dialog.pending
    assert not request.called and not rt.paid.calls and not rt.db.jobs and not rt.planner.tasks


@pytest.mark.parametrize(
    "change", ["blocked", "exact", "ambiguous", "missing", "stale", "removed", "unavailable"]
)
async def test_contact_conflict(installed, change):
    rt, _, right, _, ask = await contacts(installed)
    owner = installed[2]
    h = rt.hass
    if change in {"exact", "ambiguous"}:
        create(
            h,
            "binary_sensor",
            "second",
            "Schibeetür" if change == "exact" else "Schibeteür",
            "Büro",
            "window",
        )
        await rt.catalog.rebuild()
    elif change == "blocked":
        await grant(rt, owner.id, [right], "block")
    elif change == "removed":
        h.states.async_remove(right)
    elif change == "stale":
        from time import time
        from unittest.mock import patch

        with patch("custom_components.friday_local.household.time", return_value=time() + 100000):
            result = await ask("Kannst du mal schauen, ob die Schibeetür auf ist?")
            assert "Schiebetür meldet" not in result
        return
    else:
        h.states.async_set(
            right, "unknown" if change == "missing" else "unavailable", dict(h.states.get(right).attributes)
        )
    response = await ask("Kannst du mal schauen, ob die Schibeetür auf ist?")
    assert "Schiebetür meldet" not in response and "Schibeteür meldet" not in response, response
    assert not session(installed).pending and not session(installed).ids


@pytest.mark.parametrize(
    "line",
    [
        "Und jetzt, welche davon sind noch offen?",
        "Welche von denen stehen gerade noch auf?",
        "Und nun welche davon sind geöffnet?",
    ],
)
async def test_same_open_contacts(installed, line):
    rt, left, right, _, ask = await contacts(installed)
    request = server(rt, selection(ON))
    assert "2 Fenster" in await ask("Wie viele Fenster stehen gerade offen?")
    rt.hass.states.async_set(left, "off", dict(rt.hass.states.get(left).attributes))
    answer = await ask(line)
    assert "Schiebetür" in answer and "Dachfenster" not in answer, answer
    await grant(rt, installed[2].id, [right], "block")
    assert "Schiebetür" not in await ask(line)
    assert not rt.paid.calls
    assert not request.called


@pytest.mark.parametrize(
    "phrase,result",
    [
        ("Was sind 15 Prozent von 240?", "36"),
        ("Wie viel sind 12,5 Prozent von 80?", "10"),
        ("Was sind 0 Prozent von 99?", "0"),
        ("Berechne 125 Prozent von 48", "60"),
        ("Was sind zwanzig Prozent von 45?", "9"),
    ],
)
async def test_explicit_math_only(installed, phrase, result):
    rt, _, log, ask = await lamp(installed)
    request = server(rt, selection(ON))
    assert f"ergibt {result}." in await ask(phrase)
    assert f"ergibt {int(result) * 2}." in await ask("Jetzt das Doppelte davon, bitte.")
    assert not request.called and not rt.paid.calls and not log and not rt.db.jobs


@pytest.mark.parametrize(
    "part,n",
    [("Drittel", 40), ("Viertel", 30), ("Fünftel", 24), ("Sechstel", 20), ("Achtel", 15), ("Zehntel", 12)],
)
async def test_fractions_are_scoped(installed, part, n):
    rt, _, calls, ask = await lamp(installed)
    request = server(rt, selection(ON))
    assert "ergibt 240." in await ask("Wie viel ist 60 mal vier?")
    assert "ergibt 120." in await ask("Und jetzt die Hälfte davon.")
    phrase = f"Und davon ein {part} bitte."
    assert f"ergibt {n}." in await ask(phrase)
    assert "ergibt" not in await ask(phrase, "other")
    await ask("Hallo")
    assert "ergibt" not in await ask(phrase)
    assert not request.called and not calls and not rt.db.jobs


@pytest.mark.parametrize(
    "question",
    [
        "Wie viele Skeunden sind eine Minute und 40 Sekunden?",
        "Wie viele Sekudnen sind 1 Minute und vierzig Sekunden?",
    ],
)
async def test_whole_duration(installed, question):
    rt, _, calls, ask = await lamp(installed)
    assert "100 Sekunden" in await ask(question)
    assert not rt.db.jobs and not calls and not rt.provider.calls


@pytest.mark.parametrize("topic", ["Lieblingsfrucht", "Lieblingsfarbe", "Lieblingsstadt"])
async def test_negative_delete_is_inert(installed, topic):
    rt, _, calls, ask = await lamp(installed)
    request = server(rt, selection(ON))
    await ask(f"Merke dir, dass meine {topic} Waldbeere ist.")
    await ask("Ja")
    before = deepcopy(rt.journal.data["facts"])
    assert len(before) == 1
    assert "keine Notiz gelöscht" in await ask(f"Lösch meine {topic} bitte nicht.")
    assert not session(installed).pending
    await ask("Ja")
    assert before == rt.journal.data["facts"] and not calls and not request.called and not rt.paid.calls
