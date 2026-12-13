"""X22. Same fixture and spoken requests for both builds, only tracing varies."""

from __future__ import annotations

import json
import platform
from importlib.metadata import version
from math import ceil
from statistics import median
from time import perf_counter

import pytest
from test_household import create, grant, say


@pytest.mark.parametrize("run", [1, 2, 3])
@pytest.mark.parametrize("tracing", [False, True])
async def test_controlled_series(installed, run, tracing):
    hass, entry, owner = installed
    runtime = entry.runtime_data
    runtime.settings["diagnostic_trace"] = tracing
    lamp = create(hass, "light", "bench_lamp", "Flurlicht", "Flur")
    co2 = create(hass, "sensor", "bench_co2", "Raumluft", "Flur", "carbon_dioxide", "ppm", "891")
    t1 = create(hass, "sensor", "bench_t1", "Lufttemperatur", "Flur", "temperature", "°C", "22")
    t2 = create(hass, "sensor", "bench_t2", "Lufttemperatur", "Bad", "temperature", "°C", "21")
    others = [create(hass, "switch", f"bench_{n}", f"Prüfschalter {n}") for n in range(996)]
    await runtime.catalog.rebuild()
    await grant(runtime, owner.id, [lamp, co2, t1, t2, *others])
    await grant(runtime, owner.id, [lamp], "control")
    assert len(runtime.db.grants) == 1_000

    async def turn_on(call):
        assert call.data["entity_id"] == lamp
        hass.states.async_set(lamp, "on", context=call.context)

    hass.services.async_register("light", "turn_on", turn_on)
    cases = (
        ("co2", "Wie hoch ist CO₂?", "891 ppm"),
        ("comparison", "Welcher Raum ist am wärmsten?", "22 °C"),
        ("control", "Schalte das Flurlicht ein", "eingeschaltet"),
        ("read", "Ist das Flurlicht an?", "eingeschaltet"),
    )
    conversation_id = None
    samples = {label: [] for label, _, _ in cases}
    for repeat in range(26):
        for label, question, expected in cases:
            if label == "control":
                hass.states.async_set(lamp, "off")
            start = perf_counter()
            result, conversation_id = await say(hass, entry, owner.id, question, conversation_id)
            elapsed_ms = (perf_counter() - start) * 1_000
            assert expected in result, (repeat, label, runtime.report())
            if repeat:
                samples[label].append(elapsed_ms)
    assert runtime.provider.calls == runtime.paid.calls == 0
    assert bool(runtime.traces) is tracing
    stats = {
        label: {
            "n": len(values),
            "p50_ms": round(median(values), 3),
            "p95_ms": round(sorted(values)[ceil(len(values) * 0.95) - 1], 3),
        }
        for label, values in samples.items()
    }
    print(
        json.dumps(
            {
                "core": version("homeassistant"),
                "run": run,
                "diagnostic": tracing,
                "release": entry.runtime_data.report()["version"],
                "machine": platform.machine(),
                "targets": 1000,
                "cases": stats,
            }
        )
    )
    assert all(values["p95_ms"] < 250 for values in stats.values())
