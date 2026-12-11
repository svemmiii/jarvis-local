"""Exercise setup rollback, partial unload and diagnostic output on real HA entries."""

import asyncio
import json
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from homeassistant.components import frontend
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import EVENT_HOMEASSISTANT_STOP, Platform
from homeassistant.helpers import entity_registry as er

from custom_components import friday_local as integration
from custom_components.friday_local.const import DOMAIN, PANEL, VERSION
from custom_components.friday_local.diagnostics import async_get_config_entry_diagnostics as diagnostics
from custom_components.friday_local.model import Rejected


async def test_failed_runtime_start_cancels_resources_before_forwarding(installed, monkeypatch):
    hass, entry, _ = installed
    assert await hass.config_entries.async_unload(entry.entry_id)
    listeners_before = hass.bus.async_listeners().get(EVENT_HOMEASSISTANT_STOP, 0)
    real_start = integration.Runtime.start
    platforms = AsyncMock()

    async def interrupted(rt):
        await real_start(rt)
        rt.spawn(asyncio.Event().wait(), "interrupted setup")
        assert rt.catalog.listener_count
        raise asyncio.CancelledError

    monkeypatch.setattr(integration.Runtime, "start", interrupted)
    monkeypatch.setattr(hass.config_entries, "async_unload_platforms_or_raise", platforms)
    assert not await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state is ConfigEntryState.SETUP_ERROR
    rt = entry.runtime_data
    assert rt.closed and not rt.tasks and not rt.catalog.listener_count
    assert not frontend.async_panel_exists(hass, PANEL)
    assert hass.bus.async_listeners().get(EVENT_HOMEASSISTANT_STOP, 0) == listeners_before
    assert await diagnostics(hass, entry) == {"version": VERSION, "entry_state": "setup_error"}
    platforms.assert_not_awaited()


async def test_panel_collision_rolls_back_entities_and_retains_foreign_panel(installed):
    hass, entry, _ = installed
    assert await hass.config_entries.async_unload(entry.entry_id)
    frontend.async_register_built_in_panel(hass, "other", frontend_url_path=PANEL)
    subscriptions = hass.bus.async_listeners().get(EVENT_HOMEASSISTANT_STOP, 0)
    assert not await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state is ConfigEntryState.SETUP_ERROR
    assert entry.runtime_data.closed and not entry.runtime_data.catalog.listener_count
    conversation = er.async_get(hass).async_get_entity_id("conversation", DOMAIN, entry.entry_id)
    assert conversation and hass.states.get(conversation).state == "unavailable"
    assert frontend.async_panel_exists(hass, PANEL)
    assert hass.bus.async_listeners().get(EVENT_HOMEASSISTANT_STOP, 0) == subscriptions
    frontend.async_remove_panel(hass, PANEL)
    assert await hass.config_entries.async_reload(entry.entry_id)
    assert frontend.async_panel_exists(hass, PANEL)
    assert hass.states.get(conversation).state != "unavailable"


async def test_rollback_preserves_primary_error_even_if_cleanup_fails(monkeypatch, caplog):
    runtime = SimpleNamespace(
        settings={"quiet_tts": {}}, start=AsyncMock(), close=AsyncMock(side_effect=OSError("close failed"))
    )
    failure = RuntimeError("initial platform setup failed")
    manager = SimpleNamespace(
        async_entries=lambda domain: [],
        async_forward_entry_setups=AsyncMock(side_effect=failure),
        async_unload_platforms_or_raise=AsyncMock(side_effect=OSError("unload failed")),
    )
    monkeypatch.setattr(integration, "Runtime", lambda *_: runtime)
    with pytest.raises(RuntimeError) as error:
        await integration.async_setup_entry(SimpleNamespace(config_entries=manager), SimpleNamespace())
    assert error.value is failure and runtime.closed
    assert "Failed to unload platforms" in caplog.text and "Failed to close runtime" in caplog.text
    runtime.close.assert_awaited_once()


async def test_partial_platform_unload_keeps_remaining_runtime_inert(installed, monkeypatch):
    hass, entry, _ = installed
    rt = entry.runtime_data
    real_unload = hass.config_entries.async_forward_entry_unload

    async def fail_one(config_entry, platform):
        if platform is Platform.BINARY_SENSOR:
            return False
        return await real_unload(config_entry, platform)

    worker = rt.spawn(asyncio.Event().wait(), "blocking workload")
    monkeypatch.setattr(hass.config_entries, "async_forward_entry_unload", fail_one)
    assert not await hass.config_entries.async_unload(entry.entry_id)
    assert entry.state is ConfigEntryState.FAILED_UNLOAD
    assert rt.closed and worker.cancelled() and not rt.tasks
    assert not rt.catalog.listener_count and not rt.presence.listener_count
    assert not rt.listeners and not frontend.async_panel_exists(hass, PANEL)
    with pytest.raises(Rejected, match="offline"):
        rt.check_request()
    assert await diagnostics(hass, entry) == {"version": VERSION, "entry_state": "failed_unload"}


async def test_diagnostics_lifecycle_privacy(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data
    secret = "private-name-and-token-888"
    rt.settings.update(local_token=secret, paid_token=secret, local_url=secret, profile_name=secret)
    rt.provider.usage[secret] = 123
    rt.dialogs.get((owner.id, secret, secret), 120)
    rt.plans[secret] = object()
    data = await diagnostics(hass, entry)
    assert data["sessions"] == 1 and data["persistent_chat"] is False
    assert not any(token in json.dumps(data) for token in (secret, owner.id, entry.entry_id))
    assert await hass.config_entries.async_unload(entry.entry_id)
    assert not hasattr(entry, "runtime_data")
    assert await diagnostics(hass, entry) == {"version": VERSION, "entry_state": "not_loaded"}
