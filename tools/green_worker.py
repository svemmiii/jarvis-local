"""Fresh, private HA processes for Green resource comparisons and the restart endurance run."""

import argparse
import asyncio
import gc
import json
import logging
import math
import shutil
import socket
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = "friday_local"
SENSOR = "sensor.green_co2"
LAMP = "light.green_lamp"
STANDARD = (15, 600, 600, 300)
HOUR = 3600


def memory():
    """Report bytes. PSS is optional when the kernel hides smaps."""
    data = {}
    for line in Path("/proc/self/status").read_text().splitlines():
        key, _, val = line.partition(":")
        if key in {"VmRSS", "VmHWM"}:
            data[key] = int(val.split()[0]) * 1024
    try:
        for line in Path("/proc/self/smaps_rollup").read_text().splitlines():
            if line.startswith("Pss:"):
                data["Pss"] = int(line.split()[1]) * 1024
    except PermissionError, FileNotFoundError:
        pass
    data["fd"] = len(list(Path("/proc/self/fd").iterdir()))
    data["tasks"] = len(asyncio.all_tasks())
    data["cpu_s"] = time.process_time()
    return data


def children():
    ids = set()
    for path in Path("/proc/self/task").glob("*/children"):
        try:
            ids.update(path.read_text().split())
        except FileNotFoundError:
            pass
    return len(ids)


def storage(home):
    files = [p for p in (home / ".storage").glob("friday_local*") if p.is_file()]
    return {"files": len(files), "bytes": sum(p.stat().st_size for p in files)}


def distribution(values):
    nums = sorted(values)
    return dict(
        n=len(nums),
        p50=statistics.median(nums),
        p95=nums[math.ceil(0.95 * len(nums)) - 1],
        p99=nums[math.ceil(0.99 * len(nums)) - 1],
        maximum=nums[-1],
    )


def summarize(samples, start, cpu):
    return dict(
        seconds=time.monotonic() - start,
        cpu_s=time.process_time() - cpu,
        rss=distribution([v["VmRSS"] for v in samples]),
        pss=distribution([v["Pss"] for v in samples]) if all("Pss" in v for v in samples) else None,
        process_hwm=samples[-1]["VmHWM"],
        children=children(),
    )


def heartbeat(path, row):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")
    tmp.replace(path)


async def period(duration, count, turn=None):
    before = time.monotonic()
    cpu = time.process_time()
    samples = [memory()]
    elapsed = []
    for i in range(count):
        await asyncio.sleep(max(0, before + i * duration / count - time.monotonic()))
        if turn:
            start = time.monotonic()
            await turn(i)
            elapsed.append((time.monotonic() - start) * 1000)
        samples.append(memory())
    await asyncio.sleep(max(0, before + duration - time.monotonic()))
    samples.append(memory())
    result = summarize(samples, before, cpu)
    result["timing_ms"] = distribution(elapsed) if elapsed else None
    return result


