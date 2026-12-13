"""X22. Measure identical requests with a filled 20-pair window, with and without tracing.

The event loop thread clock includes the HA conversation machinery. This is a
controlled cost comparison, kept separate from all P05 and P07 gates.
"""

import json
from importlib.metadata import version
from math import ceil
from statistics import median
from time import perf_counter_ns, thread_time_ns

import pytest
from test_household import create, grant, say
from test_v014 import bind


def stats(times):
    return dict(
        n=len(times),
        median_us=round(median(times) / 1000, 2),
        p95_us=round(sorted(times)[ceil(0.95 * len(times)) - 1] / 1000, 2),
    )


@pytest.mark.parametrize("run", [1, 2, 3])
@pytest.mark.parametrize("trace", [False, True])
async def test_window_cost(installed, run, trace):
    h, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(diagnostic_trace=trace)
    area = "Atelier"
    light = create(h, "light", "canopy", "Bogenlampe", area, value="on")
    sensor = create(h, "sensor", "display", "Studioluft", area, "carbon_dioxide", "ppm", "787")
    temp = create(h, "sensor", "therm", "Wandfühler", area, "temperature", "°C", "19")
    other = [create(h, "switch", f"module_{n}", f"Modul {n}") for n in range(997)]
    await rt.catalog.rebuild()
    await grant(rt, user.id, [light, temp, sensor, *other])
    await grant(rt, user.id, [light], "control")
    assert len(rt.db.grants) == 1000
    calls = []
    bind(h, "light", "turn_on turn_off", calls)
    cases = (
        ("state", "Ist die Bogenlampe an?", "eingeschaltet"),
        ("air", "Wie hoch ist CO₂?", "787 ppm"),
        ("area", "Ist das Licht im Atelier an?", "eingeschaltet"),
        ("metric", "Wie warm ist es im Atelier?", "19 °C"),
        ("control", "Schalte die Bogenlampe ein", "eingeschaltet"),
    )
    wall = {key: [] for key, _, _ in cases}
    cpu = {key: [] for key in wall}
    cid = "bench15"
    for r in range(64):
        for key, text, expected in cases:
            if key == "control":
                h.states.async_set(light, "off")
            n = len(calls)
            a, b = perf_counter_ns(), thread_time_ns()
            response, reply_id = await say(h, entry, user.id, text, cid)
            elapsed = thread_time_ns() - b
            duration = perf_counter_ns() - a
            assert expected in response and reply_id == cid, (text, response)
            assert len(calls) == n + int(key == "control")
            if key == "control":
                assert calls[-1][:2] == ("turn_on", light)
            if r >= 4:
                wall[key].append(duration)
                cpu[key].append(elapsed)
    sess = rt.dialogs.sessions[(user.id, "assist:text", cid)]
    assert sess.turns == 20 and sess.sequence == 320 and sess.usage() <= 65536
    size = sess.usage()
    batches = []
    for _ in range(15):
        start = thread_time_ns()
        for _ in range(100):
            assert sess.usage() == size
        batches.append((thread_time_ns() - start) / 100)
    assert len(calls) == 64 and not rt.provider.calls and not rt.paid.calls
    assert bool(rt.traces) == trace
    await grant(rt, user.id, [light], "block")
    prior = len(calls)
    for question in (cases[0][1], cases[-1][1]):
        answer, _ = await say(h, entry, user.id, question, cid)
        assert "eingeschaltet" not in answer and len(calls) == prior
    assert not rt.provider.calls and not rt.paid.calls
    row = {
        "run": run,
        "tracing": trace,
        "ha": version("homeassistant"),
        "sources": 1000,
        "window": size,
        "size_cpu": stats(batches),
        "service_calls": len(calls),
        "wall": {k: stats(x) for k, x in wall.items()},
        "cpu": {k: stats(x) for k, x in cpu.items()},
    }
    print("COST15 " + json.dumps(row))
