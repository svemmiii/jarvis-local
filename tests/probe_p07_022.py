"""Optional ABBA/AA trial. The uninstrumented CI threshold and workload stay in test_responsiveness."""

import asyncio
import gc
import json
import os
import platform
from importlib.metadata import version
from math import ceil
from pathlib import Path
from statistics import median
from time import process_time, thread_time

import pytest
from aiohttp import ClientSession
from homeassistant.core import callback
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.setup import async_setup_component
from p07_server import ANSWER, model_server
from p07_timing import observe_loop, phase_summary
from test_household import create, grant, say
from test_responsiveness import EVENT, NAMES, PERIOD, QUESTION, p95_ms

LONG = os.getenv("P07_LONG") == "1"
TICKS = 6000 if LONG else 120
# Preserve the original saturation test as a distinct workload. One long
# window at that rate opens 300 new sessions. Two sustained windows instead
# use 24 new model sessions and 400 requests in one lighting conversation.
SUSTAINED = os.getenv("P07_SUSTAINED") == "1"
assert not SUSTAINED or LONG
MODEL_STEP = 500 if SUSTAINED else 20
LIGHT_STEP = 30 if SUSTAINED else 6
MODE = os.environ.get("P07_MODE", "off")
SPLIT = os.getenv("P07_SPLIT") == "1"
EXTRA = ("before_emit", "after_emit", "model_start", "model_total", "light_start", "light_total")


def summary(times):
    ordered = sorted(t * 1000 for t in times)
    n = len(ordered)
    return (
        {
            "n": n,
            "p50_ms": round(median(ordered), 4),
            "p95_ms": round(ordered[ceil(n * 0.95) - 1], 4),
            "p99_ms": round(ordered[ceil(n * 0.99) - 1], 4),
            "max_ms": round(ordered[-1], 4),
        }
        if n
        else {"n": 0}
    )