async def saturation(hass, registry, rt, query):
    """Same 1,000 entity events for A and B. B adds a held local model, four waiters and local reads."""
    started = asyncio.Event()
    stalled = asyncio.Event()
    pending = []
    count = 0
    reads = []
    switch_ms = None
    before = time.monotonic()
    cpu = time.process_time()
    samples = [memory()]
    if rt:
        from custom_components.friday_local.model import Rejected

        original = rt.provider.request
        prior = dict(rt.settings)
        rt.settings.update(
            local_url="http://127.0.0.1", local_model="fixture", cold=False, auto_model=False
        )

        async def hold(base, path, token, body=None, timeout=None):
            if path == "/health?metrics=true":
                return {"status": "ok", "model": "fixture", "is_idle_unloaded": False}
            assert path == "/chat/completions"
            started.set()
            await stalled.wait()

        rt.provider.request = hold
    try:
        if rt:
            pending.append(asyncio.create_task(query("Wie entsteht ein Regenbogen?", "hold")))
            await asyncio.wait_for(started.wait(), 5)
            for i in range(4):
                pending.append(asyncio.create_task(query("Wie entsteht ein Regenbogen?", f"wait-{i}")))
            async with asyncio.timeout(5):
                while rt.provider.waiting != 4:
                    await asyncio.sleep(0.01)
            await query("Wie entsteht ein Regenbogen?", "full")
            assert rt.last_error == "busy" and rt.provider.running == 1 and rt.provider.waiting == 4
        for n in range(1000):
            if n == 0:
                hass.states.async_set(
                    SENSOR,
                    "891",
                    {"device_class": "carbon_dioxide", "unit_of_measurement": "ppm"},
                    force_update=True,
                )
            elif n == 1:
                hass.states.async_set(LAMP, "off", force_update=True)
            else:
                key = f"switch.green_{n}"
                hass.states.async_set(key, "on", force_update=True)
                registry.async_update_entity(key, name=f"Last {n}")
            if n == 499:
                if rt:
                    t = time.monotonic()
                    assert "eingeschaltet" in await query("Schalte das Flurlicht ein", "contend")
                    switch_ms = (time.monotonic() - t) * 1000
                    assert rt.provider.running == 1 and rt.provider.waiting == 4
                else:
                    hass.states.async_set(LAMP, "on")
            count += 1
            if count % 50 == 0:
                if rt:
                    t = time.monotonic()
                    assert "891" in await query("Wie hoch ist CO₂?", "pressure")
                    reads.append((time.monotonic() - t) * 1000)
                    assert rt.provider.running == 1 and rt.provider.waiting == 4
                await asyncio.sleep(0)
                samples.append(memory())
    finally:
        for task in pending:
            task.cancel()
        if pending:
            await asyncio.gather(*pending, return_exceptions=True)
    if rt:
        assert rt.provider.running == rt.provider.waiting == 0

        async def timed_out(base, path, token, body=None, timeout=None):
            if path == "/health?metrics=true":
                return {"status": "ok", "model": "fixture", "is_idle_unloaded": False}
            try:
                async with asyncio.timeout(0.05):
                    await stalled.wait()
            except TimeoutError as exc:
                raise Rejected("timeout") from exc

        rt.provider.request = timed_out
        await query("Wie entsteht ein Regenbogen?", "timeout")
        assert rt.last_error == "timeout", rt.last_error

        async def offline(*args, **kwargs):
            raise Rejected("offline")

        rt.provider.request = offline
        await query("Wie entsteht ein Regenbogen?", "offline")
        assert rt.last_error == "offline"
        rt.provider.request = original
        rt.settings.clear()
        rt.settings.update(prior)
        assert "891" in await query("Wie hoch ist CO₂?", "recovered")
        assert not rt.paid.calls
    await hass.async_block_till_done()
    samples.append(memory())
    return dict(
        summarize(samples, before, cpu),
        state_events=count,
        registry_events=998,
        held=bool(rt),
        switch_ms=switch_ms,
        simulated_timeout=bool(rt),
        reads_ms=distribution(reads) if reads else None,
    )


def lifecycle(hass, entry):
    from homeassistant.const import EVENT_HOMEASSISTANT_STOP
    from homeassistant.helpers import area_registry as ar
    from homeassistant.helpers import entity_registry as er

    rt = entry.runtime_data
    listeners = hass.bus.async_listeners()
    return [
        listeners.get(t, 0)
        for t in (
            EVENT_HOMEASSISTANT_STOP,
            er.EVENT_ENTITY_REGISTRY_UPDATED,
            ar.EVENT_AREA_REGISTRY_UPDATED,
        )
    ] + [
        rt.catalog.listener_count,
        rt.presence.listener_count,
        len(rt.listeners),
        len(rt.tasks),
        len(rt.requests),
        len(rt.planner.listeners),
    ]


async def finish_interval(output, start, cycle, period_s):
    # The series is append-only. A stopped run never completes its segment.
    ticks = 60 if period_s == HOUR else 1
    for tick in range(1, ticks + 1):
        due = start + period_s * (cycle + tick / ticks)
        await asyncio.sleep(max(0, due - time.monotonic()))
        point = dict(
            index=cycle * ticks + tick,
            elapsed=time.monotonic() - start,
            lag_s=time.monotonic() - due,
            **memory(),
        )
        with output.with_suffix(".samples.jsonl").open("a", encoding="utf-8") as file:
            file.write(json.dumps(point) + "\n")
        assert point["lag_s"] < 60, "Messintervall ausgefallen"


