"""Compare two fresh Linux HA processes using temporary homes, 2,921 entities and 84 grants."""

import argparse
import asyncio
import gc
import json
import logging
import shutil
import socket
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path
from time import monotonic, process_time

ROOT = Path(__file__).resolve().parents[1]


def memory():
    result = {}
    for line in Path("/proc/self/smaps_rollup").read_text().splitlines():
        key, _, value = line.partition(":")
        if key in {"Rss", "Pss"}:
            result[key] = int(value.split()[0]) / 1024
    return result


async def measure(enabled, seconds):
    import ifaddr
    from homeassistant import bootstrap, loader
    from homeassistant.config_entries import SOURCE_USER
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers import entity_registry as er
    from homeassistant.setup import async_setup_component

    logging.basicConfig(level=logging.ERROR)
    try:
        ifaddr.get_adapters()
    except PermissionError:
        ifaddr.get_adapters = lambda: [ifaddr.Adapter("lo", "lo", [ifaddr.IP("127.0.0.1", 8, "lo")], 1)]
    with tempfile.TemporaryDirectory() as dirname:
        folder = Path(dirname)
        shutil.copytree(
            ROOT / "custom_components",
            folder / "custom_components",
            ignore=shutil.ignore_patterns("__pycache__"),
        )
        hass = HomeAssistant(dirname)
        loader.async_setup(hass)
        hass.config.skip_pip = True
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        cfg = {
            "homeassistant": {
                "name": "Fixture",
                "unit_system": "metric",
                "time_zone": "Europe/Berlin",
                "latitude": 0.0,
                "longitude": 0.0,
                "elevation": 0,
            },
            "http": {"server_host": "127.0.0.1", "server_port": port},
        }
        try:
            assert await bootstrap.async_from_config_dict(cfg, hass) is not None
            owner = await hass.auth.async_create_user("Fixture")
            for component in ("http", "conversation", "panel_custom", "sensor", "binary_sensor"):
                assert await async_setup_component(hass, component, {})
            await hass.async_start()
            reg = er.async_get(hass)
            ids = []
            for n in range(2921):
                row = reg.async_get_or_create(
                    "sensor",
                    "fixture",
                    f"room_{n}",
                    suggested_object_id=f"room_{n}",
                    original_name=f"CO₂ Zuhause {n}",
                    original_device_class="carbon_dioxide",
                    unit_of_measurement="ppm",
                )
                ids.append(row.entity_id)
                hass.states.async_set(
                    row.entity_id, "685", {"device_class": "carbon_dioxide", "unit_of_measurement": "ppm"}
                )
            await hass.async_block_till_done()
            began = monotonic()
            rt = None
            if enabled:
                from homeassistant.components import conversation
                from homeassistant.core import Context

                assert await async_setup_component(hass, "friday_local", {})
                flow = await hass.config_entries.flow.async_init(
                    "friday_local", context={"source": SOURCE_USER}
                )
                done = await hass.config_entries.flow.async_configure(
                    flow["flow_id"], {"name": "FRIDAY Local", "language": "de", "use_model": False}
                )
                await hass.async_block_till_done()
                rt = done["result"].runtime_data
            setup_ms = (monotonic() - began) * 1000
            samples = [memory()]
            storage = 0
            if rt is not None:
                from custom_components.friday_local import admin

                changes = await admin.prepare(rt, owner.id, "selected", "read", ids[:84])
                await admin.apply(rt, owner.id, changes["token"])
                agent = reg.async_get_entity_id("conversation", "friday_local", rt.entry.entry_id)
                for _ in range(12):
                    await conversation.async_converse(
                        hass,
                        "Wie hoch ist das CO₂ in meiner Wohnung?",
                        None,
                        Context(user_id=owner.id),
                        "de",
                        agent,
                    )
                    samples.append(memory())
                storage = rt.db.bytes
            else:
                for _ in range(12):
                    samples.append(memory())
            await hass.async_block_till_done()
            gc.collect()
            # Let pending registry saves and initial startup callbacks settle.
            await asyncio.sleep(15)
            idle = [memory()]
            elapsed, ticks = monotonic(), process_time()
            await asyncio.sleep(seconds)
            cpu = 100 * (process_time() - ticks) / (monotonic() - elapsed)
            # Reading smaps can itself consume measurable CPU on a small host.
            idle.append(memory())
            return {
                "setup_ms": round(setup_ms, 2),
                "idle_cpu_percent": round(cpu, 4),
                "idle_rss_mib": round(statistics.median(v["Rss"] for v in idle), 3),
                "idle_pss_mib": round(statistics.median(v["Pss"] for v in idle), 3),
                "normal_rss_mib": round(statistics.median(v["Rss"] for v in samples[1:]), 3),
                "peak_sample_rss_mib": round(max(v["Rss"] for v in samples + idle), 3),
                "storage_bytes": storage,
                "model_calls": rt.provider.calls + rt.paid.calls if rt else 0,
            }
        finally:
            await hass.async_stop(force=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=int, default=30)
    parser.add_argument("--case", choices=("base", "friday"))
    args = parser.parse_args()
    if args.seconds < 3 or args.seconds > 3600:
        parser.error("Use a sampling duration between 3 and 3600 seconds.")
    if args.case:
        sys.path.insert(0, str(ROOT))
        print(json.dumps(asyncio.run(measure(args.case == "friday", args.seconds))))
        return
    results = {}
    for case in ("base", "friday"):
        command = [sys.executable, __file__, "--case", case, "--seconds", str(args.seconds)]
        results[case] = json.loads(subprocess.check_output(command, text=True))
    results["difference"] = {k: round(results["friday"][k] - v, 4) for k, v in results["base"].items()}
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
