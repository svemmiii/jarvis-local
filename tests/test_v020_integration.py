"""Real Recorder, service feedback, rights changes and manual cancellation on independent fixtures."""

import asyncio
from datetime import UTC, datetime, timedelta
from time import time
from unittest.mock import patch

import pytest
from homeassistant.core import Context
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.recorder import get_instance
from homeassistant.util.dt import get_default_time_zone
from test_household import create, grant, say
from test_v014 import bind

from custom_components.friday_local import admin, console, correlation, habits, relations
from custom_components.friday_local.access import identify
from custom_components.friday_local.model import Rejected


@pytest.mark.parametrize("installed", ["recorder"], indirect=True)
async def test_history_routine_and_power_evidence(installed):
    h, entry, user = installed
    rt = entry.runtime_data
    await h.async_start()
    db = get_instance(h)
    await asyncio.wait_for(db.async_recorder_ready.wait(), 10)
    zone = get_default_time_zone()
    today = datetime.now(zone)
    with patch.object(er, "utcnow", return_value=datetime.now(UTC) - timedelta(days=32)):
        registry = er.async_get(h)
        fan = registry.async_get_or_create(
            "fan", "fixture", "cycle_fan", original_name="Lüfter Ost"
        ).entity_id
        supply = registry.async_get_or_create(
            "switch", "fixture", "line", original_name="Lichtkreis"
        ).entity_id
        light = registry.async_get_or_create(
            "light", "fixture", "panel", original_name="Lesepanel"
        ).entity_id
    for n in range(24, 0, -1):
        dt = (today - timedelta(days=n)).replace(hour=9, minute=0, second=0, microsecond=0)
        start = dt.timestamp()
        for eid, value, stamp in [
            (fan, "off", start - 6),
            (fan, "on", start),
            (fan, "off", start + 17 * 60),
            (supply, "off", start - 3600),
            (light, "unavailable", start - 3590),
            (supply, "on", start),
            (light, "on", start + 5),
        ]:
            h.states.async_set(eid, value, timestamp=stamp)
    await asyncio.wait_for(db.async_block_till_done(), 5)
    await rt.catalog.rebuild()
    await grant(rt, user.id, [fan, light], "read")
    await grant(rt, user.id, [light], "control")
    rights = await admin.prepare(rt, user.id, "selected", "control", [supply], purpose="lighting")
    await admin.apply(rt, user.id, rights["token"])
    actor = await identify(rt, Context(user_id=user.id), None, None)
    rt.settings["habit_categories"] = ["duration"]
    async with rt.journal.lock:
        await rt.journal.save(prefs={user.id: {"owner": user.id, "habits_opt_in": True}})
    item = rt.catalog.live(fan)
    answer = await habits.estimate(rt, actor, item, "duration", "weekday", False, False)
    assert answer["median"] == 17 and answer["days"] >= 10, answer
    evidence = await correlation.investigate(rt, actor, {"supply": supply, "light": light})
    assert evidence["candidate"] and evidence["support"] >= 5 and evidence["days"] >= 3, evidence
    assert not relations.graph(rt) and not rt.provider.calls
    await grant(rt, user.id, [supply], "block")
    with pytest.raises(Rejected, match="denied"):
        await correlation.investigate(rt, actor, {"supply": supply, "light": light})


