"""X02/X05/X07/X11. Context words never identify a different lamp or timer."""

from copy import deepcopy
from time import time

import pytest
from test_v014 import lamp
from test_v022_job_dialog import pair
from test_v022_unit_dialog import session

from custom_components.friday_local import spoken


async def test_live_read_and_next_command(installed):
    h, _, _ = installed
    rt, eid, log, ask = await lamp(installed)
    await ask("Stelle das Fensterlicht auf 20 Prozent")
    h.states.async_set(
        eid,
        "on",
        {
            **h.states.get(eid).attributes,
            "brightness": 204,
            "color_mode": "color_temp",
            "color_temp_kelvin": 3932,
        },
    )
    assert "80%" in (await ask("Welche Helligkeit hat die Leuchte im Moment?")).replace(" ", "")
    assert "3932" in await ask("Auf welche Farbtemperatur ist sie gerade eingestellt?")
    assert len(log) == 1
    await ask("Stelle sie auf 3421 Kelvin")
    assert len(log) == 2 and log[-1][3]["color_temp_kelvin"] == 3421
    await ask("Dann schalte das Fensterlicht wieder aus")
    assert len(log) == 3 and log[-1][:2] == ("turn_off", eid)
    assert not rt.provider.calls


@pytest.mark.parametrize(
    "line",
    [
        "Dann schalte Fensterlicht nicht ein",
        "Dann schalte Fensterlicht ein und dann aus",
        "Dann schalte Fensterlicht ein?",
        "Falls es dunkel ist, dann schalte Fensterlicht ein",
        "„Dann schalte Fensterlicht ein“",
        "Dann schalte Fensterlicht später ein",
    ],
)
async def test_no_compound_or_negated_actions(installed, line):
    _, _, log, ask = await lamp(installed)
    await ask(line)
    assert not log


def test_dann_can_be_an_alias():
    assert spoken.manual("Dann schalte Garten ein", {"dann"}) == "dann schalte garten ein"


@pytest.mark.parametrize(
    "line",
    [
        "Starte mal einen Timer mit einer Dauer von 17 Minuten",
        "Ich brauche einen Timer für genau 17 Minuten.",
        "Setze einen Countdown für 17 Minuten.",
        "Mach mir einen 17 Minuten Timer.",
        "Lass einen Timer für 17 Minuten laufen.",
        "Timer für die nächsten 17 Minuten starten.",
        "Stelle mir einen Timer mit 17 Minuten Laufzeit.",
        "Start a 17 minute timer for me.",
        "I need a timer for 17 minutes.",
        "Set a countdown for 17 minutes.",
    ],
)
async def test_duration_preserved(installed, line):
    rt, log, ask = await pair(installed, ())
    if line.startswith(("Start ", "I ", "Set ")):
        rt.settings.update(language="en")
    then = time()
    out = await ask(line)
    assert len(rt.db.jobs) == 1, out
    job = next(iter(rt.db.jobs.values()))
    assert then + 1019 <= job["due"] <= time() + 1021 and job["kind"] == "timer"
    assert not log and not rt.provider.calls


@pytest.mark.parametrize(
    "line",
    [
        "Ich brauche keinen Timer für genau 17 Minuten",
        "Setze einen Countdown für -17 Minuten",
        "Setze einen Countdown für 17 Minuten?",
        "Lass einen Timer für 8 Minuten oder 17 Minuten laufen",
        "Mach mir einen 17 Minuten Timer und schalte Fensterlicht an",
        "Ich brauche einen Timer für genau 17 Minuten und später 8 Minuten",
        "Setze einen Countdown für 5,7 Minuten oder 6 Minuten",
        "Do not set a countdown for 18 minutes",
    ],
)
async def test_invalid_timer_frame(installed, line):
    rt, log, ask = await pair(installed, ())
    out = await ask(line)
    assert not rt.db.jobs and not log, out


@pytest.mark.parametrize("line", ["Brich nun meinen Timer ab", "Setze den Timer wieder fort"])
async def test_no_implicit_first_match(installed, line):
    rt, log, ask = await pair(installed, ("Jetzt", "Wieder"))
    before = deepcopy(rt.db.jobs)
    out = await ask(line)
    assert session(installed).pending.get("type") == "job_choice" and rt.db.jobs == before, out
    await ask("Nein")
    assert rt.db.jobs == before and not log


async def test_session_binding(installed):
    rt, log, ask = await pair(installed)
    first, second = rt.db.jobs
    original = deepcopy(rt.db.jobs[first])
    await ask("Diesen Timer auf Pause stellen", "elsewhere")
    assert rt.db.jobs[second]["status"] == "active"
    await ask("Diesen Timer auf Pause stellen")
    assert rt.db.jobs[second]["status"] == "paused"
    await ask("Lösche ihn wieder")
    assert second not in rt.db.jobs and rt.db.jobs[first] == original
    assert not log


async def test_creation_order_is_not_focus(installed):
    rt, log, ask = await pair(installed)
    await ask("Pausiere den Brot Timer")
    original = deepcopy(rt.db.jobs)
    out = await ask("Entferne den gerade erstellten Timer")
    assert rt.db.jobs == original and not log, out
    assert session(installed).pending.get("type") == "job_choice", out
    await ask("Nein")
    assert rt.db.jobs == original
