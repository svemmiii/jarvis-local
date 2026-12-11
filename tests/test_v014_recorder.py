"""HA's real Recorder, synthetic contacts and irregular data, plus bounded worker tests."""

import asyncio
from datetime import datetime
from time import time

import pytest
from homeassistant.core import Context
from homeassistant.helpers.recorder import get_instance
from test_household import create, grant, say

from custom_components.friday_local.access import identify
from custom_components.friday_local.model import Rejected
from custom_components.friday_local.retrospect import aggregate, windows


def test_time_weighting_and_holes():
    samples = [(10, "20", "°C"), (40, "24", "°C"), (100, "unknown", ""), (120, "20", "°C")]
    mean = aggregate(samples, 20, 140, "mean", "°C", True)
    assert mean.value == pytest.approx(22.4) and mean.coverage == pytest.approx(100 / 120)
    assert aggregate(samples, 20, 140, "max", "°C", True).stamp == 40
    assert aggregate(samples, 20, 140, "min", "°C", True).stamp is None
    with pytest.raises(Rejected, match="unit"):
        aggregate(samples, 20, 140, "min", "°F", True)
    binary = [(0, "on", ""), (12, "unavailable", ""), (18, "off", ""), (20, "on", "")]
    assert aggregate(binary, 5, 21, "duration", "", True).value == 8
    assert aggregate(binary, 5, 21, "last", "", False).stamp == 18
    with pytest.raises(Rejected):
        aggregate([], 0, 2, "last", "", True)


async def test_dates_and_offline(installed):
    hass, entry, user = installed
    rt = entry.runtime_data
    now = time()
    for q in [
        "heute",
        "gestern",
        "vorgestern",
        "letzte zwei Stunden",
        "last 3 days",
        "gestern von 12:00 bis 14:15",
        "heute wärmer als gestern",
        "gestern am " + datetime.fromtimestamp(now - 86400).strftime("%d.%m.%Y"),
    ]:
        result = windows(q, now, 7, "mean")
        assert result[0][0] < result[0][1] <= now
    windows_pair = windows("gestern im Durchschnitt gegenüber", now, 7, "mean")
    pair = windows("gestern verglichen mit vorgestern", now, 7, "mean")
    assert pair[0] == windows_pair[0] and pair[0][0] > pair[1][0]
    pair = windows("today compared to yesterday", now, 7, "mean")
    assert pair[0][1] - pair[0][0] == pytest.approx(pair[1][1] - pair[1][0])
    for q in [
        "heute gestern",
        "heute als gestern als vorgestern",
        "vor einem Jahr",
        "letzte 99 Tage",
        "31.02.2026",
        "gestern von 21:00 bis 18:00",
    ]:
        with pytest.raises(Rejected):
            windows(q, now, 7, "max")
    e = create(hass, "sensor", "salon_temp", "Temperatur", "Salon", "temperature", "°C", "22")
    await rt.catalog.rebuild()
    await grant(rt, user.id, [e])
    out, _ = await say(hass, entry, user.id, "Wie warm war es gestern im Salon im Durchschnitt?")
    assert "Verlaufsdatenbank" in out, out


@pytest.mark.parametrize("installed", ["recorder"], indirect=True)
async def test_actual_recorder(installed):
    hass, entry, user = installed
    rt = entry.runtime_data
    await hass.async_start()
    db = get_instance(hass)
    await asyncio.wait_for(db.async_recorder_ready.wait(), 10)
    attr = {"device_class": "carbon_dioxide", "unit_of_measurement": "ppm"}
    e = create(hass, "sensor", "labco2", "Luft", "Salon", "carbon_dioxide", "ppm", "410")
    light = create(hass, "light", "hall", "Flurlicht", "Flur")
    await rt.catalog.rebuild()
    await grant(rt, user.id, [e, light])
    await asyncio.sleep(0.07)
    start = time()
    hass.states.async_set(e, "700", attr)
    hass.states.async_set(light, "on")
    await asyncio.sleep(0.08)
    hass.states.async_set(e, "unavailable", attr)
    await asyncio.sleep(0.04)
    hass.states.async_set(e, "500", attr)
    hass.states.async_set(light, "off")
    await db.async_block_till_done()
    await asyncio.sleep(0.15)
    for line, expected in [
        ("Wie hoch war der CO₂-Wert heute maximal?", "700"),
        ("Wie hoch war CO₂ heute minimal?", "410"),
        ("Wie hoch war CO₂ in den letzten zwei Stunden im Durchschnitt?", "Aufzeichnung deckt"),
        ("Wie lange war das Flurlicht heute an?", "Belegte Dauer"),
        ("Wann war das Flurlicht zuletzt an?", "Wechsel"),
    ]:
        answer, cid = await say(hass, entry, user.id, line, "rec")
        assert expected in answer, (line, answer)
    actor = await identify(rt, Context(user_id=user.id), None, None)
    item = rt.catalog.live(e)
    r = await rt.recorder.read(actor, item, [(start - 0.03, time())], "mean", True)
    assert 410 < r[0].value < 700 and 0 < r[0].coverage < 1
    print("RECORDER", r)
    await grant(rt, user.id, [e], "revoke")
    with pytest.raises(Rejected, match="denied"):
        await rt.recorder.read(actor, item, [(start, time())], "mean", True)
    assert not rt.provider.calls


async def test_cancellation_keeps_slot(installed, monkeypatch):
    from custom_components.friday_local import retrospect

    hass, entry, user = installed
    rt = entry.runtime_data
    e = create(hass, "sensor", "lab", "Luft", "Studio", "temperature", "°C", "20")
    await rt.catalog.rebuild()
    await grant(rt, user.id, [e])
    actor = await identify(rt, Context(user_id=user.id), None, None)
    item = rt.catalog.live(e)
    jobs = []

    class Slow:
        entity_filter = None

        def async_add_executor_job(self, *args):
            jobs.append(hass.loop.create_future())
            return jobs[-1]

    monkeypatch.setattr(retrospect, "get_instance", lambda _: Slow())

    async def read():
        return await rt.recorder.read(actor, item, [(0, 1)], "max", True)

    t1, t2 = asyncio.create_task(read()), asyncio.create_task(read())
    while len(jobs) < 2:
        await asyncio.sleep(0)
    t1.cancel()
    with pytest.raises(asyncio.CancelledError):
        await t1
    with pytest.raises(Rejected, match="busy"):
        await read()
    assert "20" in (await say(hass, entry, user.id, "Wie warm ist es im Studio?"))[0]
    await grant(rt, user.id, [e], "revoke")
    for j in jobs:
        j.set_result([])
    with pytest.raises(Rejected, match="denied"):
        await t2
    assert not rt.recorder.jobs
