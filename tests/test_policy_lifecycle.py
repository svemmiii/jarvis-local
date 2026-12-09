"""Registry rebinding, positive classifications and cancellation on a real HA core."""

import asyncio

import pytest
from homeassistant.core import Context
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from custom_components.jarvis_local import admin
from custom_components.jarvis_local.access import Actor, edited_grant, identify
from custom_components.jarvis_local.actions import switch
from custom_components.jarvis_local.model import Item, Rejected


def test_explicit_harmless_purposes():
    socket = Item("switch.fixture", "fixture", "Socket")
    fan = Item("fan.fixture", "fixture", "Fan")
    for item in (socket, fan):
        with pytest.raises(Rejected, match="denied"):
            edited_grant(item, None, "control")
        grant = edited_grant(item, None, "control", purpose="comfort_fan")
        assert grant.purpose == "comfort_fan" and grant.level == 2
        assert edited_grant(item, grant, "read_only").purpose == ""
    with pytest.raises(Rejected, match="denied"):
        edited_grant(fan, None, "control", purpose="decoration")
    with pytest.raises(Rejected, match="denied"):
        edited_grant(socket, None, "read", purpose="lighting")
    with pytest.raises(Rejected, match="denied"):
        edited_grant(
            Item("switch.fixture", "fixture", "Heating", restricted=True),
            None,
            "control",
            purpose="lighting",
        )


@pytest.mark.asyncio
async def test_shared_satellite_identity_cannot_be_replaced_or_impersonated(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data
    registry = er.async_get(hass)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id, identifiers={("fixture", "satellite_1")}, name="Fixture speaker"
    )
    speaker = registry.async_get_or_create("assist_satellite", "fixture", "voice", device_id=device.id)
    other = await hass.auth.async_create_user("Other user")
    guest = await hass.auth.async_create_user("Voice account")
    rt.settings.update(
        satellite=speaker.entity_id,
        satellite_identity=rt.catalog.live(speaker.entity_id).identity,
        satellite_device_id=device.id,
        guest_user=guest.id,
    )
    assert (await identify(rt, Context(), device.id, speaker.entity_id)).shared
    assert (await identify(rt, Context(user_id=guest.id), device.id, speaker.entity_id)).shared
    for uid in (owner.id, other.id):
        result = await identify(rt, Context(user_id=uid), device.id, speaker.entity_id)
        assert not result.shared and not result.owner and not result.users
    assert not (await identify(rt, Context(), None, speaker.entity_id)).users
    assert not (await identify(rt, Context(), "wrong", speaker.entity_id)).users
    assert not (await identify(rt, Context(user_id=guest.id), device.id, "assist_satellite.foreign")).users
    rt.settings["satellite_identity"] = "x"
    assert not (await identify(rt, Context(), device.id, speaker.entity_id)).users
    rt.settings["satellite"] = ""
    assert not (await identify(rt, Context(user_id=owner.id), device.id, None)).owner


@pytest.mark.asyncio
async def test_read_preview_survives_unrelated_rebuild_but_excludes_new_entities(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data
    registry = er.async_get(hass)
    entity = registry.async_get_or_create("light", "fixture", "first")
    await rt.catalog.rebuild()
    plan = await admin.prepare(rt, owner.id, "all", "read", [])
    later = registry.async_get_or_create("light", "fixture", "second")
    await rt.catalog.rebuild()
    await admin.apply(rt, owner.id, plan["token"])
    assert entity.entity_id in rt.db.grants and later.entity_id not in rt.db.grants


@pytest.mark.asyncio
async def test_cancelled_group_never_sends_deferred_second_target(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data
    registry = er.async_get(hass)
    ids = [registry.async_get_or_create("light", "fixture", f"lamp_{n}").entity_id for n in (1, 2)]
    for eid in ids:
        hass.states.async_set(eid, "off")
    await rt.catalog.rebuild()
    plan = await admin.prepare(rt, owner.id, "selected", "control", ids)
    await admin.apply(rt, owner.id, plan["token"])
    observed = []
    first_called = asyncio.Event()

    async def slow_device(call):
        observed.append(call.data["entity_id"])
        first_called.set()
        try:
            await asyncio.Event().wait()
        except asyncio.CancelledError:
            # Simulate a device driver that consumes cancellation after accepting a command.
            return

    hass.services.async_register("light", "turn_on", slow_device)
    actor = Actor(owner.id, (owner,), True, False, Context(user_id=owner.id), "assist:text")
    operation = asyncio.create_task(switch(rt, actor, [rt.catalog.items[k] for k in ids], "on", None))
    await asyncio.wait_for(first_called.wait(), 1)
    operation.cancel()
    with pytest.raises(asyncio.CancelledError):
        await asyncio.wait_for(operation, 1)
    assert observed == [ids[0]]


@pytest.mark.asyncio
async def test_inflight_user_and_speaker_authorization_is_revalidated(installed):
    from dataclasses import replace

    from custom_components.jarvis_local.access import check_actor

    hass, entry, owner = installed
    rt = entry.runtime_data
    with pytest.raises(Rejected, match="denied"):
        await identify(rt, Context(user_id="absent"), None, None)
    anonymous = await identify(rt, Context(), None, None)
    with pytest.raises(Rejected, match="denied"):
        await check_actor(rt, anonymous)
    personal = await identify(rt, Context(user_id=owner.id), None, None)
    await check_actor(rt, personal)
    with pytest.raises(Rejected, match="denied"):
        await check_actor(rt, replace(personal, key="stale"))
    voice_user = await hass.auth.async_create_user("Household profile")
    registry = er.async_get(hass)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id, identifiers={("fixture", "speaker")}
    )
    speaker = registry.async_get_or_create("assist_satellite", "fixture", "desk", device_id=device.id)
    rt.settings.update(
        satellite=speaker.entity_id,
        satellite_identity=rt.catalog.live(speaker.entity_id).identity,
        satellite_device_id=device.id,
        guest_user=voice_user.id,
    )
    guest = await identify(rt, Context(user_id=voice_user.id), None, speaker.entity_id)
    await check_actor(rt, guest)
    rt.settings["guest_user"] = owner.id
    with pytest.raises(Rejected, match="denied"):
        await check_actor(rt, guest)
    rt.settings["guest_user"] = voice_user.id
    registry.async_remove(speaker.entity_id)
    with pytest.raises(Rejected, match="denied"):
        await check_actor(rt, guest)
    await hass.auth.async_remove_user(voice_user)
    with pytest.raises(Rejected, match="denied"):
        await check_actor(rt, guest)
