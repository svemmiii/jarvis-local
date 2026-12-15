"""X27. Boot the pinned previous ZIP, current ZIP and restored backup in separate processes.

Only temporary synthetic HA homes are used. Run in the project's HA test environment:
python tools/check_upgrade.py PREVIOUS.zip CURRENT.zip
"""

import argparse
import asyncio
import hashlib
import json
import shutil
import socket
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile

PREVIOUS = "adc1f7d9486c1bb719c38457a5d28f5bdf60c60b182243f1840c069e5ade5119"
RELEASES = {
    PREVIOUS: "0.2.1",
    "3c704b6f355ce7077c1a7f25585cc251c8aceb16a363ba8bd0f7810ea6caacca": "0.2.2",
    "18a005e7bd9e5441a516b12800f2ef198e90c1742ae7ac5f1271675a308418e6": "0.2.2",
}
CURRENT = "0.2.3"
DOMAIN = "friday_local"


def check(previous, current):
    from check_package import ROOT, check_archive, source_files

    previous_version = RELEASES.get(hashlib.sha256(previous.read_bytes()).hexdigest())
    if not previous_version:
        raise ValueError("Expected a pinned FRIDAY release archive (0.2.1 or 0.2.2)")
    check_archive(source_files(ROOT), current)
    with tempfile.TemporaryDirectory(prefix="friday-upgrade-") as tmp:
        base = Path(tmp)
        for version, archive in ((previous_version, previous), (CURRENT, current)):
            with ZipFile(archive) as z:
                z.extractall(base / version)

        def run(home, phase, version):
            source = base / version
            installed = home / "custom_components"
            if installed.exists():
                shutil.rmtree(installed)
            # Install only FRIDAY, as in the actual Docker upgrade path.
            installed.mkdir()
            shutil.copytree(source / "custom_components" / DOMAIN, installed / DOMAIN)
            subprocess.run(
                [sys.executable, "-I", str(Path(__file__).resolve()), "--child", phase, version],
                cwd=home,
                check=True,
                timeout=60,
            )

        old = base / "original"
        old.mkdir()
        run(old, "seed", previous_version)
        live = base / "upgrade"
        shutil.copytree(old, live)
        run(live, "upgrade", CURRENT)
        run(live, "restart", CURRENT)
        restored = base / "restore"
        shutil.copytree(old, restored)
        run(restored, "rollback", previous_version)
        clean = base / "fresh"
        clean.mkdir()
        run(clean, "fresh", CURRENT)
        print("PASS source ZIPs, fresh install, upgrade, restart and full backup rollback")


