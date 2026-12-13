"""X02, X04–X07, X11, X16, X18. Verify side effects of complete requests."""

import asyncio
from copy import deepcopy
from time import time
from unittest.mock import AsyncMock

import pytest
from test_v014 import lamp
from test_v022_job_dialog import pair
from test_v022_knowledge import model
from test_v022_schedule_dialog import pair as lights
from test_v022_unit_dialog import session

from custom_components.friday_local import encyclopedia
from custom_components.friday_local.arithmetic_phrases import spoken_expression


@pytest.mark.parametrize(
    "line",
    [
        "Starte einen 13-Minuten-Timer.",
        "Stell mir enien 13-Minuten-Timer!",
        "Setll mir einen Timer über 13 Minuten",
        "Einen neuen Tiemr für 13 Minuten einrichten",
    ],
)
async def test_interval(installed, line):
    rt, log, ask = await pair(installed, ())
    start = time()
    reply = await ask(line)
    assert len(rt.db.jobs) == 1, reply
    job = next(iter(rt.db.jobs.values()))
    assert job["kind"] == "timer" and start + 780 <= job["due"] <= time() + 780
    assert not log and not rt.planner.tasks


@pytest.mark.parametrize(
    "line",
    [
        "Starte einen -13-Minuten-Timer",
        "Starte einen 1-13-Minuten-Timer",
        "Starte einen 1,3-Minuten-Timer",
        "Starte einen 13-Minuten-Timer und schalte das Fensterlicht an",
        "Starte einen 13-Minuten-Timer?",
        "Schalte das Fensterlicht erst in -7 Minuten ein",
        "Lass das Fensterlicht in 7 Minuten nicht angehen",
        "Ich möchte, dass das Fensterlicht in 7 Minuten angeht oder ausgeht",
        "Ich möchte, dass das Fensterliicht in 7 Minuten angeht",
        "Knants du in 7 Minuten das Fensterlicht nicht ausmachen?",
    ],
)
async def test_invalid_times_and_multiple_actions(installed, line):
    rt, log, ask = await pair(installed, ())
    reply = await ask(line)
    assert not rt.db.jobs and not rt.planner.tasks and not log, (line, reply)


@pytest.mark.parametrize(
    "line",
    [
        "Entferne meinen zuletzt erstellten Timer",
        "Storniere den Timer, den ich soeben gestartet habe.",
        "Remove the timer I just set",
        "Cancel my most recent timer",
    ],
)
async def test_recent_requires_selection(installed, line):
    rt, log, ask = await pair(installed)
    jobs = deepcopy(rt.db.jobs)
    out = await ask(line)
    assert rt.db.jobs == jobs and session(installed).pending.get("type") == "job_choice", out
    await ask("Brot")
    assert [j["name"] for j in rt.db.jobs.values()] == ["Reis"] and not log


@pytest.mark.parametrize(
    "line",
    [
        "Pausiree ihn kurz",
        "Mach eine Paause beim Timer",
        "Mach eine kurze Pause bei dem Timer",
    ],
)
async def test_pause_resume(installed, line):
    rt, log, ask = await pair(installed, ("Gebäck",))
    key = next(iter(rt.db.jobs))
    out = await ask(line)
    assert rt.db.jobs[key]["status"] == "paused" and not log, out
    await ask("Setze den Timer fort")
    assert rt.db.jobs[key]["status"] == "active"


@pytest.mark.parametrize(
    "line",
    [
        "Brich diesen Timer nicht vollständig ab",
        "Wirf den Timer vielleicht weg",
        "Beende den Timer endggültig?",
        "Schmeiß den Timer weg und schalte das Fensterlicht ein",
        "Den will ich nicht, brich den Timer ab",
        "Do not remove the timer I just set",
    ],
)
async def test_no_accidental_deletion(installed, line):
    rt, log, ask = await pair(installed, ("Suppe",))
    jobs = deepcopy(rt.db.jobs)
    await ask(line)
    assert rt.db.jobs == jobs and not log


