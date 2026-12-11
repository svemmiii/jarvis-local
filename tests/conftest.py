"""Boot the installed component in a temporary Home Assistant test home."""

import shutil
import socket
from pathlib import Path

import aiohttp
import ifaddr
import pytest_asyncio
from homeassistant import bootstrap, loader
from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component

ROOT = Path(__file__).resolve().parents[1]


@pytest_asyncio.fixture
async def loopback_install(installed):
    """Use a real HTTP client without multicast discovery for loopback-only model fixtures."""
    _, entry, _ = installed
    async with aiohttp.ClientSession() as session:
        entry.runtime_data.provider.http = session
        yield installed


@pytest_asyncio.fixture
async def installed(tmp_path, monkeypatch, request):
    try:
        ifaddr.get_adapters()
    except PermissionError:
        adapter = ifaddr.Adapter("lo", "lo", [ifaddr.IP("127.0.0.1", 8, "lo")], 1)
        monkeypatch.setattr(ifaddr, "get_adapters", lambda: [adapter])
    shutil.copytree(
        ROOT / "custom_components",
        tmp_path / "custom_components",
        ignore=shutil.ignore_patterns("__pycache__"),
    )
    hass = HomeAssistant(str(tmp_path))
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
    if getattr(request, "param", None) == "recorder":
        config["recorder"] = {"commit_interval": 0}
    try:
        assert await bootstrap.async_from_config_dict(config, hass) is not None
        owner = await hass.auth.async_create_user("Fixture owner")
        assert owner.is_owner
        assert await async_setup_component(hass, "friday_local", {})
        flow = await hass.config_entries.flow.async_init("friday_local", context={"source": SOURCE_USER})
        assert flow["step_id"] == "user"
        result = await hass.config_entries.flow.async_configure(
            flow["flow_id"], {"name": "FRIDAY Local", "language": "de", "use_model": False}
        )
        assert result["type"] == "create_entry"
        await hass.async_block_till_done()
        entry = result["result"]
        assert entry.state.value == "loaded"
        yield hass, entry, owner
    finally:
        await hass.async_stop(force=True)
