"""Boot a genuine 0.1.1 checkout, migrate its temporary HA home, then boot FRIDAY twice."""

import argparse
import asyncio
import json
import shutil
import socket
import subprocess
import sys
import tempfile
from pathlib import Path

from migrate_domain import NEW, OLD, run

ROOT = Path(__file__).resolve().parents[1]


async def boot(home, domain, first):
    import ifaddr
    from homeassistant import bootstrap, loader
    from homeassistant.components import conversation
    from homeassistant.config_entries import SOURCE_USER
    from homeassistant.core import Context, HomeAssistant
    from homeassistant.helpers import device_registry as dr
    from homeassistant.helpers import entity_registry as er
    from homeassistant.setup import async_setup_component

    try:
        ifaddr.get_adapters()
    except PermissionError:
        ifaddr.get_adapters = lambda: [ifaddr.Adapter("lo", "lo", [ifaddr.IP("127.0.0.1", 8, "lo")], 1)]
    hass = HomeAssistant(str(home))
    loader.async_setup(hass)
    hass.config.skip_pip = True
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    config = {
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
        assert await bootstrap.async_from_config_dict(config, hass) is not None
        await hass.async_start()
        hass.services.async_register("notify", "mobile_app_fixture", lambda call: None)
        if first:
            user = await hass.auth.async_create_user("Fixture")
            assert await async_setup_component(hass, domain, {})
            flow = await hass.config_entries.flow.async_init(domain, context={"source": SOURCE_USER})
            done = await hass.config_entries.flow.async_configure(
                flow["flow_id"], {"name": "JARVIS Local", "language": "de", "use_model": False}
            )
            await hass.async_block_till_done()
            entry = done["result"]
            hass.config_entries.async_update_entry(
                entry,
                options={
                    **entry.options,
                    "jobs": True,
                    "private_notify": "mobile_app_fixture",
                    "profile_name": "Fixture Owner",
                    "local_token": "synthetic-token",
                },
            )
            await hass.config_entries.async_reload(entry.entry_id)
            await hass.async_block_till_done()
        else:
            assert len(
                hass.config_entries.async_entries(domain)
            ) == 1 and not hass.config_entries.async_entries(OLD)
            entry = hass.config_entries.async_entries(domain)[0]
            user = await hass.auth.async_get_user(entry.data["owner"])
        reg = er.async_get(hass)
        eid = reg.async_get_or_create(
            "sensor",
            "fixture",
            "migration_air",
            suggested_object_id="migration_air",
            original_name="CO₂ Zuhause",
            original_device_class="carbon_dioxide",
            unit_of_measurement="ppm",
        ).entity_id
        hass.states.async_set(eid, "690", {"device_class": "carbon_dioxide", "unit_of_measurement": "ppm"})
        await hass.async_block_till_done()
        rt = entry.runtime_data
        await rt.catalog.rebuild()
        agent = reg.async_get_entity_id("conversation", domain, entry.entry_id)

        async def say(text):
            reply = await conversation.async_converse(
                hass, text, None, Context(user_id=user.id), "de", agent
            )
            return reply.response.speech["plain"]["speech"]

        if first:
            from importlib import import_module

            admin = import_module(f"custom_components.{domain}.admin")
            change = await admin.prepare(rt, user.id, "selected", "read", [eid])
            await admin.apply(rt, user.id, change["token"])
            answer = await say("Stelle einen Timer für mein Baguette für 120 Minuten")
            assert "gespeichert" in answer, answer
        assert "690" in await say("Wie hoch ist der CO₂-Wert in meiner Wohnung?")
        assert (
            rt.settings["local_token"] == "synthetic-token"
            and rt.settings["profile_name"] == "Fixture Owner"
        )
        assert len(rt.db.jobs) == 1 and len(rt.db.grants) == 1
        snapshot = home.parent / "assertions.json"
        owned_devices = list(dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id))
        assert len(owned_devices) == 1 and (domain, entry.entry_id) in owned_devices[0].identifiers
        facts = {
            "device_id": owned_devices[0].id,
            "entry": entry.entry_id,
            "owner": user.id,
            "job_ids": sorted(rt.db.jobs),
            "grants": sorted(rt.db.grants),
            "identity": rt.db.grants[eid].identity,
        }
        if first:
            snapshot.write_text(json.dumps(facts))
        else:
            assert json.loads(snapshot.read_bytes()) == facts and rt.scheduler.handle is not None
    finally:
        await hass.async_stop(force=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--legacy", type=Path)
    parser.add_argument("--home", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--domain", choices=(OLD, NEW), help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.home:
        asyncio.run(boot(args.home, args.domain, args.domain == OLD))
        return
    if not args.legacy:
        parser.error("Provide a v0.1.1 checkout as --legacy.")
    old = args.legacy / "custom_components" / OLD
    if json.loads((old / "manifest.json").read_bytes())["version"] != "0.1.1":
        parser.error("Expected the original v0.1.1 manifest.")
    with tempfile.TemporaryDirectory() as work:
        root = Path(work) / "config"
        comps = root / "custom_components"

        def launch(domain):
            subprocess.run([sys.executable, __file__, "--home", str(root), "--domain", domain], check=True)

        shutil.copytree(old, comps / OLD, ignore=shutil.ignore_patterns("__pycache__"))
        launch(OLD)
        (comps / OLD).rename(Path(work) / "old-code")
        shutil.copytree(
            ROOT / "custom_components" / NEW, comps / NEW, ignore=shutil.ignore_patterns("__pycache__")
        )
        run("apply", root, Path(work) / "backup", True)
        launch(NEW)
        launch(NEW)
    print(
        "0.1.1 -> 0.1.2 -> restart: same config entry, owner, options, model token, sensor grant and timer."
    )


if __name__ == "__main__":
    main()
