"""Regression tests for refusals, translation parity, consent and stale follow-ups."""

import pytest
from test_household import create, grant, say

from custom_components.friday_local.intents import parse_command


@pytest.mark.parametrize(
    "line",
    [
        "Schalte die Lampe nicht ein",
        "Schalte den Flur an und dann die Küche aus",
        "Ist das Licht an?",
        "Stelle die Lampe auf -5 Prozent",
        "Set the lamp to 101 percent",
        "Switch off the light when I leave",
        "Schalte die Lampe aus?",
        "Stelle die Lampe auf 1,5 Prozent",
    ],
)
def test_no_implicit_action(line):
    assert parse_command(line) is None


@pytest.mark.asyncio
async def test_context_expiry_and_to_do(installed):
    from homeassistant.core import SupportsResponse

    hass, entry, user = installed
    rt = entry.runtime_data
    device = create(hass, "light", "hall", "Flurlicht", "Flur")
    tasks = create(hass, "todo", "list", "Einkaufsliste")
    await rt.catalog.rebuild()
    await grant(rt, user.id, [device], "control")
    await grant(rt, user.id, [tasks])
    await grant(rt, user.id, [tasks], "role", role="todo")
    calls = []

    async def turn_on(call):
        calls.append(call.data["entity_id"])
        hass.states.async_set(call.data["entity_id"], "on", context=call.context)

    async def add_item(call):
        calls.append((call.data["entity_id"], call.data["item"], call.context.user_id))

    async def list_items(call):
        return {tasks: {"items": [{"summary": "Milch", "status": "needs_action"}]}}

    hass.services.async_register("light", "turn_on", turn_on)
    hass.services.async_register("todo", "add_item", add_item)
    hass.services.async_register("todo", "get_items", list_items, supports_response=SupportsResponse.ONLY)
    reply, cid = await say(hass, entry, user.id, "Schalte das Flurlicht ein")
    assert "eingeschaltet" in reply
    for sess in rt.dialogs.sessions.values():
        sess.updated -= 601
    assert "Welches" in (await say(hass, entry, user.id, "Wieder aus", cid))[0]
    assert "Freigabe" in (await say(hass, entry, user.id, "Setze Milch auf die Einkaufsliste", cid))[0]
    rt.settings["todo_write"] = True
    assert "hinzugefügt" in (await say(hass, entry, user.id, "Setze Milch auf die Einkaufsliste", cid))[0]
    assert "Milch" in (await say(hass, entry, user.id, "Was steht auf der Einkaufsliste?", cid))[0]
    assert calls == [device, (tasks, "milch", user.id)]
    assert not rt.provider.calls


@pytest.mark.asyncio
async def test_undelayed_write_is_never_retried(installed):
    hass, entry, user = installed
    rt = entry.runtime_data
    lamp = create(hass, "light", "lamp", "Flurlicht", "Flur")
    await rt.catalog.rebuild()
    await grant(rt, user.id, [lamp], "control")
    calls = []

    async def device(call):
        calls.append(call.data["entity_id"])

    hass.services.async_register("light", "turn_on", device)
    reply, cid = await say(hass, entry, user.id, "Schalte das Flurlicht ein")
    assert "noch nicht bestätigt" in reply
    followup, _ = await say(hass, entry, user.id, "Wieder aus", cid)
    assert "Flurlicht" in followup and "ausschalten" in followup and "?" in followup
    assert calls == [lamp] and rt.provider.calls == 0
