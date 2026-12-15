"""Exercise the actual panel and authenticated WebSocket across two local HA processes.

No live installation, HA configuration, external account, model or device needed.
The short-lived test home and the owner are created here. Run only on a test host.
"""

import asyncio
import json
import shutil
import socket
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = "friday_local"


async def exercise(home, writing):
    import ifaddr
    from homeassistant import bootstrap, loader
    from homeassistant.config_entries import SOURCE_USER
    from homeassistant.const import __version__
    from homeassistant.core import HomeAssistant
    from homeassistant.setup import async_setup_component

    adapter = ifaddr.Adapter("lo", "lo", [ifaddr.IP("127.0.0.1", 8, "lo")], 1)
    ifaddr.get_adapters = lambda: [adapter]
    hass = HomeAssistant(str(home))
    loader.async_setup(hass)
    hass.config.skip_pip = True
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    config = {
        "homeassistant": {
            "name": "Panel test",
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
        if writing:
            owner = await hass.auth.async_create_user("Test Admin")
            assert owner.is_owner
            assert await async_setup_component(hass, DOMAIN, {})
            flow = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
            result = await hass.config_entries.flow.async_configure(
                flow["flow_id"], {"name": "FRIDAY Local", "language": "de", "use_model": False}
            )
            assert result["type"] == "create_entry"
        await hass.async_block_till_done()
        (entry,) = hass.config_entries.async_entries(DOMAIN)
        assert entry.state.value == "loaded"
        owner = await hass.auth.async_get_user(entry.data["owner"])
        assert owner.is_owner
        rt = entry.runtime_data
        rights = rt.rights_revision
        refresh = await hass.auth.async_create_refresh_token(owner, client_id="https://example.test/")
        print(
            "HA loaded",
            "write" if writing else "restart",
            "HTTP port matches",
            hass.http.server_port == port,
            flush=True,
        )
        request = json.dumps(
            dict(
                port=hass.http.server_port,
                write=writing,
                token=hass.auth.async_create_access_token(refresh),
            )
        )
        child = await asyncio.create_subprocess_exec(
            "node", str(ROOT / "tools/panel_save_11.cjs"), stdin=asyncio.subprocess.PIPE
        )
        try:
            async with asyncio.timeout(70):
                await child.communicate(request.encode())
                assert child.returncode == 0
        finally:
            if child.returncode is None:
                child.kill()
                await child.wait()
        expected = dict(
            humor=90,
            formality=60,
            length=30,
            initiative=5,
            profile_name="Nova",
            honorific="Captain",
            formal=False,
        )
        assert all(rt.settings[k] == entry.options[k] == v for k, v in expected.items())
        assert not rt.journal.data["prefs"][owner.id]["memory_read"]
        assert not rt.paid.calls and not rt.provider.calls and not rt.db.jobs
        assert rights == rt.rights_revision
        print(
            "PASS",
            __version__,
            "write" if writing else "restart",
            "seven style fields, memory, no model or grants",
            flush=True,
        )
    finally:
        await hass.async_stop(force=True)


def main():
    if len(sys.argv) == 2 and sys.argv[1] in ("write", "restart"):
        home = Path.cwd()
        # The parent places the child inside an isolated, disposable home.
        if (
            not home.name.startswith("friday-panel-")
            or home.parent != Path(tempfile.gettempdir()).resolve()
        ):
            raise ValueError("Not a temporary panel home")
        sys.path.insert(0, str(home))
        asyncio.run(exercise(home, sys.argv[1] == "write"))
        return
    if len(sys.argv) != 1:
        raise ValueError("Run without arguments")
    with tempfile.TemporaryDirectory(prefix="friday-panel-") as directory:
        home = Path(directory)
        shutil.copytree(
            ROOT / "custom_components" / DOMAIN,
            home / "custom_components" / DOMAIN,
            ignore=shutil.ignore_patterns("__pycache__"),
        )
        for phase in ("write", "restart"):
            subprocess.run(
                [sys.executable, "-I", str(Path(__file__).resolve()), phase],
                cwd=home,
                check=True,
                timeout=110,
            )


if __name__ == "__main__":
    main()
