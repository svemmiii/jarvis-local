"""Sensor semantics, presence priority, private timers and real HA dispatch."""

from datetime import datetime
from time import time
from zoneinfo import ZoneInfo

import pytest

from custom_components.friday_local.model import Rejected, words
from custom_components.friday_local.presence import assess, quiet_window
from custom_components.friday_local.readings import local_day, numeric
from custom_components.friday_local.schedule import (
    choose_job,
    new_reminder,
    new_timer,
    tomorrow,
)


@pytest.mark.parametrize("value", ["unknown", "unavailable", "NaN", "-inf", True, None, ""])
def test_invalid_reading(value):
    assert numeric(value) is None


def test_units_and_dst():
    assert numeric("21,4") == 21.4
    local = ZoneInfo("Europe/Berlin")
    assert str(local_day("2026-10-24T23:30:00+00:00", local)) == "2026-10-25"
    assert local_day("2026-10-24T23:30", local) is None
    for start in ("2026-10-24T11:00:00+02:00", "2026-03-28T11:00:00+01:00"):
        with pytest.raises(Rejected, match="dst"):
            tomorrow("morgen um 02:30", local, datetime.fromisoformat(start).timestamp())


@pytest.mark.parametrize(
    ("evidence", "override", "expected"),
    [
        ([], {}, "unknown"),
        ([("gps", "present"), ("router", "away")], {}, "present"),
        ([("router", "away")], {}, "probably_away"),
        ([("router", "present")], {}, "probably_present"),
        ([("gps", "present"), ("gps", "away")], {}, "unknown"),
        ([("gps", "away")], {"state": "present", "until": 50}, "present"),
        ([("gps", "away")], {"state": "present", "until": 10}, "away"),
    ],
)
def test_presence_priority(evidence, override, expected):
    assert assess(evidence, override, 20)[0] == expected


def test_quiet_window_rollover():
    assert quiet_window("22:30", "05:30", datetime(2026, 1, 1, 3))
    assert not quiet_window("22:30", "05:30", datetime(2026, 1, 1, 12))


@pytest.mark.parametrize(
    "raw",
    [
        "Wie funktioniert ein Timer für 7 Minuten?",
        "Timer für 3 Minuten oder 30 Sekunden",
        "Stelle einen Timer für -2 Minuten",
        "Timer für 0 Minuten",
    ],
)
def test_invalid_timer(raw):
    with pytest.raises(Rejected):
        new_timer(raw, words(raw), 20)


def test_reminder_preserves_text_and_scope():
    raw = "Erinnere mich in drei Stunden an Müll rausbringen"
    assert new_reminder(raw, words(raw), ZoneInfo("Europe/Berlin"), 0) == (
        "Müll rausbringen",
        10800,
        "active",
    )
    assert new_timer("Baguette-Timer für 7 Minuten", "baguette timer fuer 7 minuten", 10) == (
        "baguette",
        430,
        "active",
    )
    jobs = {"a": {"name": "Baguette"}, "b": {"name": "Timer"}}
    with pytest.raises(Rejected, match="name_job"):
        choose_job(jobs, "pausiere den timer", "pause", "timer")
    with pytest.raises(Rejected, match="no_job"):
        choose_job(jobs, "pausiere bananen timer", "pause", "timer")
    assert choose_job(jobs, "pausiere baguette timer", "pause", "timer")[0] == "a"


@pytest.mark.asyncio
async def test_failed_delivery_stays_uncertain_and_has_no_second_send(installed):
    from homeassistant.exceptions import HomeAssistantError
    from test_household import say

    hass, entry, user = installed
    attempts = []

    async def failing_phone(call):
        attempts.append(call.data["data"]["tag"])
        raise HomeAssistantError("notification transport stopped")

    hass.services.async_register("notify", "mobile_app_fixture", failing_phone)
    hass.config_entries.async_update_entry(
        entry, options={"jobs": True, "private_notify": "mobile_app_fixture"}
    )
    await hass.config_entries.async_reload(entry.entry_id)
    assert "gespeichert" in (await say(hass, entry, user.id, "Timer für 40 Sekunden"))[0]
    rt = entry.runtime_data
    async with rt.db.lock:
        key = next(iter(rt.db.jobs))
        await rt.db.commit(jobs={key: dict(rt.db.jobs[key], due=time() - 70)})
    await rt.scheduler.drain()
    assert rt.db.jobs[key]["status"] == "uncertain"
    await hass.config_entries.async_reload(entry.entry_id)
    await entry.runtime_data.scheduler.drain()
    assert len(attempts) == 1


@pytest.mark.asyncio
async def test_dnd_quiet_does_not_imply_sleep(installed):
    from test_household import create, grant

    hass, entry, user = installed
    rt = entry.runtime_data
    rt.settings["presence_enabled"] = True
    key = create(hass, "sensor", "test_mode", "DND", value="priority_only")
    await rt.catalog.rebuild()
    await grant(rt, user.id, [key])
    await grant(rt, user.id, [key], "role", role="dnd")
    assert rt.presence.rest == "quiet"
    hass.states.async_set(key, "off")
    rt.presence.update()
    assert rt.presence.rest == "unknown"
    await grant(rt, user.id, [key], "revoke")
    assert key not in rt.presence.ids


@pytest.mark.asyncio
async def test_reminder_never_moves_to_a_different_phone(installed):
    from test_household import say

    hass, entry, owner = installed
    sent = []

    async def phone(call):
        sent.append(call.service)

    for service in ("mobile_app_first", "mobile_app_second"):
        hass.services.async_register("notify", service, phone)
    rt = entry.runtime_data
    rt.settings.update(jobs=True, private_notify="mobile_app_first")
    assert "gespeichert" in (await say(hass, entry, owner.id, "Timer für 40 Sekunden"))[0]
    key, job = next(iter(rt.db.jobs.items()))
    assert job["destination"] == "mobile_app_first"
    rt.settings["private_notify"] = "mobile_app_second"
    async with rt.db.lock:
        await rt.db.commit(jobs={key: dict(job, due=time() - 1)})
    await rt.scheduler.drain()
    assert not sent and rt.db.jobs[key]["status"] == "undelivered"
