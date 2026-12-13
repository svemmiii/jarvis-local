"""X04/X07/X11. Evidence for colour readings and explicit withdrawal after creation."""

import asyncio
import re
from copy import deepcopy
from time import monotonic

import pytest
from probe_current_mode_022 import prompts
from test_v014 import lamp
from test_v022_job_dialog import pair
from test_v022_unit_dialog import session

B0202 = "Den möcthe ich doch nicht, brich den Timer ab."


@pytest.mark.parametrize(
    "line",
    [
        B0202,
        "Den möchte ich doch nicht, brich den Timer ab.",
        "Den will ich nicht mehr, beende den Timer!",
        "Ich brauche den Timer doch nicht, bitte stoppe ihn.",
        "Den Timer brauche ich nicht mehr, brich ihn bitte ab.",
        "Ich möchte ihn nicht mehr, lösche den Timer.",
        "Ich will den Timer doch nicht, stopp den Timer.",
    ],
)
async def test_withdrawal(installed, line):
    rt, calls, ask = await pair(installed, ())
    await ask("Stelle einen Timer für 42 Minuten")
    ((key, job),) = rt.db.jobs.items()
    result = await ask(line)
    assert not rt.db.jobs and not session(installed).pending, result
    ((token, row),) = rt.journal.data["receipts"].items()
    assert token == key and row["owner"] == job["owner"] == installed[2].id
    assert row["kind"] == "timer" and row["status"] == "cancelled"
    await ask(line)
    assert rt.journal.data["receipts"] == {token: row} and not rt.db.jobs
    assert not calls and not rt.provider.calls and not rt.planner.tasks


@pytest.mark.parametrize(
    "line",
    [
        "Brich den Timer nicht ab.",
        "Den möchte ich doch nicht, brich den Timer nicht ab.",
        "Ich möchte nicht, dass du den Timer abbrichst.",
        "Den möchte ich nicht abbrechen.",
        "Ich brauche den Timer nicht mehr.",
        "Ich will den Timer nicht stoppen, lass ihn laufen.",
        "Den brauche ich nicht, brich den Tiemr ab.",
        "Den möchte ich nicht, brich ihn nie ab.",
        "Den will ich nicht, brich den Timer ab?",
        "Er sagte, den möchte ich nicht, brich ihn ab.",
        "„Den möchte ich doch nicht, brich den Timer ab.“",
        "Den will ich nicht, brich ihn ab und schalte ein",
        "Wenn er klingelt, brich den Timer ab.",
        "Ich brauche ihn nicht, brich den Timer nciht ab.",
        "Do not cancel the timer.",
        "Don't stop that timer.",
    ],
)
async def test_no_withdrawal(installed, line):
    rt, calls, ask = await pair(installed, ())
    await ask("Stelle einen Timer für 5 Minuten")
    before = deepcopy(rt.db.jobs)
    assert len(before) == 1
    await ask(line)
    assert session(installed).pending.get("type") != "timer_end"
    await ask("Ja")
    assert rt.db.jobs == before and not rt.journal.data["receipts"]
    assert not calls and not rt.provider.calls and not rt.planner.tasks


@pytest.mark.parametrize(
    "change", ["other", "expired", "disabled", "two", "paused", "stale", "topic", "race"]
)
async def test_bind_withdrawal(installed, change):
    rt, calls, ask = await pair(installed, ())
    await ask("Stelle einen Timer für 5 Minuten")
    slot = session(installed)
    (key,) = rt.db.jobs
    if change == "two":
        await ask("Stelle einen Timer für 3 Minuten", "other")
        assert len(rt.db.jobs) == 2
    if change == "paused":
        await ask("Pausiere den Timer", "other")
        assert rt.db.jobs[key]["status"] == "paused"
    if change == "topic":
        await ask("Wie viel ist 5 plus 9?")
    if change == "stale":
        await ask("Verlängere den Timer um zwei Minuten", "other")
    if change == "expired":
        slot.refs["new_timer"] = (monotonic() - 31, slot.refs["new_timer"][1])
    if change == "disabled":
        rt.settings.update(owner_timer=False)
    before = deepcopy(rt.db.jobs)
    if change == "race":
        async with rt.db.lock:
            task = asyncio.create_task(ask(B0202))
            async with asyncio.timeout(2):
                while not rt.db.lock._waiters and not task.done():
                    await asyncio.sleep(0.005)
            assert not task.done()
            rt.settings.update(owner_timer=False)
        await task
    else:
        await ask(B0202, "other" if change == "other" else "chat14")
    await ask("Ja")
    assert before == rt.db.jobs and not calls and not rt.journal.data["receipts"]


@pytest.mark.parametrize(("key", "line"), list(prompts()))
@pytest.mark.parametrize("valid", [True, False], ids=["confirmed", "unconfirmed"])
async def test_kelvin_evidence(installed, key, line, valid):
    rt, eid, calls, ask = await lamp(installed)
    h = rt.hass
    base = dict(h.states.get(eid).attributes, color_mode="color_temp", color_temp_kelvin=4000)
    samples = (
        [{"color_temp_kelvin": n} for n in (2100, 3789, 5400)]
        if valid
        else [{"color_mode": mode} for mode in ("missing", None, "rgb", "xy", "unknown", "brightness")]
        + [{"color_temp_kelvin": value} for value in (True, None, "4000", 2099, 5401, float("nan"))]
        + [
            {"min_color_temp_kelvin": None},
            {"max_color_temp_kelvin": 2000},
            {"supported_color_modes": ["rgb"]},
        ]
    )
    for n, delta in enumerate(samples):
        cid = f"{key}-{n}"
        h.states.async_set(eid, "off", base)
        await ask("Schalte Fensterlicht ein", cid)
        attrs = {**base, **delta}
        if attrs["color_mode"] == "missing":
            del attrs["color_mode"]
        h.states.async_set(eid, "on", attrs)
        text = await ask(line, cid)
        if valid:
            assert re.search(rf"{attrs['color_temp_kelvin']}\s*kelvin", text, re.I), text
        else:
            assert not re.search(r"\d", text) and any(
                t in text for t in ("nicht", "verfügbar", "unterstützt")
            ), text
        assert len(calls) == n + 1 and calls[-1][:2] == ("turn_on", eid)
        assert not rt.provider.calls and not rt.paid.calls