async def reference(hass, output, period_s, cycles):
    start = time.monotonic()
    for cycle in range(cycles):
        for _ in range(10):
            hass.states.async_set(
                SENSOR,
                "891",
                {"device_class": "carbon_dioxide", "unit_of_measurement": "ppm"},
                force_update=True,
            )
            await asyncio.sleep(0.01)
        await finish_interval(output, start, cycle, period_s)
    return dict(elapsed=time.monotonic() - start, events=cycles * 10)


async def duration_test(hass, entry, query, phase, output, period_s=HOUR, cycles=36):
    """Persist a paused timer over an actual stop and a fresh HA process, plus one due timer per hour."""
    from custom_components.friday_local.model import Rejected

    rt = entry.runtime_data
    rt.settings.update(everyday=True, jobs=True, owner_timer=True)
    first = phase == "endurance-1"
    if first:
        await query("Stelle einen Timer namens Reserve für acht Minuten", "timer")
        await query("Pausiere den Timer", "timer")
    paused = [(key, j) for key, j in rt.db.jobs.items() if j["status"] == "paused"]
    assert len(paused) == 1 and paused[0][1]["name"] == "Reserve"
    key, job = paused[0]
    pin = output.parent / "paused.json"
    if first:
        heartbeat(pin, {"key": key, "left": job["left"]})
    else:
        saved = json.loads(pin.read_text())
        assert saved == {"key": key, "left": job["left"]}
        assert sum(j.get("delivery_reason") == "local_only" for j in rt.db.jobs.values()) == cycles
    # HA registers SessionCleanup lazily at the first conversation of each process.
    # Exercise it symmetrically before, and outside, each 36-hour observation.
    assert "891" in await query("Wie hoch ist CO₂?", "warmup")
    await hass.async_block_till_done()
    await asyncio.sleep(2)
    start = time.monotonic()
    before = lifecycle(hass, entry)
    rows = []
    for cycle in range(cycles):
        ids = set(rt.db.jobs)
        await query("Stelle einen Timer für fünf Sekunden", "alarm")
        (alarm,) = set(rt.db.jobs) - ids
        for i in range(10):
            hass.states.async_set(
                SENSOR,
                "891",
                {"device_class": "carbon_dioxide", "unit_of_measurement": "ppm"},
                force_update=True,
            )
            assert "891" in await query("Wie hoch ist CO₂?", "steady")
            await asyncio.sleep(0.01)
        if cycle == 0:
            previous = rt.provider.request
            settings = dict(rt.settings)
            rt.settings.update(
                local_url="http://127.0.0.1", local_model="fixture", auto_model=False, cold=False
            )

            async def fail(*args, **kwargs):
                raise Rejected("offline")

            rt.provider.request = fail
            await query("Wie entsteht ein Regenbogen?", "down")
            assert rt.last_error == "offline"

            async def up(base, path, token, body=None, timeout=None):
                if path == "/health?metrics=true":
                    return {"status": "ok", "model": "fixture", "is_idle_unloaded": False}
                assert path == "/chat/completions"
                return {
                    "choices": [
                        {
                            "message": {
                                "content": json.dumps(
                                    {
                                        "intent": "answer",
                                        "text": "Ein Regenbogen entsteht durch Lichtbrechung.",
                                    }
                                )
                            }
                        }
                    ]
                }

            rt.provider.request = up
            reply = await query("Wie entsteht ein Regenbogen?", "up")
            assert "Lichtbrechung" in reply, (reply, rt.last_error)
            rt.provider.request = previous
            rt.settings.clear()
            rt.settings.update(settings)
        async with asyncio.timeout(25):
            while rt.db.jobs[alarm]["status"] in {"active", "uncertain"}:
                await asyncio.sleep(0.25)
        assert rt.db.jobs[alarm]["delivery_reason"] == "local_only"
        assert rt.db.jobs[key] == job and not rt.paid.calls
        await finish_interval(output, start, cycle, period_s)
        counts = lifecycle(hass, entry)
        assert before == counts and len(rt.dialogs.sessions) <= 32, (
            before,
            counts,
            len(rt.dialogs.sessions),
        )
        rows.append(
            dict(
                hour=cycle + 1,
                counts=counts,
                memory=memory(),
                elapsed=time.monotonic() - start,
                timers=len(rt.db.jobs),
                sessions=len(rt.dialogs.sessions),
                processes=children(),
            )
        )
        heartbeat(output.with_suffix(".progress.json"), rows)
    if not first:
        await query("Beende den Reserve Timer", "timer")
        assert key not in rt.db.jobs and key in rt.journal.data["receipts"]
    return dict(
        hours=rows,
        elapsed=time.monotonic() - start,
        paused_preserved=True,
        simulated_failures=1,
        simulated_recoveries=1,
        local_only_alarms=cycles,
        queries=cycles * 10,
    )


