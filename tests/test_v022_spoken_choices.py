"""X02/X04/X06. Spoken positions must denote exactly one offered option."""

from copy import deepcopy
from dataclasses import replace

import pytest
from test_v022_job_dialog import pair as timers
from test_v022_schedule_dialog import pair
from test_v022_unit_dialog import session

from custom_components.friday_local import equipment
from custom_components.friday_local.schedule import choice_key

CLEAR = (
    "Nummer zwei",
    "bitte die Nummer zwei",
    "Nr. 2 bitte",
    "zwei",
    "2, bitte",
    "Option two",
    "please number two",
)
INVALID = (
    "die-zweite",
    "Nummer-zwei",
    "-zwei",
    "zwei?",
    "Nummer +2 bitte",
    "№ ２",
    "bitte -2",
    "bitte ²",
    "zwei oder eins",
    "bitte eins zwei",
    "die,zweite",
    "2/1",
)


@pytest.mark.parametrize("line", CLEAR)
async def test_selected_position(installed, line):
    rt, _, _, calls, ask = await pair(installed)
    prompt = await ask("Schalte das Fensterlicht ein")
    offered = session(installed).pending["ids"]
    assert "1." in prompt and "2." in prompt and len(offered) == 2
    out = await ask(line)
    assert len(calls) == 1 and calls[0][:2] == ("turn_on", offered[1][0]), out
    assert not session(installed).pending
    assert not rt.provider.calls


@pytest.mark.parametrize("line", INVALID)
async def test_decorated_or_ambiguous(installed, line):
    rt, _, _, calls, ask = await pair(installed)
    for n, delay in enumerate(("", "in neun Minuten ")):
        cid = "alt" + str(n)
        assert "2." in await ask(f"Schalte das Fensterlicht {delay}ein", cid)
        await ask(line, cid)
        await ask("Ja", cid)
        assert not calls and not rt.planner.tasks, line


@pytest.mark.parametrize("line", CLEAR)
async def test_timer_position(installed, line):
    rt, calls, ask = await timers(installed)
    initial = deepcopy(rt.db.jobs)
    first, second = initial
    await ask("Pausiere den Timer")
    out = await ask(line)
    assert rt.db.jobs[first] == initial[first] and rt.db.jobs[second]["status"] == "paused", out
    assert not calls and not rt.provider.calls


@pytest.mark.parametrize("name", ["Zwei", "Nummer zwei", "die Nummer zwei"])
async def test_named_target_competes_with_number(installed, name):
    rt, one, two, _, _ = await pair(installed)
    offered = [replace(rt.catalog.live(one), area=name), rt.catalog.live(two)]
    assert equipment.choose(offered, "die nummer zwei", write=True, raw="die Nummer zwei") is None
    assert not choice_key("die nummer zwei", [(one, name), (two, "Reis")])