@pytest.mark.parametrize(
    "line",
    [
        "Knanst du in 7 Minuten das Fensterlicht anmachen?",
        "Lass das Fensterlicht in 7 Minuten angehen",
        "Ich möhcte, dass das Fensterlicht in 7 Minuten angeht",
        "Schalte das Fensterlicht erst in 7 Minuten ein",
    ],
)
async def test_no_early_dispatch(installed, line):
    rt, eid, log, ask = await lamp(installed)
    start = time()
    out = await ask(line)
    assert not log and len(rt.planner.tasks) == 1, out
    job = next(iter(rt.planner.tasks.values()))
    assert job["entity"] == eid and job["action"] == "on" and start + 420 <= job["due"] <= time() + 420


@pytest.mark.parametrize(
    "line",
    [
        "Jetzt könntest du sie wieder ausschaltten",
        "Die kannst du wieder ausschalten",
        "Please switch that one off again",
        "Can you turn it back off now?",
    ],
)
async def test_previous_target(installed, line):
    rt, eid, log, ask = await lamp(installed)
    await ask("Schalte das Fensterlicht ein")
    await ask(line, "another")
    assert len(log) == 1
    out = await ask(line)
    assert [r[:2] for r in log] == [("turn_on", eid), ("turn_off", eid)], out
    assert not rt.planner.tasks


@pytest.mark.parametrize(
    "line",
    [
        "Würdest du im Salon das Fensterlicht asnchalten?",
        "Turn the Fensterlicht light on in the Salon",
        "Make Fensterlicht 3970 kelvin please",
    ],
)
async def test_exact_target(installed, line):
    rt, eid, log, ask = await lamp(installed)
    reply = await ask(line)
    assert len(log) == 1 and log[0][:2] == ("turn_on", eid), reply
    if "kelvin" in line:
        assert log[0][3]["color_temp_kelvin"] == 3970


@pytest.mark.parametrize("area", ["Salon", "Salon nicht", "Saalon", "Salon oder Garten"])
async def test_actual_offered_area(installed, area):
    rt, eid, _, log, ask = await lights(installed)
    await ask("Schalte das Fensterlicht ein")
    await ask(f"Die im {area} hätte ich gern")
    assert [r[:2] for r in log] == ([("turn_on", eid)] if area == "Salon" else [])


@pytest.mark.parametrize(
    "state,level,allowed", [("off", 208, False), ("on", None, False), ("on", 48, False), ("on", 203, True)]
)
async def test_reduce_is_not_an_increase(installed, state, level, allowed):
    rt, eid, log, ask = await lamp(installed)
    await ask("Schalte das Fensterlicht ein")
    h = rt.hass
    h.states.async_set(eid, state, {**h.states.get(eid).attributes, "brightness": level})
    reply = await ask("Senke sie auf 31 Prozent Helligkeit")
    assert len(log) == 1 + allowed, reply
    if allowed:
        assert log[-1][3]["brightness_pct"] == 31


async def test_reduce_waits_for_current_value(installed):
    rt, eid, log, ask = await lamp(installed)
    await ask("Stelle das Fensterlicht auf 78 Prozent")
    rt.hardware_slots = asyncio.Semaphore(1)
    async with rt.hardware_slots:
        pending = asyncio.create_task(ask("Reduziere sie auf 28 Prozent"))
        async with asyncio.timeout(2):
            while not rt.hardware_slots._waiters and not pending.done():
                await asyncio.sleep(0.005)
        was_waiting = not pending.done()
        h = rt.hass
        h.states.async_set(eid, "on", {**h.states.get(eid).attributes, "brightness": 25})
    await pending
    assert was_waiting and len(log) == 1 and h.states.get(eid).attributes["brightness"] == 25


