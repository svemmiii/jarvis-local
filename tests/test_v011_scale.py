"""Isolated Assist measurements with realistic registry-to-grant ratios."""

import json
from math import ceil
from statistics import median
from time import perf_counter

from test_household import create, grant, say


async def test_growth_to_ten_thousand(installed):
    hass, entry, user = installed
    rt = entry.runtime_data
    await rt.catalog.rebuild()
    co2 = create(hass, "sensor", "scale_co2", "CO₂ Zuhause", "", "carbon_dioxide", "ppm", "820")
    some = []
    for n in range(83):
        some.append(create(hass, "switch", f"allowed_{n}", f"Lampe {n}"))
    await rt.catalog.rebuild()
    await grant(rt, user.id, [co2, *some])
    for size in (1_000, 3_000, 8_000, 10_000):
        for n in range(len(rt.catalog.items), size):
            create(hass, "sensor", f"scale_{n}", f"Fühler {n}", kind="temperature", unit="°C", value="22")
        # Drain the pending registry change notifications before taking a synchronization point.
        await hass.async_block_till_done()
        start = perf_counter()
        await rt.catalog.rebuild()
        rebuild = perf_counter() - start
        assert len(rt.catalog.items) == size and len(rt.db.grants) == 84
        times = []
        for _ in range(14):
            start = perf_counter()
            result, _ = await say(hass, entry, user.id, "Wie ist der CO₂-Wert in der Wohnung?", "scale")
            times.append((perf_counter() - start) * 1000)
            assert "820 ppm" in result
        record = {
            "indexed": size,
            "granted": len(rt.db.grants),
            "rebuild_ms": round(rebuild * 1000, 1),
            "median_ms": round(median(times), 2),
            "max_ms": round(max(times), 2),
            "p95_ms": round(sorted(times)[ceil(0.95 * len(times)) - 1], 2),
            "storage_bytes": rt.db.bytes,
            "model_calls": rt.provider.calls + rt.paid.calls,
        }
        print("Registry scale", json.dumps(record))
        assert max(times) < 250 and rt.db.bytes < 50_000_000 and not record["model_calls"]
    create(hass, "sensor", "excess", "Excess")
    await rt.catalog.rebuild()
    assert rt.catalog.over_limit and not rt.catalog.items
