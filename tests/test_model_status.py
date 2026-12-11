"""Model status diagnostics must never trigger inference, discovery, or idle polling."""

from unittest.mock import Mock

from homeassistant.helpers import entity_registry as er
from test_household import create, grant


async def test_live_optional_model_status(installed):
    hass, entry, owner = installed
    reg = er.async_get(hass)
    eid = reg.async_get_entity_id("sensor", "friday_local", entry.entry_id + "_local_model_status")
    assert reg.async_get(eid).disabled_by is er.RegistryEntryDisabler.INTEGRATION
    reg.async_update_entity(eid, disabled_by=None)
    await hass.config_entries.async_reload(entry.entry_id)
    rt = entry.runtime_data
    assert hass.states.get(eid).state == "disabled"
    rt.settings["local_url"] = "http://127.0.0.1"
    rt.changed()
    assert hass.states.get(eid).state == "untested"
    for state in ("idle_unloaded", "starting", "ready", "busy", "offline", "error"):
        rt.provider.set_status(state)
        assert hass.states.get(eid).state == state
    assert rt.provider.calls == 0


async def test_sleep_observation_only_reports_profile_changes(installed, monkeypatch):
    hass, entry, owner = installed
    reg = er.async_get(hass)
    model = reg.async_get_entity_id("sensor", "friday_local", entry.entry_id + "_local_model_status")
    rest = reg.async_get_entity_id("sensor", "friday_local", entry.entry_id + "_rest")
    agent = reg.async_get_entity_id("conversation", "friday_local", entry.entry_id)
    for eid in (model, rest):
        reg.async_update_entity(eid, disabled_by=None)
    await hass.config_entries.async_reload(entry.entry_id)
    rt = entry.runtime_data
    rt.settings.update(presence_enabled=True, local_url="http://127.0.0.1")
    sleep = create(hass, "input_boolean", "test_sleep", "Schlafstatus", value="off")
    lamp = create(hass, "light", "test_light", "Lampe", value="off")
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [sleep])
    await grant(rt, owner.id, [sleep], "role", role="sleep")
    await grant(rt, owner.id, [lamp], "control")
    assert hass.states.get(agent).attributes["supported_features"]
    assert hass.states.get(rest).state == "awake"

    def reported(eid):
        return hass.states.get(eid).last_reported

    agent_before, model_before = reported(agent), reported(model)
    check = Mock(wraps=rt.presence.readable)
    monkeypatch.setattr(rt.presence, "readable", check)
    hass.states.async_set(sleep, "on")
    await hass.async_block_till_done()
    check.assert_called_once_with(sleep)
    assert hass.states.get(rest).state == "asleep"
    assert (reported(agent), reported(model)) == (agent_before, model_before)
    rest_before = reported(rest)
    rt.provider.set_status("ready")
    assert hass.states.get(model).state == "ready"
    assert (reported(agent), reported(rest)) == (agent_before, rest_before)

    reg.async_remove(lamp)
    await rt.catalog.rebuild()
    assert not hass.states.get(agent).attributes.get("supported_features")
