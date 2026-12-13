"""X22. Measure single registry lookups and full state callbacks in a temporary HA home."""

import asyncio
import json
from importlib.metadata import version
from math import ceil
from time import perf_counter_ns, thread_time_ns

import pytest
from test_household import create, grant


def summary(samples):
    ordered = sorted(samples)
    return {
        label: round(ordered[ceil(q * len(ordered)) - 1] / 1000, 3)
        for label, q in (("p50_us", 0.5), ("p95_us", 0.95), ("max_us", 1))
    }


async def measure(run):
    times, cpu = [], []
    for group in range(21):
        for i in range(100):
            start = perf_counter_ns()
            thread = thread_time_ns()
            run(i)
            took = thread_time_ns() - thread
            delta = perf_counter_ns() - start
            if group:
                times.append(delta)
                cpu.append(took)
        await asyncio.sleep(0)
    return {"n": len(times), "wall": summary(times), "thread": summary(cpu)}


@pytest.mark.parametrize("enabled", [False, True])
async def test_registry_cost(installed, enabled):
    h, entry, owner = installed
    rt = entry.runtime_data
    rt.settings.update(presence_enabled=enabled)
    source = create(h, "input_boolean", "rest", "Schlafstatus", "Atelier")
    lights = [create(h, "light", f"fixture_{i}", f"Leselicht {i}", f"Raum {i % 20}") for i in range(999)]
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [source])
    await grant(rt, owner.id, [source], "role", role="sleep")
    await h.async_block_till_done()
    assert (source in rt.presence.ids) == enabled
    assert len(rt.catalog.items) >= 1000
    catalog = rt.catalog

    def lookup(i):
        eid = lights[i % 32]
        assert catalog.live(eid) == catalog.items[eid]

    transitions = 0

    def state(i):
        nonlocal transitions
        value = "off" if i % 2 else "on"
        h.states.async_set(source, value, {"seq": i})
        if enabled:
            assert rt.presence.rest == ("awake" if i % 2 else "asleep")
        else:
            assert rt.presence.rest == "unknown"
        transitions += 1

    results = {"ha": version("homeassistant"), "presence": enabled, "entities": len(rt.catalog.items)}
    results["lookup"] = await measure(lookup)
    results["state"] = await measure(state)
    assert transitions == 2100 and not rt.provider.calls and not rt.db.jobs
    print("REGISTRY11 " + json.dumps(results))
