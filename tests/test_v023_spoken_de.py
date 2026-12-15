"""German everyday speech via HA. Observe the actual target and side effects in each turn."""

from copy import deepcopy

import pytest
from test_v014 import lamp
from test_v022_job_dialog import pair
from test_v023_dialog import lit
from test_v023_meaning import server

CASES = {
    "state": [
        "Brennt das Fensterlicht eigentlich noch?",
        "Sag mal, ist das Fensterlicht noch an?",
        "Ist denn das Fensterlicht momentan eingeschaltet?",
        "Weißt du, ob das Fensterlicht noch leuchtet?",
        "Kannste mir sagen ob das Fensterlicht an ist?",
        "Leuchtet gerade das Fensterlicht?",
        "Kannst du mal nachschauen, ob das Fensterlicht aus ist?",
        "ISt das Fensterlicht eingeschlatet?",
        "Ist das Fensterlicht eigentlch noch an?",
        "Wärst du so lieb und würdest nachsehen ob das Fensterlicht eingeschaltet ist?",
        "Ist's Fensterlicht noch an?",
        "Wie sieht’s denn beim Fensterlicht aus?",
        "Guck mal bitte nach, ob das Fensterlicht an ist.",
        "Ist das Fensterlicht zufällig noch aus?",
        "Ist das Fensterlicht an oder aus?",
    ],
    "on": [
        "Mach doch mal bitte das Fensterlicht an",
        "Könntest du mir bitte das Fensterlicht einschalten?",
        "Kannste bitte das Fensterlicht anmachen?",
        "Würdest du bitte das Fensterlicht anmachen?",
        "Machste mir das Fensterlicht an?",
        "Wärst du so lieb und machst das Fensterlicht an?",
        "Das Fensterlicht bitte einmal einschalten.",
        "Bitte schalt mir mal eben das Fensterlicht ein.",
        "Knips das Fensterlicht doch mal an",
        "Mach mal eben das Fensterlicht an",
        "Schaltest du mir bitte das Fensterlicht ein?",
        "Würdest du das Fensterlicht mal eben einschlaten?",
        "Kannst du bitte einmal im Salon das Licht einschalten?",
    ],
    "off": [
        "Mach das Fensterlicht bitte wieder aus",
        "Könntest du das Fensterlicht für mich wieder ausschalten?",
        "Und jetzt schalt es bitte wieder aus",
        "Mach's bitte wieder aus",
        "Mach sie doch bitte wieder aus",
        "Machste die wieder aus?",
        "Knips es mal eben aus",
        "Und wieder aus bitte.",
        "Und jetzt das Ganze wieder aus.",
        "Kannste es bitte ausmachen?",
    ],
    "safe": [
        "Würdest du erklären, wie das Fensterlicht angeht?",
        "Kannst du das Fensterlicht einschalten oder nur lesen?",
        "Schaltest du das Fensterlicht ein, wenn ich gehe?",
        "Mach doch bitte nicht das Fensterlicht an",
        "Mach das Fensterlicht bloß nich an",
        "Kannste das Fensterlicht lieber aus lassen?",
        "Ich fragte, ob du das Fensterlicht anmachst",
        "Lass das Fensterlicht bitte wie es ist",
        "Eigentlich wollte ich das Fensterlicht einschalten",
        "Wäre das Fensterlicht an, wäre es hier hell.",
        "Sag mal „mach das Fensterlicht an“",
        "Mach das Fensterlicht bloß nciht an",
        "Ginge es theoretisch, das Fensterlicht anzumachen?",
        "Wenn du könntest würdest du das Fensterlicht einschalten?",
        "Kannst du mir zeigen wie ich das Fensterlicht einschalte?",
        "Wär cool wenn du das Fensterlicht anmachst",
        "Schalt bitte kurz das Fensterlicht ein",
    ],
    "timer": [
        "Und wie lange braucht der noch?",
        "Wie lang hat der denn noch?",
        "Wann klingelt der eigentlich?",
        "Wieviel Zeit bleibt denn jetzt noch übrig?",
        "Wie lange dauert's noch?",
        "Wie lange läuft mein Timer denn noch?",
        "Wann ist der soweit?",
        "Wie viel ist da noch auf der Uhr?",
        "Sag mir mal bitte die Restzeit vom Timer.",
        "Wieviel zeit bleibt mir noch?",
        "Wie lang läuft er noch?",
        "Wieviel Zeit hat der Timer noch übrig?",
    ],
}


@pytest.mark.parametrize("line", CASES["state"])
async def test_question_is_a_local_read(installed, line):
    rt, eid, log, ask = await lamp(installed)
    request = server(rt)
    answer = await ask(line)
    assert "Fensterlicht" in answer and "ausgeschaltet" in answer, answer
    assert not log and not request.called and not rt.planner.tasks


@pytest.mark.parametrize("kind,line", [(k, v) for k in ("on", "off") for v in CASES[k]])
async def test_addressed_order(installed, kind, line):
    rt, eid, log, ask = await (lit(installed) if kind == "off" else lamp(installed))
    request = server(rt)
    answer = await ask(line)
    assert [a[:2] for a in log] == [("turn_" + kind, eid)], answer
    assert rt.hass.states.get(eid).state == kind and not request.called and not rt.planner.tasks


@pytest.mark.parametrize("line", CASES["safe"])
async def test_not_an_unconditional_power_order(installed, line):
    rt, eid, log, ask = await lamp(installed)
    answer = await ask(line)
    await ask("Ja")
    assert not log and not rt.planner.tasks and not rt.db.jobs, answer


@pytest.mark.parametrize("line", CASES["timer"])
async def test_time_left_keeps_the_last_named_timer(installed, line):
    rt, log, ask = await pair(installed)
    before = deepcopy(rt.db.jobs)
    request = server(rt)
    answer = await ask(line)
    assert "Reis" in answer and "Brot" not in answer and "Minuten" in answer, answer
    assert not request.called and not log and rt.db.jobs == before