@pytest.mark.asyncio
async def test_extended_p07(installed, monkeypatch):
    assert MODE in {"off", "on", "aa"}
    negative_control = MODE == "aa"
    hass, entry, owner = installed
    loop = asyncio.get_running_loop()
    phase_trace = []
    pauses = []
    gc_start = None
    actions, emitted_at, intervals = [], {}, []
    comparison = "control" if negative_control else "friday"

    def collection(phase, _info):
        nonlocal gc_start
        if phase == "start":
            gc_start = loop.time()
        elif gc_start is not None:
            pauses.append((gc_start, loop.time()))
            gc_start = None

    async with model_server(SPLIT) as server, ClientSession() as session:

        async def drain():
            async with session.get(server + "observations") as response:
                return await response.json()

        monkeypatch.setattr(
            "custom_components.friday_local.runtime.async_get_clientsession", lambda hass: session
        )
        base = server + "v1"
        url = base + "/chat/completions"
        hass.config_entries.async_update_entry(
            entry,
            options={
                **entry.options,
                "presence_enabled": True,
                "diagnostic_trace": MODE == "on",
                "local_url": base,
                "local_model": "p07",
            },
        )
        await hass.config_entries.async_reload(entry.entry_id)
        rt = entry.runtime_data
        lamp = create(hass, "light", "p07_lamp", "Flurlicht", value="off")
        sleeper = create(hass, "input_boolean", "p07_rest", "Schlafstatus", value="off")
        await rt.catalog.rebuild()
        await grant(rt, owner.id, [lamp])
        await grant(rt, owner.id, [sleeper])
        await grant(rt, owner.id, [sleeper], "role", role="sleep")
        # Warm the production conversation path and replay its exact HTTP request in the baseline.
        assert (await say(hass, entry, owner.id, QUESTION))[0] == ANSWER
        (request_body,) = (await drain())["bodies"]
        assert "ausgeschaltet" in (await say(hass, entry, owner.id, "Ist das Flurlicht an?"))[0]

        samples = {}
        start = 0.0

        @callback
        def automation_action(call):
            seq = int(call.data["seq"])
            target = start + seq * PERIOD
            now = loop.time()
            samples["automation"].append(now - target)
            emitted = emitted_at.pop(seq)
            samples["before_emit"].append(emitted - target)
            samples["after_emit"].append(now - emitted)
            actions.append((target, emitted, now))

        @callback
        def state_changed(event):
            seq = event.data["new_state"].attributes["seq"]
            samples["state_listener"].append(loop.time() - (start + seq * PERIOD))

        hass.services.async_register("p07", "record", automation_action)
        automation = {
            "id": "p07_latency",
            "alias": "P07 latency",
            "triggers": [{"trigger": "event", "event_type": EVENT}],
            "actions": [{"action": "p07.record", "data": {"seq": "{{ trigger.event.data.seq }}"}}],
            "mode": "parallel",
            "max": 50,
        }
        # The base HA bootstrap may already have loaded the automation integration.
        config = {"automation": [automation]}
        config_file = Path(hass.config.path("configuration.yaml"))
        await hass.async_add_executor_job(config_file.write_text, json.dumps(config))
        assert await async_setup_component(hass, "automation", config)
        await hass.services.async_call("automation", "reload", blocking=True)
        if not hass.is_running:
            await hass.async_start()
        await hass.async_block_till_done()
        assert hass.states.get("automation.p07_latency").state == "on"
        pooled = {mode: {name: [] for name in NAMES + EXTRA} for mode in ("baseline", comparison)}
        unsubscribe = async_track_state_change_event(hass, [sleeper], state_changed)

        async def until(due):
            await asyncio.sleep(max(0, due - loop.time()))

        async def heartbeat():
            for n in range(TICKS):
                due = start + n * PERIOD
                await until(due)
                samples["heartbeat"].append(loop.time() - due)

        async def events():
            for n in range(TICKS):
                await until(start + n * PERIOD)
                hass.states.async_set(sleeper, "on" if n % 2 else "off", {"seq": n})
                if n % 5 == 0:
                    emitted_at[n] = loop.time()
                    hass.bus.async_fire(EVENT, {"seq": n})

        def record_busy(kind, response, tick):
            # Do not stop a long saturation run at the first rejection. No retry,
            # fallback request, state reset or exemption. The test still fails.
            rt = entry.runtime_data
            assert LONG and not SUSTAINED
            assert response == rt.messages("de").say("busy") and rt.last_error == "busy"
            busy[kind] += 1
            if busy[kind] == 1:
                busy["first_" + kind] = {
                    "number": tick + 1,
                    "sessions": len(rt.dialogs.sessions),
                    "dedup": len(rt.dialogs.seen),
                    "running": rt.provider.running,
                    "queued": rt.provider.waiting,
                }

        async def model_reads(active):
            for n in range(TICKS // MODEL_STEP):
                due = start + n * PERIOD * MODEL_STEP
                await until(due)
                samples["model_start"].append(loop.time() - due)
                if active:
                    answer = (await say(hass, entry, owner.id, QUESTION))[0]
                    if answer != ANSWER:
                        record_busy("model", answer, n)
                else:
                    async with session.post(url, json=request_body) as response:
                        assert (await response.json())["choices"]
                samples["model_total"].append(loop.time() - due)

        async def light_reads(active):
            for n in range(TICKS // LIGHT_STEP):
                due = start + n * PERIOD * LIGHT_STEP
                await until(due)
                samples["light_start"].append(loop.time() - due)
                if active:
                    answer = (await say(hass, entry, owner.id, "Ist das Flurlicht an?", "p07-light"))[0]
                    if "ausgeschaltet" not in answer:
                        record_busy("light", answer, n)
                else:
                    assert hass.states.get(lamp).state == "off"
                samples["light_total"].append(loop.time() - due)

        gc.callbacks.append(collection)
        try:
            for mode in ("baseline", comparison, comparison, "baseline"):
                active = mode == "friday"
                if active and entry.state.value != "loaded":
                    assert await hass.config_entries.async_setup(entry.entry_id)
                if not active and entry.state.value == "loaded":
                    assert await hass.config_entries.async_unload(entry.entry_id)
                await hass.async_block_till_done()
                assert (entry.state.value == "loaded") == active
                if active:
                    assert sleeper in entry.runtime_data.presence.ids
                    assert entry.runtime_data.tracing() == (MODE == "on")
                before = await drain()
                assert not before["bodies"]
                busy = {"model": 0, "light": 0}
                samples = {name: [] for name in NAMES + EXTRA}
                pauses.clear()
                actions.clear()
                emitted_at.clear()
                intervals.clear()
                start = loop.time() + 0.015
                proc, cpu = process_time(), thread_time()
                with observe_loop(loop, intervals):
                    await asyncio.gather(heartbeat(), events(), model_reads(active), light_reads(active))
                    if LONG:
                        await until(start + TICKS * PERIOD)
                elapsed = loop.time() - start
                costs = process_time() - proc, thread_time() - cpu
                await hass.async_block_till_done()
                after = await drain()
                assert len(after["bodies"]) + busy["model"] == TICKS // MODEL_STEP
                assert all(body == request_body for body in after["bodies"])
                assert not emitted_at
                assert [len(samples[name]) for name in NAMES] == [TICKS, TICKS, TICKS // 5]
                if LONG:
                    assert len(actions) >= 1000
                gc_data = [(a, b) for a, b in pauses if start <= a <= start + elapsed]
                phase = phase_summary(mode, start, actions, intervals, gc_data)
                phase.update(
                    busy=busy,
                    model_requests=len(after["bodies"]),
                    seconds=round(elapsed, 5),
                    process_ms=round(costs[0] * 1000, 3),
                    thread_ms=round(costs[1] * 1000, 3),
                    server_ms=round((after["cpu"] - before["cpu"]) * 1000, 3) if SPLIT else None,
                    collections=summary(b - a for a, b in gc_data),
                    gc_ms=round(sum(b - a for a, b in gc_data) * 1000, 3),
                    metrics={name: summary(values) for name, values in samples.items()},
                    trace_count=len(entry.runtime_data.traces) if active else 0,
                )
                for name, values in samples.items():
                    pooled[mode][name].extend(values)
                phase_trace.append(phase)
                print("PHASE12", json.dumps(phase), flush=True)
        finally:
            gc.callbacks.remove(collection)
            unsubscribe()
    deltas = {name: p95_ms(pooled[comparison][name]) - p95_ms(pooled["baseline"][name]) for name in NAMES}
    result = {
        "core": version("homeassistant"),
        "machine": platform.machine(),
        "python": platform.python_version(),
        "comparison": comparison,
        "mode": MODE,
        "split": SPLIT,
        "long": LONG,
        "sustained": SUSTAINED,
        "model_step": MODEL_STEP,
        "light_step": LIGHT_STEP,
        "ticks": TICKS,
        "rejected": sum(phase["busy"][key] for phase in phase_trace for key in ("light", "model")),
        "delta_ms": {k: round(v, 5) for k, v in deltas.items()},
        "measurements": {m: {k: summary(v) for k, v in group.items()} for m, group in pooled.items()},
    }
    print("P07EXT", json.dumps(result), flush=True)
    assert max(deltas.values()) <= 50, deltas
    assert result["rejected"] == 0, "Busy responses under load"
