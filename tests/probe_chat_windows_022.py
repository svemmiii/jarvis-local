"""X22. Measure HA snapshots in successful conversations. No transcript is modified."""

import asyncio
import gc
import json
from time import perf_counter_ns, thread_time_ns
from unittest.mock import patch

import pytest
from homeassistant.components import conversation
from test_household import create, grant, say


@pytest.mark.parametrize(("run", "length"), [(1, 1000), (1, 25), (2, 25), (2, 1000)])
async def test_native_history_cost(installed, run, length):
    h, entry, owner = installed
    rt = entry.runtime_data
    lamp = create(h, "light", "desk", "Bogenlampe", "Atelier", value="off")
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [lamp])
    text = "Ist die Bogenlampe an?"
    assert "ausgeschaltet" in (await say(h, entry, owner.id, text, "warmup"))[0]
    await h.async_block_till_done()
    original = conversation.ChatLog.as_dict
    snapshots = contents = snapshot_cpu = gc_start = snapshot_gc = 0
    in_snapshot = False
    pauses = []
    windows = []

    def collect(phase, _info):
        nonlocal gc_start, snapshot_gc
        if phase == "start":
            gc_start = perf_counter_ns()
        elif gc_start:
            duration = perf_counter_ns() - gc_start
            pauses.append(duration)
            if in_snapshot:
                snapshot_gc += duration
            gc_start = 0

    def snapshot(chat):
        nonlocal snapshots, contents, in_snapshot, snapshot_cpu
        if not chat.conversation_id.startswith("cost-"):
            return original(chat)
        snapshots += 1
        contents += len(chat.content)
        start = thread_time_ns()
        in_snapshot = True
        try:
            return original(chat)
        finally:
            in_snapshot = False
            snapshot_cpu += thread_time_ns() - start

    gc.callbacks.append(collect)
    try:
        with patch.object(conversation.ChatLog, "as_dict", snapshot):
            for start in range(0, 1000, 250):
                before = snapshots, contents, snapshot_cpu, snapshot_gc
                pauses.clear()
                elapsed = []
                cpu = thread_time_ns()
                for i in range(start, start + 250):
                    cid = f"cost-{i // length}"
                    t = perf_counter_ns()
                    response, returned = await say(h, entry, owner.id, text, cid)
                    elapsed.append(perf_counter_ns() - t)
                    assert "ausgeschaltet" in response and returned == cid, (i, response)
                    await asyncio.sleep(0)
                used = thread_time_ns() - cpu
                windows.append(
                    dict(
                        end=start + 250,
                        p95_ms=round(sorted(elapsed)[237] / 1e6, 4),
                        cpu_ms=round(used / 1e6, 3),
                        snapshots=snapshots - before[0],
                        contents=contents - before[1],
                        snapshot_cpu_ms=round((snapshot_cpu - before[2]) / 1e6, 3),
                        gc_wall_ms=round(sum(pauses) / 1e6, 3),
                        snapshot_gc_wall_ms=round((snapshot_gc - before[3]) / 1e6, 3),
                        max_gc_ms=round(max(pauses, default=0) / 1e6, 3),
                    )
                )
    finally:
        gc.callbacks.remove(collect)
    print("CHAT24", json.dumps(dict(run=run, length=length, windows=windows)), flush=True)
    assert not rt.provider.calls and not rt.requests and not rt.counts["rejected"]
    assert len(rt.dialogs.sessions) <= 32 and len(rt.dialogs.seen) <= 512
