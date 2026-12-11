"""Bound a real HA Recorder result and reject history from a former registry identity."""

import asyncio
from time import perf_counter, time

import pytest
from homeassistant.core import Context
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.recorder import get_instance
from test_household import create, grant

from custom_components.friday_local.access import identify
from custom_components.friday_local.model import Rejected


@pytest.mark.parametrize("installed", ["recorder"], indirect=True)
async def test_large_history_and_replaced_source(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data
    await hass.async_start()
    db = get_instance(hass)
    await asyncio.wait_for(db.async_recorder_ready.wait(), 10)
    eid = create(hass, "sensor", "history_meter", "Reading", kind="power", unit="W", value="201")
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [eid])
    actor = await identify(rt, Context(user_id=owner.id), None, None)
    item = rt.catalog.live(eid)
    since = time()
    attrs = {"device_class": "power", "unit_of_measurement": "W"}
    for n in range(10015):
        hass.states.async_set(eid, str(200 + n % 2), attrs)
        if n % 64 == 0:
            await asyncio.sleep(0)
    await db.async_block_till_done()
    until = time()
    began = perf_counter()
    with pytest.raises(Rejected, match="history_limit"):
        await rt.recorder.read(actor, item, [(since, until)], "max", True)
    print("RECORDER_CAP_MS", round(1000 * (perf_counter() - began), 2))
    registry = er.async_get(hass)
    registry.async_remove(eid)
    hass.states.async_remove(eid)
    replacement = registry.async_get_or_create(
        "sensor",
        "fixture",
        "replacement",
        suggested_object_id="history_meter",
        original_name="New meter",
        original_device_class="power",
        unit_of_measurement="W",
    )
    assert replacement.entity_id == eid and replacement.created_at.timestamp() > until
    hass.states.async_set(eid, "5", attrs)
    await rt.catalog.rebuild()
    with pytest.raises(Rejected, match="denied"):
        await rt.recorder.read(actor, item, [(since, until)], "max", True)
    await grant(rt, owner.id, [eid])
    with pytest.raises(Rejected, match="history_empty"):
        await rt.recorder.read(actor, rt.catalog.live(eid), [(since, until)], "max", True)
    assert not rt.provider.calls