@pytest.mark.parametrize(
    "line",
    [
        "Ich hätte gerne eine Wikipedia-Suche nach Sägefisch",
        "Ich benötige eine Abfrage bei Wikipedia zu Sägefisch",
        "Den Begriff Sägefisch möchte ich online nachschlagen lassen",
        "Darf ich dich bitten, Sägefisch im Internet zu recherchieren?",
        "Ich wünnsche mir eine Websuche zum Stichwort Sägefisch",
        "Nach welchem Eintrag würde Wikipedia bei Sägefisch suchen? Schau nach.",
        "Please run a web search on Sägefisch.",
    ],
)
async def test_preview_keeps_subject_and_requires_consent(installed, monkeypatch, line):
    rt, _, log, ask = await lamp(installed)
    rt.settings.update(research_enabled=True)
    lookup = AsyncMock()
    monkeypatch.setattr(encyclopedia, "lookup", lookup)
    out = await ask(line)
    slot = session(installed).pending
    assert slot.get("type") == "public_research" and slot["term"] == "sägefisch", out
    await ask("nein")
    await ask("ja")
    assert not lookup.called and not log


@pytest.mark.parametrize(
    "subject",
    [
        "mein Telefon",
        "Lara",
        "Fensterlicht",
        "sensor.demo",
        "ich",
        "nicht Amsel",
        "Amsel und schalte das Fensterlicht ein",
        "Konto",
        "Passwort",
        "Amsel oder Fink",
    ],
)
async def test_private_subject_is_still_blocked(installed, monkeypatch, subject):
    rt, _, log, ask = await lamp(installed)
    rt.settings.update(research_enabled=True, profile_name="Lara")
    lookup = AsyncMock()
    monkeypatch.setattr(encyclopedia, "lookup", lookup)
    await ask(f"Ich hätte gerne eine Wikipedia-Suche nach {subject}")
    assert session(installed).pending.get("type") not in {"public_research", "public_status"}
    await ask("ja")
    assert not lookup.called and not log


async def test_retelling_preserves_the_original_scene(installed):
    rt, _, log, ask = await lamp(installed)
    replies = [
        "Im Park stand eine Eiche.",
        "Ich stand am Ufer.",
        "Die Eiche sprach mit der Maus.",
        "Ein kleiner Ast wackelte.",
    ]
    calls = model(rt, replies)
    lines = [
        "Denk dir eine Geeschichte über eine Eiche aus",
        "Eräzhle die Handlung aus Sicht der Eiche",
        "Mach aus der Geschichte einen Dialog",
        "Führe die Geschichte mit einem Sturm fort",
    ]
    for i, line in enumerate(lines):
        reply = await ask(line)
        assert replies[i] in reply and calls[i][-1]["content"] == line, reply
        if i:
            assert calls[i][-2]["content"] == replies[i - 1]
    assert not log and not rt.planner.tasks and not rt.db.jobs


@pytest.mark.parametrize(
    "text,answer",
    [
        ("rechne mit 80 miinus 13", "80 - 13"),
        ("berechne 42 getteilt durch 7", "42 / 7"),
        ("rechne 80 minuus 13 oder 4", None),
        ("80 minuus 13", None),
        ("rechne 80 minuus 1 3", None),
        ("rechne 80 miinuus 13", None),
        ("rechne 80 mnius 13", None),
    ],
)
def test_repeated_letter_only_in_explicit_calculation(text, answer):
    assert spoken_expression(text) == answer


async def test_retelling_still_blocks_private_context(installed):
    rt, _, log, ask = await lamp(installed)
    calls = model(rt, ["Eine kleine Eiche stand am Ufer."])
    await ask("Erzähl eine Geschichte über eine Eiche")
    for line in (
        "Eräzhle die Handlung aus meiner Sicht",
        "Mach aus der Geschichte einen Dialog mit meinem Passwort",
    ):
        await ask(line)
    assert len(calls) == 1 and not log and not rt.planner.tasks
