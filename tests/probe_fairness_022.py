"""Finite local bursts, no artificial sleep between consecutive HA replies."""

import asyncio
import json
from importlib.metadata import version
from math import ceil
from time import thread_time

import pytest
from test_runtime import message
from test_v014 import lamp

N = 64
QUESTION = "Ist das Fensterlicht an?"


@pytest.mark.parametrize("channel", ["assist", "runtime"])
async def test_ready_work_during_back_to_back_reads(installed, channel):
    hass, _, owner = installed
    rt, _, calls, ask = await lamp(installed)
    loop = hass.loop

    async def read():
        if channel == "assist":
            return await ask(QUESTION, "burst")
        return (await rt.handle(message(owner, QUESTION), "burst"))[0]

    assert "ausgeschaltet" in await read()
    await hass.async_block_till_done()
    delays, completed_at, costs = [], [], []

    def ready(queued):
        delays.append((loop.time() - queued) * 1000)
        completed_at.append(len(costs))

    start, cpu = loop.time(), thread_time()
    for _ in range(N):
        queued = loop.time()
        loop.call_soon(ready, queued)
        assert "ausgeschaltet" in await read()
        costs.append((loop.time() - queued) * 1000)
    total_ms = (loop.time() - start) * 1000
    cpu_ms = (thread_time() - cpu) * 1000
    # Flush any markers still waiting after the final answer in older builds.
    await asyncio.sleep(0)
    assert len(delays) == N
    assert not calls and not rt.requests and not rt.provider.calls
    assert not rt.report()["capacity_rejections"]
    before_reply = sum(n <= i for i, n in enumerate(completed_at))
    result = {
        "ha": version("homeassistant"),
        "channel": channel,
        "requests": N,
        "ready_before_reply": before_reply,
        "marker_p95_ms": round(sorted(delays)[ceil(0.95 * N) - 1], 4),
        "answer_p95_ms": round(sorted(costs)[ceil(0.95 * N) - 1], 4),
        "total_ms": round(total_ms, 4),
        "thread_ms": round(cpu_ms, 4),
        "completed_at_marker": completed_at,
        "marker_ms": [round(x, 4) for x in delays],
        "answer_ms": [round(x, 4) for x in costs],
    }
    print("FAIR31", json.dumps(result), flush=True)
    assert before_reply == N
