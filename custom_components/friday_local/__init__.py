"""FRIDAY Local custom integration."""

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_HOMEASSISTANT_STOP, Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryError
from homeassistant.helpers import config_validation as cv

from .admin import add_panel, remove_panel, setup_admin
from .const import DOMAIN
from .runtime import Runtime
from .storage import Database

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
PLATFORMS = (Platform.CONVERSATION, Platform.SENSOR, Platform.BINARY_SENSOR)
_LOGGER = logging.getLogger(__name__)


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    await setup_admin(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    # The offline migration retains the entry ID. Reject a second scheduler during coexistence.
    if hass.config_entries.async_entries("jarvis_local"):
        raise ConfigEntryError(
            "Legacy config entry detected. Run the offline migration before starting FRIDAY."
        )
    rt = Runtime(hass, entry)
    entry.runtime_data = rt
    platforms = (*PLATFORMS, Platform.TTS) if rt.settings["quiet_tts"] else PLATFORMS
    forwarding_started = False

    async def on_stop(event):
        await rt.close()

    try:
        await rt.start()
        forwarding_started = True
        await hass.config_entries.async_forward_entry_setups(entry, platforms)
        entry.async_on_unload(hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, on_stop))
        await add_panel(hass)
    except BaseException:
        rt.closed = True
        if forwarding_started:
            try:
                await hass.config_entries.async_unload_platforms_or_raise(entry, platforms)
            except Exception:
                _LOGGER.exception("Failed to unload platforms during setup rollback")
        try:
            await rt.close()
        except Exception:
            _LOGGER.exception("Failed to close runtime during setup rollback")
        raise


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    rt = entry.runtime_data
    rt.closed = True
    platforms = (*PLATFORMS, Platform.TTS) if rt.settings["quiet_tts"] else PLATFORMS
    try:
        remove_panel(hass)
        await hass.config_entries.async_unload_platforms_or_raise(entry, platforms)
    finally:
        await rt.close()


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    from .journal import journal_store
    from .maintenance import maintenance_store

    await maintenance_store(hass, entry.entry_id).async_remove()
    await journal_store(hass, entry.entry_id).async_remove()
    await Database(hass, entry.entry_id).store.async_remove()
