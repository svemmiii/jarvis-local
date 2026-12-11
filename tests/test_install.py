"""Public HA entry, conversation, reload and removal."""

import pytest
from homeassistant.components import conversation
from homeassistant.core import Context
from homeassistant.helpers import entity_registry as er


@pytest.mark.asyncio
async def test_install(installed):
    hass, entry, owner = installed
    eid = er.async_get(hass).async_get_entity_id("conversation", "friday_local", entry.entry_id)
    assert eid and hass.states.get(eid)
    result = await conversation.async_converse(
        hass, "Schalte das Flurlicht ein", None, Context(user_id=owner.id), "de", eid
    )
    assert "Steuerfreigabe" in result.response.speech["plain"]["speech"]
    assert entry.runtime_data.provider.calls == 0
    for _ in range(10):
        old = entry.runtime_data
        assert await hass.config_entries.async_reload(entry.entry_id)
        assert old.closed and not old.tasks and not old.listeners
    assert hass.states.get(eid)
    await hass.config_entries.async_remove(entry.entry_id)
    assert not hass.states.get(eid)
