"""Boot an older installation, upgrade in an isolated HA home and verify a further restart."""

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


async def boot(home, domain, first, phase=None, cold=False):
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
        if phase:
            await verify_upgrade(hass, home, phase, cold)
            return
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


async def verify_upgrade(hass, home, phase, cold):
    from homeassistant.auth.const import GROUP_ID_USER
    from homeassistant.components import conversation
    from homeassistant.config_entries import SOURCE_USER
    from homeassistant.core import Context
    from homeassistant.helpers import entity_registry as er
    from homeassistant.setup import async_setup_component

    before = phase == "before"
    snapshot = home.parent / "baseline.json"
    if before:
        user = await hass.auth.async_create_user("Fixture owner")
        account = await hass.auth.async_create_user("Fixture personal", group_ids=[GROUP_ID_USER])
        assert await async_setup_component(hass, NEW, {})
        flow = await hass.config_entries.flow.async_init(NEW, context={"source": SOURCE_USER})
        entry = (
            await hass.config_entries.flow.async_configure(
                flow["flow_id"], {"name": "FRIDAY Local", "language": "de", "use_model": False}
            )
        )["result"]
        await hass.async_block_till_done()
        hass.config_entries.async_update_entry(
            entry,
            options={
                "diagnostic_trace": True,
                "profile_readers": [account.id],
                "jobs": True,
                "private_notify": "mobile_app_fixture",
                "cold": cold,
                "cold_timeout": 45,
                "local_token": "synthetic-token",
                "profile_name": "Fixture",
            },
        )
        await hass.config_entries.async_reload(entry.entry_id)
    else:
        entries = hass.config_entries.async_entries(NEW)
        assert len(entries) == 1
        entry = entries[0]
        user = await hass.auth.async_get_user(entry.data["owner"])
        account = await hass.auth.async_get_user(entry.options["profile_readers"][0])
    from custom_components.friday_local import admin
    from custom_components.friday_local.const import VERSION

    assert VERSION in ({"0.1.2", "0.1.3", "0.1.4", "0.2.0"} if before else {"0.2.1"})
    reg = er.async_get(hass)
    ids = []
    for n in range(412):
        kind, unit, value = ("carbon_dioxide", "ppm", "689") if not n else ("power", "W", "5")
        eid = reg.async_get_or_create(
            "sensor",
            "fixture",
            f"upgrade_{n}",
            suggested_object_id=f"upgrade_{n}",
            original_name="CO₂ Zuhause" if not n else f"Meter {n}",
            original_device_class=kind,
            unit_of_measurement=unit,
        ).entity_id
        hass.states.async_set(eid, value, {"device_class": kind, "unit_of_measurement": unit})
        ids.append(eid)
    await hass.async_block_till_done()
    rt = entry.runtime_data
    await rt.catalog.rebuild()
    agent = reg.async_get_entity_id("conversation", NEW, entry.entry_id)

    async def say(uid, text):
        r = await conversation.async_converse(hass, text, None, Context(user_id=uid), "de", agent)
        return r.response.speech["plain"]["speech"]

    if before:
        for mode, targets in (("read", ids[:-1]), ("block", ids[-1:])):
            plan = await admin.prepare(rt, user.id, "selected", mode, targets)
            await admin.apply(rt, user.id, plan["token"])
        assert "gespeichert" in await say(user.id, "Brot-Timer für 120 Minuten")
        assert "gespeichert" in await say(user.id, "Erinnere mich in 2 Stunden an Buch")
        if VERSION == "0.2.0":
            from custom_components.friday_local import console

            for op, changes in (
                ("habit_policy", {"categories": ["light"]}),
                ("habit_options", {"opt_in": True, "excluded": ["2025-11-08"]}),
            ):
                await console.execute(
                    rt,
                    user,
                    Context(user_id=user.id),
                    {"op": op, "changes": changes, "revision": console.version(rt)},
                )

            async def answer(text):
                return await conversation.async_converse(
                    hass, text, "upgrade-memory", Context(user_id=user.id), "de", agent
                )

            await answer("Merk dir, dass ich kurze Antworten bevorzuge.")
            await answer("Ja")
            assert rt.journal.data["facts"]
        snapshot.write_text(
            json.dumps(
                {
                    "original_version": VERSION,
                    "entry": entry.entry_id,
                    "options": dict(entry.options),
                    "facts": rt.journal.data["facts"] if VERSION == "0.2.0" else {},
                    "prefs": rt.journal.data["prefs"] if VERSION == "0.2.0" else {},
                    "jobs": rt.db.jobs,
                    "grants": sorted(rt.db.grants),
                }
            )
        )
    else:
        assert rt.settings["auto_model"] and not rt.settings["everyday"] and not rt.automatic
        saved = json.loads(snapshot.read_text())
        assert entry.entry_id == saved["entry"] and all(
            entry.options[k] == v for k, v in saved["options"].items()
        )
        if saved["original_version"] == "0.2.0":
            from custom_components.friday_local import habits

            assert habits.legacy(rt, user.id, "light") and not habits.legacy(rt, user.id, "duration")
            assert not habits.scopes(rt, user.id)
            assert rt.journal.data["facts"] == saved["facts"]
            assert rt.journal.data["prefs"][user.id] == saved["prefs"][user.id]
        assert sorted(rt.db.grants) == saved["grants"] and rt.db.grants[ids[-1]].block_bulk
        assert all(rt.db.jobs[k] == v for k, v in saved["jobs"].items())
        assert (
            rt.settings["cold"] == cold
            and rt.settings["warm_timeout"] == 30
            and rt.settings["cold_timeout"] == 45
        )
        assert "689 ppm" in await say(account.id, "Wie ist der CO₂-Wert in meiner Wohnung?")
        d = rt.traces[-1][1]
        assert (
            d["effective_read"] == 411
            and d["profile"] == "personal"
            and d["effective_control"] == 0
            and d["budget_s"] == (45 if cold else 30)
        )
        if phase == "upgrade":
            assert not d["timer"] and not d["reminder"] and len(rt.db.jobs) == 2
            manager = hass.config_entries.options
            flow = (await manager.async_init(entry.entry_id))["flow_id"]
            await manager.async_configure(flow, {"next_step_id": "profiles"})
            await manager.async_configure(flow, {"edit_profile": account.id})
            result = await manager.async_configure(
                flow, {"timer": True, "profile_name": "Ria", "private_notify": "mobile_app_fixture"}
            )
            assert result["type"] == "create_entry"
            await hass.async_block_till_done()
            assert "gespeichert" in await say(account.id, "Tee-Timer für 120 Minuten")
        else:
            assert len(rt.db.jobs) == 3 and d["timer"] and not d["reminder"]
            assert "Ria" in await say(account.id, "Wie heiße ich?")
            assert "Sekunden" in await say(account.id, "Restzeit Tee Timer")
            assert rt.scheduler.handle is not None
        assert entry.runtime_data.provider.calls == 0
    print("Verified", VERSION, phase, "cold", cold, "grants", len(rt.db.grants), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--legacy", type=Path)
    parser.add_argument("--base", type=Path, help="Unmodified v0.1.2 to v0.2.0 source directory")
    parser.add_argument("--phase", help=argparse.SUPPRESS)
    parser.add_argument("--cold", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--home", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--domain", choices=(OLD, NEW), help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.home:
        asyncio.run(boot(args.home, args.domain, args.domain == OLD, args.phase, args.cold))
        return
    if args.base:
        for flags in ([], ["--cold"]):
            with tempfile.TemporaryDirectory() as work:
                home = Path(work) / "config"
                target = home / "custom_components" / NEW
                for phase in ("before", "upgrade", "restart"):
                    if phase != "restart":
                        if target.exists():
                            target.rename(Path(work) / "old-code")
                        shutil.copytree(
                            (args.base if phase == "before" else ROOT) / "custom_components" / NEW,
                            target,
                            ignore=shutil.ignore_patterns("__pycache__"),
                        )
                    subprocess.run(
                        [
                            sys.executable,
                            __file__,
                            "--home",
                            str(home),
                            "--domain",
                            NEW,
                            "--phase",
                            phase,
                            *flags,
                        ],
                        check=True,
                    )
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
        "0.1.1 -> 0.2.1 -> restart: same config entry, owner, options, model token, sensor grant and timer."
    )


if __name__ == "__main__":
    main()