async def exercise(home, phase, version):
    sys.path[:0] = [str(home), str(home.parent / version / "tests")]
    import ifaddr
    from homeassistant import bootstrap, loader
    from homeassistant.config_entries import SOURCE_USER
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers import entity_registry as er
    from homeassistant.setup import async_setup_component
    from test_household import create, grant, say
    from test_v014 import bind

    from custom_components.friday_local.const import VERSION
    from custom_components.friday_local.maintenance import DEFAULT

    # Keep HA discovery within this short-lived child, even on a networked machine.
    adapter = ifaddr.Adapter("lo", "lo", [ifaddr.IP("127.0.0.1", 8, "lo")], 1)
    ifaddr.get_adapters = lambda: [adapter]
    assert VERSION == version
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
    logs = []

    async def transport(call):
        logs.append(call.service)

    try:
        assert await bootstrap.async_from_config_dict(config, hass) is not None
        await hass.async_start()
        hass.services.async_register("notify", "mobile_app_glass", transport)
        bind(hass, "light", "turn_on turn_off", logs)
        new = phase in {"seed", "fresh"}
        if new:
            owner = await hass.auth.async_create_user("Fixture Account")
            assert owner.is_owner
            assert await async_setup_component(hass, DOMAIN, {})
            flow = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
            result = await hass.config_entries.flow.async_configure(
                flow["flow_id"], {"name": "FRIDAY Local", "language": "de", "use_model": False}
            )
            assert result["type"] == "create_entry"
        await hass.async_block_till_done()
        (entry,) = hass.config_entries.async_entries(DOMAIN)
        owner = await hass.auth.async_get_owner()
        assert owner and owner.id == entry.data["owner"]
        assert entry.state.value == "loaded", entry.state
        entity = er.async_get(hass).async_get_entity_id("conversation", DOMAIN, entry.entry_id)
        assert entity and hass.states.get(entity)
        if phase == "fresh":
            assert not entry.runtime_data.maintenance.enabled and not entry.runtime_data.db.jobs
            print("PASS fresh", VERSION, flush=True)
            return
        if new:
            options = dict(
                entry.options,
                jobs=True,
                owner_timer=True,
                owner_reminder=True,
                private_notify="mobile_app_glass",
                diagnostic_trace=True,
                local_url="http://127.0.0.1:9/v1",
                local_model="demo",
                local_token="synthetic-key",
                warm_timeout=30,
                cold_timeout=45,
            )
            hass.config_entries.async_update_entry(entry, options=options)
            assert await hass.config_entries.async_reload(entry.entry_id)
        rt = entry.runtime_data

        async def ask(q):
            response = (await say(hass, entry, owner.id, q, "upgrade"))[0]
            return response

        if new:
            await rt.maintenance.configure(
                owner, dict(DEFAULT, confirm=True, exclusive=True, automatic=True, clock="04:12")
            )
            lamp = create(hass, "light", "beacon", "Fensterlicht", "Labor")
            await rt.catalog.rebuild()
            await grant(rt, owner.id, [lamp], "control")
            await ask("Merk dir, dass ich kurze Antworten bevorzuge")
            await ask("Ja")
            await ask("Stelle einen Timer für fünf Minuten")
            await ask("Erinnere mich in 15 Minuten an das Paket")
            await ask("Schalte Fensterlicht in zehn Minuten ein")
            assert (
                len(rt.planner.tasks) == 1 and len(rt.db.jobs) == 2 and len(rt.journal.data["facts"]) == 1
            )
            if version == "0.2.2":
                await ask("Pausiere den Timer")
                assert sum(j["status"] == "paused" for j in rt.db.jobs.values()) == 1
                await ask("Merke dir, dass meine Lieblingsinsel Norderney ist")
                await ask("Ja")
                assert len(rt.journal.data["facts"]) == 2
                extra = create(hass, "light", "reserved", "Schreibtisch", "Labor")
                await rt.catalog.rebuild()
                await grant(rt, owner.id, [extra], "block")
                assert rt.db.grants[extra].level == 0
            old = rt
            assert await hass.config_entries.async_reload(entry.entry_id)
            rt = entry.runtime_data
            assert old.closed and not old.tasks and len(rt.planner.tasks) == 1
        assert rt.maintenance.enabled and rt.maintenance.next and rt.maintenance.cfg["clock"] == "04:12"
        assert rt.settings["local_token"] == "synthetic-key" and rt.settings["diagnostic_trace"]
        assert rt.settings["jobs"] and rt.settings["owner_timer"] and rt.settings["owner_reminder"]
        saved = home / "expected.json"
        expected = {} if new else json.loads(await hass.async_add_executor_job(saved.read_text))
        baseline = version if new else expected.pop("source_version")
        modern = baseline == "0.2.2"
        assert len(rt.db.jobs) >= 2 and len(rt.journal.data["facts"]) == (2 if modern else 1)
        assert len(rt.db.grants) == (2 if modern else 1) and rt.db.grants["light.beacon"].level == 2
        if modern:
            assert rt.db.grants["light.reserved"].level == 0
            assert sum(j["status"] == "paused" for j in rt.db.jobs.values()) == 1
        old_jobs = sorted(rt.db.jobs if new else expected["jobs"])
        assert len(old_jobs) == 2 and set(old_jobs) <= rt.db.jobs.keys()
        if not modern:
            assert sorted(k for k, v in rt.db.jobs.items() if not v.get("destination_identity")) == old_jobs
        assert all(rt.db.jobs[k]["destination"] == "mobile_app_glass" for k in old_jobs)
        state = {
            "entry": entry.entry_id,
            "entity": entity,
            "account": owner.id,
            "jobs": {k: rt.db.jobs[k] for k in old_jobs},
            "facts": rt.journal.data["facts"],
            "options": dict(entry.options),
            "grant": rt.db.grants["light.beacon"].identity,
        }
        if new:
            state["source_version"] = version
            state["plan"] = next(iter(rt.planner.tasks))
            await hass.async_add_executor_job(saved.write_text, json.dumps(state))
        else:
            plan = expected.pop("plan")
            assert state == expected, [k for k in expected if state.get(k) != expected[k]]
            # The synthetic test light is deliberately missing on cold boot.
            # Its old job may be blocked but must never trigger a service or vanish without a receipt.
            receipt = rt.journal.data["receipts"].get(plan, {})
            assert plan not in rt.planner.tasks and receipt.get("status") == "blocked", receipt
            print("Plan after boot with absent light:", receipt.get("status", "waiting"), flush=True)
            if modern and phase in {"upgrade", "restart"}:
                reply = await ask("Wie heißt meine Lieblingsinsel?")
                assert "Norderney" in reply, reply
                reply = await ask("Welche Insel mag ich am liebsten?")
                assert "Norderney" in reply, reply
                if phase == "upgrade":
                    before = dict(rt.journal.data["facts"])
                    await ask("Merke dir, dass ich am liebsten Apfelschorle trinke")
                    assert rt.journal.data["facts"] == before
                    await ask("Ja")
                    assert len(rt.journal.data["facts"]) == len(before) + 1
                    assert "Apfelschorle" in await ask("Was ist mein Lieblingsgetränk?")
                    await ask("Vergiss bitte, was ich am liebsten trinke")
                    assert rt.journal.data["facts"] == before
                assert "keine bestätigte" in await ask("Was trinke ich am liebsten?")
                print("PASS", phase, "retained original preference, deleted drink absent", flush=True)
            if phase == "upgrade":
                await ask("Stelle einen Timer für acht Minuten")
            assert len(rt.db.jobs) == (2 if phase == "rollback" else 3)
            assert sum("destination_identity" in j for j in rt.db.jobs.values()) == (
                (2 if modern else 0) + (0 if phase == "rollback" else 1)
            )
        assert not logs and not rt.provider.calls and not rt.paid.calls
        print("PASS", phase, VERSION, "jobs", len(rt.db.jobs), "unexpected sends", len(logs), flush=True)
    finally:
        await hass.async_stop(force=True)


def main():
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled")
    if len(sys.argv) == 4 and sys.argv[1] == "--child":
        home = Path.cwd()
        old = sys.argv[3] if sys.argv[3] in RELEASES.values() else ""
        allowed = {
            "seed": ("original", old),
            "upgrade": ("upgrade", CURRENT),
            "restart": ("upgrade", CURRENT),
            "rollback": ("restore", old),
            "fresh": ("fresh", CURRENT),
        }
        if (
            not sys.argv[3]
            or not home.parent.name.startswith("friday-upgrade-")
            or allowed.get(sys.argv[2])
            != (
                home.name,
                sys.argv[3],
            )
        ):
            raise ValueError("Child phases require an isolated temporary home")
        asyncio.run(exercise(home, *sys.argv[2:]))
        return
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous", type=Path)
    parser.add_argument("current", type=Path)
    args = parser.parse_args()
    check(args.previous, args.current)


if __name__ == "__main__":
    main()