async def run(home, enabled, phase, output, timing=STANDARD, long_clock=(HOUR, 36)):
    import ifaddr
    from homeassistant import bootstrap, loader
    from homeassistant.config_entries import SOURCE_USER
    from homeassistant.core import Context, HomeAssistant
    from homeassistant.helpers import entity_registry as er
    from homeassistant.setup import async_setup_component

    seed = phase == "seed"
    if seed:
        shutil.copytree(
            ROOT / "custom_components" / DOMAIN,
            home / "custom_components" / DOMAIN,
            ignore=shutil.ignore_patterns("__pycache__"),
        )
    adapter = ifaddr.Adapter("lo", "lo", [ifaddr.IP("127.0.0.1", 8, "lo")], 1)
    ifaddr.get_adapters = lambda: [adapter]
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    config = {
        "homeassistant": {
            "name": "Labor",
            "unit_system": "metric",
            "time_zone": "Europe/Berlin",
            "latitude": 0.0,
            "longitude": 0.0,
            "elevation": 0,
        },
        "http": {"server_host": "127.0.0.1", "server_port": port},
    }
    start = time.monotonic()
    hass = HomeAssistant(str(home))
    loader.async_setup(hass)
    hass.config.skip_pip = True
    report = dict(enabled=enabled, phase=phase, standard=timing == STANDARD and long_clock == (HOUR, 36))
    try:
        assert await bootstrap.async_from_config_dict(config, hass) is not None
        for component in ("http", "conversation", "panel_custom", "sensor", "binary_sensor"):
            assert await async_setup_component(hass, component, {})
        await hass.async_start()
        await hass.async_block_till_done()
        report["startup_s"] = time.monotonic() - start
        owner = await hass.auth.async_create_user("Fixture") if seed else await hass.auth.async_get_owner()
        assert owner and owner.is_owner
        registry = er.async_get(hass)
        ids = []
        for i in range(1000):
            domain, obj, name = (
                ("sensor", "green_co2", "Raumluft")
                if i == 0
                else ("light", "green_lamp", "Flurlicht")
                if i == 1
                else ("switch", f"green_{i}", f"Lastpunkt {i}")
            )
            attrs = {"device_class": "carbon_dioxide", "unit_of_measurement": "ppm"} if i == 0 else {}
            row = registry.async_get_or_create(
                domain,
                "fixture",
                obj,
                suggested_object_id=obj,
                original_name=name,
                original_device_class=attrs.get("device_class"),
                unit_of_measurement=attrs.get("unit_of_measurement"),
            )
            ids.append(row.entity_id)
            hass.states.async_set(row.entity_id, "891" if not i else "off", attrs)
        assert len(set(ids)) == 1000 and ids[:2] == [SENSOR, LAMP]
        report["targets"] = len(ids)
        if enabled and seed:
            assert await async_setup_component(hass, DOMAIN, {})
            flow = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
            done = await hass.config_entries.flow.async_configure(
                flow["flow_id"], {"name": "FRIDAY Local", "language": "de", "use_model": False}
            )
            assert done["type"] == "create_entry"
        await hass.async_block_till_done()
        entries = hass.config_entries.async_entries(DOMAIN)
        assert len(entries) == int(enabled)
        rt = None
        if enabled:
            (entry,) = entries
            assert entry.state.value == "loaded"
            rt = entry.runtime_data
            await rt.catalog.rebuild()
            if seed:
                from custom_components.friday_local import admin

                for level, pool in (("read", ids), ("control", [LAMP])):
                    plan = await admin.prepare(rt, owner.id, "selected", level, pool)
                    await admin.apply(rt, owner.id, plan["token"])
            assert len(rt.db.grants) == 1000
            assert rt.provider.calls == rt.paid.calls == 0
        if seed:
            return report
        from homeassistant.components import conversation

        agent = registry.async_get_entity_id("conversation", DOMAIN, entry.entry_id) if enabled else None

        async def query(text, cid):
            response = await conversation.async_converse(
                hass, text, cid, Context(user_id=owner.id), "de", agent
            )
            return response.response.speech["plain"]["speech"]

        report["before"] = storage(home)
        if phase.startswith("endurance"):
            if enabled:
                report["long"] = await duration_test(hass, entry, query, phase, output, *long_clock)
            else:
                report["long"] = await reference(hass, output, *long_clock)
            return report
        sent = []

        async def device(call):
            assert call.data["entity_id"] == LAMP
            sent.append(call.service)
            hass.states.async_set(LAMP, "on", context=call.context)

        hass.services.async_register("light", "turn_on", device)

        async def turn(i):
            hass.states.async_set(
                SENSOR,
                "891",
                {"device_class": "carbon_dioxide", "unit_of_measurement": "ppm"},
                force_update=True,
            )
            if i % 4 == 0:
                hass.states.async_set(LAMP, "off")
            if rt:
                question, expected = (
                    ("Schalte das Flurlicht ein", "eingeschaltet"),
                    ("Ist das Flurlicht an?", "eingeschaltet"),
                    ("Wie hoch ist CO₂?", "891"),
                    ("Wie hoch ist CO₂?", "891"),
                )[i % 4]
                assert expected in await query(question, "room")
            elif i % 4 == 0:
                hass.states.async_set(LAMP, "on")

        for i in range(4):
            await turn(i)
        sent.clear()
        await hass.async_block_till_done()
        gc.collect()
        warm, idle, normal, rest = timing
        await asyncio.sleep(warm)
        report["idle"] = await period(idle, 120)
        report["idle_calls"] = rt.provider.calls + rt.paid.calls if rt else 0
        report["normal"] = await period(normal, 100, turn)
        assert len(sent) == (25 if enabled else 0)
        report["dispatch"] = len(sent)
        report["pre_peak"] = memory()
        report["peak"] = await saturation(hass, registry, rt, query)
        assert len(sent) == (26 if rt else 0)
        reloads = []
        if enabled:
            for _ in range(10):
                previous = entry.runtime_data
                assert await hass.config_entries.async_reload(entry.entry_id)
                await hass.async_block_till_done()
                rt = entry.runtime_data
                assert (
                    rt is not previous and previous.closed and not previous.tasks and not previous.requests
                )
                reloads.append(lifecycle(hass, entry))
                assert reloads[0] == reloads[-1]
        report["reloads"] = reloads
        report["rest"] = await period(rest, 60)
        report["recovered"] = memory()
        if rt:
            assert lifecycle(hass, entry) == reloads[-1]
        if rt:
            assert not rt.paid.calls and not rt.provider.calls
        return report
    finally:
        await hass.async_stop(force=True)
        report["after"] = storage(home)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["seed", "resources", "endurance-1", "endurance-2"])
    parser.add_argument("mode", choices=["base", "friday"])
    parser.add_argument("home", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if not __debug__ or not getattr(sys, "friday_lab_loopback", False):
        parser.error("Use the isolated Green runner.")
    if not (args.home / ".friday-synthetic").is_file() or args.output.exists():
        parser.error("Expected a dedicated temporary test home and a new report.")
    sys.path.insert(0, str(ROOT))
    logging.basicConfig(level=logging.WARNING)
    data = asyncio.run(run(args.home, args.mode == "friday", args.phase, args.output))
    heartbeat(args.output, data)


if __name__ == "__main__":
    main()