@pytest.mark.parametrize("intervention", ["manual", "revoke", "replace"])
async def test_interruption_during_dependency_wait(installed, intervention):
    h, entry, user = installed
    rt = entry.runtime_data
    lamp = create(h, "light", "task_fixture", "Arbeitslicht", value="unavailable")
    supply = create(h, "switch", "rail_fixture", "Strompfad", value="off")
    await rt.catalog.rebuild()
    await grant(rt, user.id, [lamp], "control")
    right = await admin.prepare(rt, user.id, "selected", "control", [supply], purpose="lighting")
    await admin.apply(rt, user.id, right["token"])
    actor = await identify(rt, Context(user_id=user.id), None, None)

    async def commit(changes):
        preview = await relations.edit(rt, actor, "relation_preview", changes, "", console.version(rt))
        await relations.edit(rt, actor, "relation_commit", {}, preview["token"], "")
        return preview["id"]

    key = await commit({"type": "requires_power", "name": "Bindung", "supply": supply, "members": [lamp]})
    await commit({"type": "authorize", "id": key})
    calls = []
    bind(h, "switch", "turn_on turn_off", calls)
    bind(h, "light", "turn_on turn_off", calls)
    request = asyncio.create_task(say(h, entry, user.id, "Schalte das Arbeitslicht an", "power-scope"))
    try:
        async with asyncio.timeout(2):
            while not calls:
                await asyncio.sleep(0.002)
        assert len(calls) == 1 and calls[0][1] == supply
        start = time()
        result, _ = await say(h, entry, user.id, "Welche Version bist du?", "other-scope")
        assert "0.2.0" in result and time() - start < 1
        if intervention == "manual":
            h.states.async_set(supply, "off")
        elif intervention == "revoke":
            await grant(rt, user.id, [lamp], "block")
        else:
            await commit({"type": "disable", "id": key})
        h.states.async_set(lamp, "off")
        reply, _ = await asyncio.wait_for(request, 2)
        assert len(calls) == 1 and "bestätigt" not in reply
    finally:
        if not request.done():
            request.cancel()
        await asyncio.gather(request, return_exceptions=True)


def test_dependency_evidence_needs_days_agreement_and_both_directions():
    base = time() - 10 * 86400
    power = [(base, "off")]
    lamp = [(base, "unavailable")]
    for day in range(4):
        t = base + 86400 * day + 100
        power.extend([(t, "on"), (t + 1000, "off")])
        lamp.extend([(t + 3, "on"), (t + 1010, "unavailable")])
    result = correlation.compare(power, lamp, get_default_time_zone())
    assert result == {"type": "candidate", "support": 8, "counter": 0, "days": 4, "candidate": True}
    assert not correlation.compare(power, lamp[:3], get_default_time_zone())["candidate"]


async def test_existing_ha_light_group_is_an_explicit_four_member_proposal(installed):
    h, entry, user = installed
    rt = entry.runtime_data
    lights = [create(h, "light", f"studio_{n}", f"Feld {n}") for n in range(1, 5)]
    native = create(
        h, "light", "native_lights", "Leuchtenverbund", platform="group", attrs={"entity_id": lights}
    )
    await rt.catalog.rebuild()
    await grant(rt, user.id, lights, "control")
    await grant(rt, user.id, [native], "read")
    actor = await identify(rt, Context(user_id=user.id), None, None)
    changes = {"type": "group", "name": "Bilderreihe", "members": [native]}
    version = console.version(rt)
    preview = await relations.edit(rt, actor, "relation_preview", changes, "", version)
    assert [r["entity"] for r in preview["relation"]["members"]] == lights
    assert not relations.graph(rt)
    h.states.async_set(native, "off", {"entity_id": lights[:2]})
    with pytest.raises(Rejected, match="targets_changed"):
        await relations.edit(rt, actor, "relation_commit", {}, preview["token"], "")
    h.states.async_set(native, "off", {"entity_id": lights})
    preview = await relations.edit(rt, actor, "relation_preview", changes, "", console.version(rt))
    await relations.edit(rt, actor, "relation_commit", {}, preview["token"], "")
    calls = []
    bind(h, "light", "turn_on turn_off", calls)

    async def command(text):
        return (await say(h, entry, user.id, text, "native-family"))[0]

    assert "4 Leuchten" in await command("Schalte Bilderreihe an")
    assert [call[1] for call in calls] == lights
    h.states.async_set(lights[-1], "unavailable")
    line = await command("Schalte Bilderreihe aus")
    assert "3" in line and "4" in line and [call[1] for call in calls[4:]] == lights[:3]
    assert not rt.provider.calls
    h.states.async_set(native, "off", {"entity_id": lights[:2]})
    prior = len(calls)
    await command("Schalte Bilderreihe an")
    assert len(calls) == prior and native not in [call[1] for call in calls]
    await grant(rt, user.id, [lights[1]], "block")
    with pytest.raises(Rejected):
        await relations.edit(
            rt, actor, "relation_preview", {**changes, "name": "Anderer Verbund"}, "", console.version(rt)
        )
