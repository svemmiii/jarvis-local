"""X22. Completed recorder futures may still have a scheduled cleanup callback."""

import asyncio

import pytest
from homeassistant.core import Context
from test_household import create, grant

from custom_components.friday_local import retrospect
from custom_components.friday_local.access import identify
from custom_components.friday_local.model import Rejected


@pytest.mark.parametrize("running", [0, 1, 2])
async def test_only_running_queries_take_slots(installed, monkeypatch, running):
    hass, entry, owner = installed
    rt = entry.runtime_data
    eid = create(hass, "sensor", "history", "Klima", "Studio", "temperature", "°C", "20")
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [eid])
    actor = await identify(rt, Context(user_id=owner.id), None, None)
    item = rt.catalog.live(eid)
    calls = []

    class Database:
        entity_filter = None

        def async_add_executor_job(self, *args):
            calls.append(args[2])
            done = hass.loop.create_future()
            done.set_result([])
            return done

    monkeypatch.setattr(retrospect, "get_instance", lambda _: Database())
    jobs = rt.recorder.jobs
    old = [hass.loop.create_future() for _ in range(2)]
    for i, job in enumerate(old):
        jobs.add(job)
        if i >= running:
            job.set_result([])
    try:
        if running == 2:
            with pytest.raises(Rejected, match="busy"):
                await rt.recorder.read(actor, item, [(0, 1)], "max", True)
            assert not calls
        else:
            for _ in range(5):
                assert await rt.recorder.read(actor, item, [(0, 1)], "max", True) == []
                assert len(jobs) <= 2
            assert calls == [eid] * 5
        await asyncio.sleep(0)
        assert jobs == set(old[:running])
    finally:
        for job in old:
            if not job.done():
                job.set_result([])
            rt.recorder.finished(job)
