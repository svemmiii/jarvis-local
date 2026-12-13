"""Measure registry publication, person changes, trace encoding and on-demand admin cost."""

import asyncio
import json
from time import perf_counter, thread_time

import pytest
from homeassistant.helpers import entity_registry as er
from probe_p07_022 import summary
from test_household import create, grant, say

from custom_components.friday_local import policy, trace_data


def measure(n, invoke):
    wall, cpu = [], []
    for i in range(n + 5):
        a, b = perf_counter(), thread_time()
        invoke(i)
        if i >= 5:
            wall.append(perf_counter() - a)
            cpu.append(thread_time() - b)
    return {"wall": summary(wall), "cpu": summary(cpu)}


@pytest.mark.parametrize("index", range(3))
async def test_profile_registry(installed, index):
    h, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(presence_enabled=True, diagnostic_trace=True)
    tracker = create(h, "device_tracker", "jasper", "Orbit", value="home")
    attrs = {"source": tracker, "device_trackers": [tracker], "user_id": user.id}
    person = create(h, "person", "planet", "Planet", value="home", attrs=attrs, platform="person")
    lights = [create(h, "light", f"star_{i}", f"Licht {i}") for i in range(998)]
    await h.async_block_till_done()
    await rt.catalog.rebuild()
    await grant(rt, user.id, lights)
    await grant(rt, user.id, [tracker])
    await grant(rt, user.id, [person])
    await grant(rt, user.id, [person], "role", role="gps")
    assert set(rt.presence.ids) == {person, tracker}
    assert len(rt.db.grants) == 1000
    data = {"run": index + 1}

    def observe(i):
        h.states.async_set(person, "home", dict(attrs, seq=i))
        assert rt.presence.delegates.get(person) == tracker

    data["same_person"] = measure(300, observe)
    data["unrelated"] = measure(300, lambda i: h.states.async_set(lights[2], "off", {"seq": i}))
    data["bind"] = measure(100, lambda i: rt.presence.bind())
    data["live"] = measure(2000, lambda i: rt.catalog.live(lights[i % 32]))
    for i in range(65):
        answer = await say(h, entry, user.id, "Ist Licht 0 an?", "star")
        assert "ausgeschaltet" in answer[0], answer
    rows = [d for _, d in rt.traces]
    assert len(rows) == 64 and not rt.provider.calls
    data["sum_sizes"] = measure(500, lambda i: sum(rt.trace_sizes))
    data["trace_format"] = measure(200, lambda i: json.dumps(rows[i % 64], indent=2).encode())
    data["summary"] = measure(100, lambda i: trace_data.latency_summary(rows))
    data["report"] = measure(100, lambda i: rt.report())
    rt.settings.update(everyday=True, wide_read=True)
    for n in range(7000):
        create(h, "sensor", f"watt_{n}", f"Meter {n}", kind="power", unit="W", value="0")
        if n % 128 == 0:
            await asyncio.sleep(0)
    await h.async_block_till_done()
    await rt.catalog.rebuild()
    policy.rebuild(rt)
    assert len(rt.catalog.items) == 8000 and len(rt.automatic) >= 7000
    data["policy_full"] = measure(10, lambda i: policy.rebuild(rt))
    data["policy_one"] = measure(100, lambda i: policy.rebuild(rt, [lights[i % 32]]))
    reg = er.async_get(h)
    data["patch"] = measure(60, lambda i: rt.catalog._patch([lights[i % 32]]))
    # Explicit name changes force a full publication, including all runtime callbacks.
    for step in range(3):
        reg.async_update_entity(lights[0], name=f"Neu {step}")
        await h.async_block_till_done()
        loop = h.loop
        gaps = []
        measuring = True

        async def sample():
            last = loop.time()
            while measuring:
                await asyncio.sleep(0)
                now = loop.time()
                gaps.append(now - last)
                last = now

        pulse = asyncio.create_task(sample())
        await asyncio.sleep(0)
        start = loop.time()
        await rt.catalog.rebuild()
        elapsed = loop.time() - start
        measuring = False
        await pulse
        assert rt.catalog.items[lights[0]].name.endswith(f"Neu {step}")
        assert len(rt.automatic) >= 7000
        data.setdefault("publication", []).append(
            {"duration_ms": round(elapsed * 1000, 3), "gaps": summary(gaps)}
        )
    print("COST12", json.dumps(data), flush=True)
