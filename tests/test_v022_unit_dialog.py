"""X02/X03/X05/X07/X11. Repair a single unit through the HA agent, never the number."""

from time import monotonic, time

import pytest
from homeassistant.helpers import entity_registry as er
from test_household import create, grant
from test_v014 import lamp
from test_v021_homes import converse


def session(installed, cid="chat14"):
    _, entry, owner = installed
    return entry.runtime_data.dialogs.sessions[(owner.id, "assist:text", cid)]


@pytest.mark.parametrize(
    "first,reply,key,value",
    [
        ("Stelle das Fensterlicht auf 47 Prozetn", "Prozent", "brightness_pct", 47),
        ("Dimme Fensterlicht auf 84 Pro zent", "84 %", "brightness_pct", 84),
        ("Stell das Fensterlicht auf 3147 Kevlin", "3147 Kelvin", "color_temp_kelvin", 3147),
    ],
)
async def test_exact_unit_binds_original_value(installed, first, reply, key, value):
    rt, eid, calls, ask = await lamp(installed)
    rt.settings.update(diagnostic_trace=True, local_url="http://127.0.0.1", local_model="demo")
    prompt = await ask(first)
    assert "Einheit" in prompt and "Fensterlicht" in prompt and str(value) in prompt, prompt
    slot = session(installed).pending
    assert slot["type"] == "unit" and 0 < slot["expires"] - monotonic() <= 30
    assert rt.traces[-1][1]["slot_event"] == "created"
    assert "Einheit" in await ask("Ja")
    assert session(installed).pending is slot and rt.traces[-1][1]["slot_event"] == "retained"
    assert not calls and not rt.planner.tasks
    answer = await ask(reply)
    assert len(calls) == 1 and calls[0][:2] == ("turn_on", eid), answer
    assert calls[0][3][key] == value and not session(installed).pending
    assert rt.traces[-1][1]["slot_event"] == "closed"
    assert not rt.provider.calls


@pytest.mark.parametrize(
    "line,unit,total",
    [
        ("Schalt das Fensterlicht in dreizehn Minutne an", "Minuten", 780),
        ("Schalte das Fensterlicht in 76 Sek unden ein", "76 Sekunden", 76),
        ("Schalte Fensterlicht in 3 ein", "Stunden", 10800),
    ],
)
async def test_deferred_unit_repair(installed, line, unit, total):
    rt, eid, calls, ask = await lamp(installed)
    prompt = await ask(line)
    assert "Einheit" in prompt and "Fensterlicht" in prompt and not rt.planner.tasks, prompt
    before = time()
    answer = await ask(unit)
    assert len(rt.planner.tasks) == 1 and not calls, answer
    row = next(iter(rt.planner.tasks.values()))
    assert row["entity"] == eid and row["mode"] == "delay" and row["action"] == "on"
    assert before + total <= row["due"] <= time() + total
    await ask("Brich das ab")
    assert not rt.planner.tasks and not calls


@pytest.mark.parametrize(
    "lang,first,reply,total",
    [
        ("en", "Set a timer for eight minites", "minutes", 480),
        ("de", "Timer für 23", "Sekunden", 23),
        ("de", "Stell mir einen Timer für neun Minutten", "neun Minuten", 540),
    ],
)
async def test_timer_resume(installed, lang, first, reply, total):
    h, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(everyday=True, jobs=True, language=lang)

    async def speak(text):
        return await converse(h, entry, user, lang, text, "timerunits")

    prompt = await speak(first)
    assert session(installed, "timerunits").pending.get("type") == "unit", prompt
    assert not rt.db.jobs
    start = time()
    out = await speak(reply)
    assert len(rt.db.jobs) == 1, out
    job = next(iter(rt.db.jobs.values()))
    assert start + total <= job["due"] <= time() + total and job["kind"] == "timer"
    await speak(reply)
    assert len(rt.db.jobs) == 1


async def test_unit_cannot_mutate_another_slot(installed):
    rt, eid, calls, ask = await lamp(installed)
    for i, reply in enumerate(
        (
            "Nein",
            "nicht Prozent",
            "Abbrechen",
            "Was ist 2 plus 3?",
            "Kelvin",
            "34 Prozent",
            "-43 Prozent",
            "Prozent?",
            "Prozent oder Kelvin",
            "Prozent und einschalten",
            "100 %",
            "43.0 %",
            "4 3 %",
            "fünfzig Prozent",
        )
    ):
        cid = f"drop{i}"
        await ask("Stelle das Fensterlicht auf 43 Prozennt", cid)
        assert session(installed, cid).pending, reply
        await ask(reply, cid)
        assert not calls and not rt.planner.tasks, reply
        if i < 4:
            await ask("Prozent", cid)
            assert not calls and not session(installed, cid).pending, reply


