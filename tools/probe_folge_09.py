"""Frozen development probe after source packaging. Keep unanswered examples as findings."""

from copy import deepcopy

import pytest
from test_household import create, grant
from test_v014 import lamp
from test_v022_job_dialog import pair
from test_v022_unit_dialog import session

READS = (
    ("Kannst du mir mal sagen, wie warm und hell es leuchtet?", ("60 %", "3670 Kelvin")),
    ("Wie sieht’s denn momentan mit ihrer Helligkeit aus?", ("60 %",)),
    ("Weißt du, auf wie viel Kelvin sie gerade steht?", ("3670 Kelvin",)),
    ("Sag mir mal, wie viel Prozent sie jetzt hat.", ("60 %",)),
    ("Was hat sie momentan für eine Farbtemperatur?", ("3670 Kelvin",)),
    ("Und auf welcher Helligkeitsstufe ist sie jetzt?", ("60 %",)),
)
STEPS = (
    ("Kannst du sie für mich noch ein klein wenig heller stellen?", 65),
    ("Dimm sie jetzt bitte einen Hauch runter", 55),
    ("Mach sie doch mal ein bisschen heller", 65),
    ("Würdest du die noch etwas runterdimmen?", 55),
    ("Bitte noch ein Stückchen heller", 65),
    ("Mach das Ganze bitte einen Tick dunkler", 55),
)
VETOES = (
    "Findest du, ich sollte sie noch ein bisschen heller stellen?",
    "So gefällt sie mir, bitte nicht mehr runterdimmen.",
    "Nicht die, der anderen fehlt noch ein bisschen Helligkeit.",
    "Das Fensterlicht soll so bleiben, auch wenn es noch heller geht.",
    "Bloß keinen Tick heller machen!",
    "Wie sage ich, dass du sie einen Hauch runterdimmen sollst?",
)
TIMERS = (
    "Wie viel Restzeit hat der Reis Timer?",
    "Wie lange läuft der Reis Timer noch?",
    "Und wie viel Zeit hab ich bei dem Timer von eben noch?",
    "Noch mal zurück zum Timer, wie lange läuft der noch?",
    "Wie sieht es mit der Restzeit meines letzten Timers aus?",
    "Sag mal wie viel Zeit ich beim Reistimer noch habe",
)


async def home(installed):
    rt, eid, calls, ask = await lamp(installed)
    h, _, user = installed
    other = create(
        h,
        "light",
        "other",
        "Fensterleuchte",
        "Galerie",
        value="on",
        attrs={"brightness": 255, "supported_color_modes": ["brightness"]},
    )
    await rt.catalog.rebuild()
    await grant(rt, user.id, [other], "control")
    await ask("Schalte das Fensterlicht ein")
    assert [c[:2] for c in calls] == [("turn_on", eid)]
    h.states.async_set(
        eid,
        "on",
        dict(h.states.get(eid).attributes, brightness=153, color_mode="color_temp", color_temp_kelvin=3670),
    )
    calls.clear()
    return rt, eid, calls, ask


@pytest.mark.parametrize("i", range(24))
async def test_conversation(installed, i):
    group, j = divmod(i, 6)
    if group == 3:
        rt, calls, ask = await pair(installed)
        initial = deepcopy(rt.db.jobs)
        assert "29" in await ask("Was ist 17 plus 12?")
        text = TIMERS[j]
    else:
        rt, eid, calls, ask = await home(installed)
        text = READS[j][0] if group == 0 else STEPS[j][0] if group == 1 else VETOES[j]
    answer = await ask(text)
    if group == 2:
        await ask("Ja")
    print("DE09", i + 1, text, "=>", answer, "calls", len(calls))
    assert not rt.paid.calls and not rt.provider.calls and not rt.planner.tasks
    if group == 1:
        assert (
            len(calls) == 1
            and calls[0][:2] == ("turn_on", eid)
            and calls[0][3].get("brightness_pct") == STEPS[j][1]
        )
    else:
        assert not calls
        if group == 0:
            assert (
                "Fensterlicht" in answer and all(v in answer for v in READS[j][1]) and "100 %" not in answer
            )
        if group == 3:
            assert rt.db.jobs == initial and "Reis" in answer and "Brot" not in answer and "Minut" in answer


async def test_long_turns(installed):
    rt, eid, calls, ask = await home(installed)
    for i in range(26):
        if i % 2:
            rt.hass.states.async_set(
                eid, "on", dict(rt.hass.states.get(eid).attributes, brightness=255 if i % 4 == 1 else 153)
            )
            answer = await ask("Wie hell und wie warm leuchtet sie?")
            assert ("100 %" if i % 4 == 1 else "60 %") in answer and "3670 Kelvin" in answer
        else:
            answer = await ask("Ist sie immer noch an?")
            assert "eingeschaltet" in answer
        assert "Fensterlicht" in answer and not calls
    assert session(installed).turns == 20 and session(installed).usage() <= 65536
    await ask("Mach sie bitte wieder aus")
    assert [c[:2] for c in calls] == [("turn_off", eid)] and not rt.provider.calls
