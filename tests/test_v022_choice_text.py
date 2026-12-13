"""X02/X05/X11. Only explicit, unambiguous choices may cause side effects."""

from copy import deepcopy

import pytest
from test_v022_job_dialog import pair as timers
from test_v022_schedule_dialog import pair
from test_v022_unit_dialog import session

REPLIES = ("Nr. 2", "die zweite", "den zweiten", "the second one", "Nummer 2.")


@pytest.mark.parametrize("line", REPLIES)
async def test_device_choice(installed, line):
    rt, _, _, calls, ask = await pair(installed)
    await ask("Schalte das Fensterlicht ein")
    expected = session(installed).pending["ids"][1][0]
    result = await ask(line)
    assert len(calls) == 1 and calls[0][:2] == ("turn_on", expected), result
    await ask(line)
    assert len(calls) == 1 and not rt.planner.tasks


@pytest.mark.parametrize("line", REPLIES)
async def test_planned_choice(installed, line):
    rt, _, _, calls, ask = await pair(installed)
    await ask("Schalte das Fensterlicht in acht Minuten ein")
    expected = session(installed).pending["options"][1].entity_id
    result = await ask(line)
    assert len(rt.planner.tasks) == 1 and not calls, result
    assert next(iter(rt.planner.tasks.values()))["entity"] == expected
    await ask(line)
    assert len(rt.planner.tasks) == 1 and not calls


@pytest.mark.parametrize("delay", ["", "in acht Minuten "])
@pytest.mark.parametrize(
    "line", ["im „Salon“", "Salon…", "(Salon)", "- Salon", "~Salon", "Salon /", "Nr. ²", "die ２"]
)
async def test_decorated_room_or_number(installed, line, delay):
    rt, _, _, calls, ask = await pair(installed)
    prompt = await ask(f"Schalte das Fensterlicht {delay}ein")
    assert "Salon" in prompt and "Garten" in prompt
    await ask(line)
    await ask("Ja")
    assert not calls and not rt.planner.tasks


@pytest.mark.parametrize("line", ["Nr. ²", "die ²", "Nr. ２", "Nr. -2", "(Reis)", "Reis…"])
async def test_invalid_timer_choice(installed, line):
    rt, calls, ask = await timers(installed)
    original = deepcopy(rt.db.jobs)
    await ask("Pausiere den Timer")
    assert session(installed).pending["type"] == "job_choice"
    await ask(line)
    await ask("Ja")
    assert rt.db.jobs == original and not calls


@pytest.mark.parametrize("line", REPLIES)
async def test_valid_timer_choice(installed, line):
    rt, calls, ask = await timers(installed)
    first, second = rt.db.jobs
    original = deepcopy(rt.db.jobs)
    await ask("Pausiere den Timer")
    out = await ask(line)
    assert rt.db.jobs[first] == original[first] and rt.db.jobs[second]["status"] == "paused", out
    assert not calls