async def test_unsafe_input_cannot_be_completed(installed):
    rt, eid, calls, ask = await lamp(installed)
    rt.settings.update(everyday=True, jobs=True)
    for i, first in enumerate(
        (
            "Schalte das Fensterlicht nicht in 33 Minutten an",
            "Schalte das Fensterlicht in 33 Minutten an?",
            "Schalte das Fensterlicht in 33 Minutten und 5 Sekunden an",
            "Stell das Fensterlicht auf -33 Proznet",
            "Stell das Fensterlicht auf 3,33 Proznet",
            "Stell das Fensterlicht auf 333 Proznet",
            "Stell das Fensterlicht auf 33 Klevin",
            "Stell das Fensterlicht auf 33 Proznet oder 60 Prozent",
            "Timer für -33 Minutten",
            "Timer für 3.33 Minutten",
        )
    ):
        cid = f"invalid{i}"
        await ask(first, cid)
        assert session(installed, cid).pending.get("type") != "unit", first
        await ask("Minuten" if "Minutten" in first else "Prozent", cid)
        assert not rt.db.jobs and not rt.planner.tasks and not calls, first


async def test_timeout_and_renamed_device(installed):
    h, entry, user = installed
    rt, eid, calls, ask = await lamp(installed)
    first = "Stell das Fensterlicht auf 63 Proznet"
    await ask(first)
    slot = session(installed).pending
    assert slot.get("type") == "unit"
    slot["expires"] = monotonic() - 1
    await ask("Prozent")
    assert not calls
    await ask(first)
    er.async_get(h).async_update_entity(eid, name="Leselicht")
    new = create(
        h, "light", "other", "Fensterlicht", "Kammer", attrs={"supported_color_modes": ["brightness"]}
    )
    await rt.catalog.rebuild()
    await grant(rt, user.id, [eid, new], "control")
    await ask("Prozent")
    assert not calls and not session(installed).pending


@pytest.mark.parametrize("reply", ["%", "77%", "Prozent bitte", "77 Prozent."])
async def test_context_and_percent_spelling(installed, reply):
    rt, eid, calls, ask = await lamp(installed)
    await ask("Schalte das Fensterlicht ein")
    prompt = await ask("Stelle es auf 77 Proznet")
    assert "Einheit" in prompt, prompt
    await ask("77")
    assert len(calls) == 1 and session(installed).pending.get("type") == "unit"
    answer = await ask(reply)
    assert len(calls) == 2 and calls[-1][3]["brightness_pct"] == 77, answer


async def test_english_device_units(installed):
    h, entry, user = installed
    rt, eid, calls, _ = await lamp(installed)
    rt.settings.update(language="en", diagnostic_trace=True)

    async def speak(text):
        return await converse(h, entry, user, "en", text, "unit-en")

    assert "unit" in await speak("Set the Fensterlicht to 35 percnet")
    await speak("percent")
    assert len(calls) == 1 and calls[0][3]["brightness_pct"] == 35
    prompt = await speak("Turn the Fensterlicht off after eight")
    assert "unit" in prompt, prompt
    out = await speak("minutes")
    assert len(rt.planner.tasks) == 1 and len(calls) == 1, out
    job = next(iter(rt.planner.tasks.values()))
    assert job["entity"] == eid and job["action"] == "off"
    assert rt.traces[-1][1]["slot_reason"] == "answered"


@pytest.mark.parametrize(
    "change", ["manual", "disable", "remove_cct", "duplicate", "other_plan", "revoke", "read_only"]
)
async def test_target_or_permission_changed(installed, change):
    h, entry, owner = installed
    rt, eid, calls, ask = await lamp(installed)
    await ask("Stell das Fensterlicht auf 3289 Kelvn")
    assert session(installed).pending.get("type") == "unit"
    if change == "manual":
        h.states.async_set(eid, "on", h.states.get(eid).attributes)
    elif change == "disable":
        rt.settings["disabled_actions"] = {eid: ["on"]}
    elif change == "remove_cct":
        h.states.async_set(eid, "off", {"supported_color_modes": ["brightness"]})
    elif change == "duplicate":
        create(h, "light", "other", "Fensterlicht", "Schlafzimmer")
        await rt.catalog.rebuild()
    elif change in {"revoke", "read_only"}:
        await grant(rt, owner.id, [eid], change)
    else:
        await ask("Schalte das Fensterlicht in acht Minuten ein", "different")
        assert rt.planner.tasks
    await ask("Kelvin")
    assert not calls and not session(installed).pending
    assert len(rt.planner.tasks) == int(change == "other_plan")


async def test_unit_does_not_cross_conversations_or_topics(installed):
    rt, eid, calls, ask = await lamp(installed)
    rt.settings.update(diagnostic_trace=True)
    await ask("Stell das Fensterlicht auf 64 Proznet", "original")
    await ask("Prozent", "independent")
    assert not calls
    assert "17" in await ask("Was ist 13 plus 4?", "original")
    assert rt.traces[-1][1]["slot_reason"] == "topic_change"
    await ask("Prozent", "original")
    assert not calls
