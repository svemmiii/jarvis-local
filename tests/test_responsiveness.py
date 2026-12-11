"""P07. Measure additional HA scheduling delay under controlled, identical local work."""

import asyncio
import gc
import json
import os
import platform
from contextlib import nullcontext
from importlib.metadata import version
from math import ceil
from pathlib import Path
from time import thread_time
from unittest.mock import AsyncMock

import pytest
from aiohttp import ClientSession, test_utils, web
from homeassistant.core import callback
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.setup import async_setup_component
from p07_timing import observe_loop, phase_summary
from test_history import payload
from test_household import create, grant, say

TICKS = 120
PERIOD = 0.005
IO_DELAY = 0.075
QUESTION = "Wie hoch ist der Mount Everest?"
ANSWER = "Die Antwort des Prüfservers."
EVENT = "p07_scheduled"
NAMES = ("heartbeat", "state_listener", "automation")


def p95_ms(seconds):
    return sorted(seconds)[ceil(0.95 * len(seconds)) - 1] * 1000


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "negative_control",
    [False, True] if os.environ.get("FRIDAY_LATENCY_AA") == "1" else [False],
    ids=lambda control: "baseline_control" if control else "friday",
)
async def test_event_loop_responsiveness(installed, monkeypatch, negative_control):
    hass, entry, owner = installed
    loop = asyncio.get_running_loop()
    app = web.Application()
    payloads = []
    detail = os.environ.get("FRIDAY_LATENCY_DETAIL") == "1"
    instrument = detail or os.environ.get("FRIDAY_LATENCY_TRACE") == "1"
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

    async def slow_model(request):
        payloads.append(await request.json())
        await asyncio.sleep(IO_DELAY)
        text = json.dumps({"intent": "answer", "text": ANSWER})
        return web.json_response({"choices": [{"message": {"content": text}}]})

    app.router.add_post("/v1/chat/completions", slow_model)
    async with test_utils.TestServer(app) as server, ClientSession() as session:
        # Literal loopback only. Both clients share a connector without host mDNS/discovery.
        monkeypatch.setattr(
            "custom_components.friday_local.runtime.async_get_clientsession", lambda hass: session
        )
        base = str(server.make_url("/v1"))
        url = str(server.make_url("/v1/chat/completions"))
        hass.config_entries.async_update_entry(
            entry,
            options={**entry.options, "presence_enabled": True, "local_url": base, "local_model": "p07"},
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
        request_body = payloads.pop()
        assert "ausgeschaltet" in (await say(hass, entry, owner.id, "Ist das Flurlicht an?"))[0]

        samples = {}
        start = 0.0

        @callback
        def automation_action(call):
            seq = int(call.data["seq"])
            target = start + seq * PERIOD
            now = loop.time()
            samples["automation"].append(now - target)
            if instrument:
                actions.append((target, emitted_at[seq], now))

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
        pooled = {mode: {name: [] for name in NAMES} for mode in ("baseline", comparison)}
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
                    if instrument:
                        emitted_at[n] = loop.time()
                    hass.bus.async_fire(EVENT, {"seq": n})

        async def model_reads(active):
            for n in range(6):
                await until(start + n * 0.1)
                if active:
                    assert (await say(hass, entry, owner.id, QUESTION))[0] == ANSWER
                else:
                    async with session.post(url, json=request_body) as response:
                        assert (await response.json())["choices"]

        async def light_reads(active):
            for n in range(20):
                await until(start + n * 0.03)
                if active:
                    assert (
                        "ausgeschaltet"
                        in (await say(hass, entry, owner.id, "Ist das Flurlicht an?", "p07-light"))[0]
                    )
                else:
                    assert hass.states.get(lamp).state == "off"

        if instrument:
            gc.callbacks.append(collection)
        try:
            # ABBA counterbalances order. Entry setup, unload and initial catalog builds are untimed.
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
                start = loop.time() + 0.015
                samples = {name: [] for name in NAMES}
                pauses.clear()
                actions.clear()
                emitted_at.clear()
                intervals.clear()
                with observe_loop(loop, intervals, detail=detail) if instrument else nullcontext():
                    await asyncio.gather(heartbeat(), events(), model_reads(active), light_reads(active))
                await hass.async_block_till_done()
                assert [len(samples[name]) for name in NAMES] == [TICKS, TICKS, TICKS // 5]
                assert payloads == [request_body] * 6
                payloads.clear()
                if instrument:
                    phase_trace.append(phase_summary(mode, start, actions, intervals, pauses))
                for name in NAMES:
                    pooled[mode][name].extend(samples[name])
        finally:
            if instrument:
                gc.callbacks.remove(collection)
            unsubscribe()

    rows = {}
    deltas = []
    for name in NAMES:
        baseline = p95_ms(pooled["baseline"][name])
        active = p95_ms(pooled[comparison][name])
        deltas.append(active - baseline)
        rows[name] = {
            "n_per_mode": len(pooled["baseline"][name]),
            "baseline_p95_ms": round(baseline, 3),
            f"{comparison}_p95_ms": round(active, 3),
            "delta_ms": round(active - baseline, 3),
        }
    print(
        json.dumps(
            {
                "core": version("homeassistant"),
                "machine": platform.machine(),
                "comparison": comparison,
                "p07": rows,
                "phase_trace": phase_trace,
            }
        )
    )
    assert max(deltas) <= 50, rows


async def measure_turn(loop, conversation):
    wall, cpu = loop.time(), thread_time()
    wall_peak = cpu_peak = 0.0
    handle = None

    def heartbeat():
        nonlocal wall, cpu, wall_peak, cpu_peak, handle
        now_wall, now_cpu = loop.time(), thread_time()
        wall_peak = max(wall_peak, now_wall - wall)
        cpu_peak = max(cpu_peak, now_cpu - cpu)
        wall, cpu = now_wall, now_cpu
        handle = loop.call_soon(heartbeat)

    heartbeat()
    start = loop.time()
    try:
        text, _ = await conversation
        elapsed = loop.time() - start
        await asyncio.sleep(0)
    finally:
        handle.cancel()
    return text, elapsed, wall_peak, cpu_peak


@pytest.mark.asyncio
async def test_large_registry_lookup(installed):
    """Measure uninterrupted work through HA on both device and general-knowledge queries."""
    hass, entry, owner = installed
    rt = entry.runtime_data
    target = create(hass, "light", "large_light", "Leselampe", "Flur", value="on")
    others = [
        create(hass, "switch", f"load_{i}", f"Verbraucher {i}", f"Zimmer {i % 20}") for i in range(7999)
    ]
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [target, *others])
    assert len(rt.db.grants) == 8000
    rt.settings.update(local_url="http://127.0.0.1", local_model="fixture")
    rt.provider.request = AsyncMock(return_value=payload("Rund 8849 Meter."))
    loop = asyncio.get_running_loop()
    for case, line, expected in (
        ("light", "Ist das Licht im Flur an?", "eingeschaltet"),
        ("model", QUESTION, "8849"),
    ):
        turns, wall_peaks, cpu_peaks = [], [], []
        for turn in range(9):
            text, elapsed, wall, cpu = await measure_turn(
                loop, say(hass, entry, owner.id, line, f"large-{case}")
            )
            assert expected in text
            if turn:
                turns.append(elapsed)
                wall_peaks.append(wall)
                cpu_peaks.append(cpu)
        print(
            json.dumps(
                {
                    "large_targets": len(rt.db.grants),
                    "case": case,
                    "measured_turns": len(turns),
                    "turn_p95_ms": round(p95_ms(turns), 3),
                    "longest_wall_ms": round(max(wall_peaks) * 1000, 3),
                    "longest_thread_cpu_ms": round(max(cpu_peaks) * 1000, 3),
                }
            )
        )
        paths = [c.args[1] for c in rt.provider.request.await_args_list]
        assert paths.count("/chat/completions") == (9 if case == "model" else 0)
        assert paths.count("/health?metrics=true") == (1 if case == "model" else 0)
        assert len(paths) == (10 if case == "model" else 0)
        assert p95_ms(cpu_peaks) <= 50, cpu_peaks


async def test_many_derived(installed):
    """Expose many safe sensor values without a database copy or a blocking domain scan."""
    from time import perf_counter

    hass, entry, owner = installed
    rt = entry.runtime_data
    rt.settings.update(everyday=True, wide_read=True)
    create(hass, "sensor", "scaled_home_air", "CO₂ Zuhause", kind="carbon_dioxide", unit="ppm", value="803")
    await rt.catalog.rebuild()
    for size in (1000, 3000, 8000, 10000):
        for n in range(len(rt.catalog.items), size):
            create(hass, "sensor", f"supply_{n}", f"Meter {n}", kind="power", unit="W", value="0")
        start = perf_counter()
        await rt.catalog.rebuild()
        rebuild = perf_counter() - start
        assert len(rt.automatic) > size - 12
        turns = []
        for n in range(10):
            response, elapsed, wall, cpu = await measure_turn(
                hass.loop, say(hass, entry, owner.id, "Wie ist der CO₂-Wert in der Wohnung?", "wide")
            )
            assert "803" in response, response
            turns.append(elapsed)
        print("AUTO_SCALE", size, len(rt.automatic), round(1000 * rebuild, 2), round(p95_ms(turns), 2))
        assert not rt.db.grants and not rt.provider.calls
        assert p95_ms(turns) < 250
