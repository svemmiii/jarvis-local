"""Exercise the actual HA options manager, reload and validation paths."""

import pytest

DOMAIN = "jarvis_local"


async def menu(hass, entry, step):
    manager = hass.config_entries.options
    flow = await manager.async_init(entry.entry_id)
    assert flow["type"] == "menu"
    result = await manager.async_configure(flow["flow_id"], {"next_step_id": step})
    assert result["step_id"] == step
    return result["flow_id"]


@pytest.mark.asyncio
async def test_style_options_reload(installed):
    hass, entry, _ = installed
    flow_id = await menu(hass, entry, "general")
    previous = entry.runtime_data
    result = await hass.config_entries.options.async_configure(flow_id, {"language": "en", "humor": 55})
    assert result["type"] == "create_entry"
    await hass.async_block_till_done()
    assert entry.runtime_data is not previous and previous.closed
    assert entry.runtime_data.settings["humor"] == 55
    assert entry.runtime_data.messages("de").lang == "en"
    assert entry.runtime_data.provider.calls == entry.runtime_data.paid.calls == 0


@pytest.mark.asyncio
async def test_provider_and_profile_validation(installed):
    hass, entry, _ = installed
    manager = hass.config_entries.options
    flow_id = await menu(hass, entry, "model")
    invalid = await manager.async_configure(
        flow_id, {"local_url": "https://example.invalid", "local_model": "local"}
    )
    assert invalid["errors"] == {"base": "url"}
    manager.async_abort(flow_id)

    flow_id = await menu(hass, entry, "paid")
    invalid = await manager.async_configure(flow_id, {"paid_model": "example"})
    assert invalid["errors"] == {"base": "paid_disabled"}
    manager.async_abort(flow_id)

    flow_id = await menu(hass, entry, "profiles")
    invalid = await manager.async_configure(flow_id, {"quiet_start": "24:55", "quiet_end": "08:00"})
    assert invalid["errors"] == {"quiet_start": "clock"}
    result = await manager.async_configure(
        flow_id, {"quiet_start": "22:30", "quiet_end": "08:00", "presence_enabled": True}
    )
    assert result["type"] == "create_entry"
    await hass.async_block_till_done()
    assert entry.runtime_data.settings["quiet_start"] == "22:30"
    assert entry.runtime_data.settings["presence_enabled"] is True


@pytest.mark.asyncio
async def test_style_preview_and_rollback(installed):
    hass, entry, _ = installed
    manager = hass.config_entries.options
    flow = await menu(hass, entry, "general")
    for language, approve in [("en", False), ("auto", True)]:
        if language == "auto":
            hass.config.language = "fr"
        preview = await manager.async_configure(
            flow, {"language": language, "profile_name": "Ari", "preview": True}
        )
        assert preview["step_id"] == "general_preview"
        assert preview["description_placeholders"]["sample"]
        assert "profile_name" not in entry.options
        result = await manager.async_configure(flow, {"apply": approve})
        assert result["type"] == ("create_entry" if approve else "form")
    assert entry.options["profile_name"] == "Ari"


@pytest.mark.asyncio
async def test_satellite_binding_and_guards(installed):
    from homeassistant.helpers import device_registry as dr
    from homeassistant.helpers import entity_registry as er

    hass, entry, _ = installed
    manager = hass.config_entries.options
    hass.states.async_set("assist_satellite.unregistered", "idle")
    guest = await hass.auth.async_create_user("Restricted device")
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id, identifiers={("fixture", "physical-satellite")}
    )
    sat = er.async_get(hass).async_get_or_create(
        "assist_satellite", "fixture", "physical-unit", device_id=device.id, suggested_object_id="voice"
    )
    hass.states.async_set(sat.entity_id, "idle")
    player = er.async_get(hass).async_get_or_create(
        "media_player",
        "fixture",
        "physical-player",
        device_id=device.id,
        suggested_object_id="announcement",
    )
    hass.states.async_set(player.entity_id, "idle")
    hass.states.async_set("media_player.unregistered", "idle")

    async def phone(call):
        raise AssertionError("configuration must not notify")

    hass.services.async_register("notify", "mobile_app_test", phone)
    flow = await menu(hass, entry, "profiles")
    for data, key in [
        ({"quiet_timer_level": 5}, "quiet_timer_level"),
        ({"quiet_timer_level": 7}, "quiet_timer_level"),
        ({"quiet_player": "media_player.unregistered"}, "quiet_player"),
        ({"private_voice": True}, "private_voice"),
        ({"shared_timers": True}, "shared_timers"),
        ({"voice_delivery": True}, "voice_delivery"),
        ({"quiet_start": "05:00"}, "quiet_end"),
        ({"satellite": "assist_satellite.unregistered"}, "satellite"),
    ]:
        invalid = await manager.async_configure(flow, data)
        assert key in invalid["errors"]
    saved = await manager.async_configure(
        flow,
        {
            "shared_timers": True,
            "private_voice": True,
            "voice_delivery": True,
            "guest_user": guest.id,
            "satellite": sat.entity_id,
            "quiet_player": player.entity_id,
            "quiet_timer_level": 10,
            "private_notify": "mobile_app_test",
        },
    )
    assert saved["type"] == "create_entry"
    await hass.async_block_till_done()
    assert entry.options["satellite_identity"] == entry.runtime_data.catalog.live(sat.entity_id).identity
    assert entry.options["satellite_device_id"] == device.id
    assert (
        entry.options["quiet_player_identity"] == entry.runtime_data.catalog.live(player.entity_id).identity
    )


@pytest.mark.asyncio
@pytest.mark.parametrize("manual", [False, True])
async def test_real_model_setup_reauth_and_reconfigure(installed, monkeypatch, manual):
    from aiohttp import ClientSession, web
    from aiohttp.test_utils import TestServer

    from custom_components.jarvis_local import config_flow

    hass, original, _ = installed
    manager = hass.config_entries.flow
    duplicate = await manager.async_init(DOMAIN, context={"source": "user"})
    assert duplicate["type"] == "abort"
    await hass.config_entries.async_remove(original.entry_id)
    flow = await manager.async_init(DOMAIN, context={"source": "user"})
    data = {"name": "Test", "language": "de", "use_model": True}
    provider = await manager.async_configure(flow["flow_id"], data)
    assert provider["step_id"] == "provider"
    flow_id = flow["flow_id"]
    options = {"local_url": "https://example.invalid", "manual_model": manual, "local_token": "incorrect"}
    assert (await manager.async_configure(flow_id, options))["errors"] == {"base": "url"}
    calls = []

    async def serve(request):
        calls.append(request.path)
        if request.headers.get("Authorization") != "Bearer valid":
            return web.json_response({}, status=401)
        if request.path.endswith("models"):
            return web.json_response({"data": [{"id": "local"}]})
        assert (await request.json())["model"] == "local"
        return web.json_response(
            {"choices": [{"message": {"content": '{"intent":"answer","text":"four"}'}}]}
        )

    app = web.Application()
    app.router.add_get("/v1/models", serve)
    app.router.add_post("/v1/chat/completions", serve)
    async with TestServer(app) as server, ClientSession() as session:
        monkeypatch.setattr(config_flow, "async_get_clientsession", lambda hass: session)
        options["local_url"] = str(server.make_url("/v1"))
        if manual:
            form = await manager.async_configure(flow_id, options)
            assert form["step_id"] == "model"
            initial = await manager.async_configure(flow_id, {"local_model": "local"})
            assert initial["errors"] == {"test_local": "test_required"} and not calls
            denied = await manager.async_configure(flow_id, {"local_model": "local", "test_local": True})
            assert denied["errors"] == {"base": "auth"}
            # Restart the wizard to supply new credentials.
            manager.async_abort(flow_id)
            fresh = await manager.async_init(DOMAIN, context={"source": "user"})
            flow_id = fresh["flow_id"]
            await manager.async_configure(flow_id, data)
        else:
            assert (await manager.async_configure(flow_id, options))["errors"] == {"base": "auth"}
        options["local_token"] = "valid"
        assert (await manager.async_configure(flow_id, options))["step_id"] == "model"
        result = await manager.async_configure(
            flow_id, {"local_model": "local", **({"test_local": True} if manual else {})}
        )
        entry = result["result"]
        await hass.async_block_till_done()
        assert entry.data["local_model"] == "local" and entry.runtime_data.provider.calls == 0
        flow = await manager.async_init(
            DOMAIN, context={"source": "reauth", "entry_id": entry.entry_id}, data=entry.data
        )
        assert flow["step_id"] == "reauth_confirm"
        assert (await manager.async_configure(flow["flow_id"], {"local_token": "wrong"}))["errors"] == {
            "base": "auth"
        }
        success = await manager.async_configure(flow["flow_id"], {"local_token": "valid"})
        assert success["reason"] == "reauth_successful"
        await hass.async_block_till_done()
        flow = await manager.async_init(
            DOMAIN, context={"source": "reconfigure", "entry_id": entry.entry_id}
        )
        assert flow["step_id"] == "reconfigure"
        success = await manager.async_configure(flow["flow_id"], {"name": "Renamed"})
        assert success["reason"] == "reconfigure_successful"
        await hass.async_block_till_done()
        assert entry.title == "Renamed"
        flow_id = await menu(hass, entry, "model")

        async def edit(values):
            return await hass.config_entries.options.async_configure(flow_id, values)

        assert (await edit({"local_url": options["local_url"], "local_model": ""}))["errors"] == {
            "base": "model_missing"
        }
        assert (await edit({"local_url": options["local_url"], "local_model": "missing", "test": True}))[
            "errors"
        ] == {"base": "model_missing"}
        assert (await edit({"local_url": options["local_url"], "local_model": "local", "test": True}))[
            "type"
        ] == "create_entry"
        await hass.async_block_till_done()
        flow_id = await menu(hass, entry, "model")
        assert (
            await edit({"local_url": options["local_url"], "local_model": "offline-test", "test": False})
        )["type"] == "create_entry"
        await hass.async_block_till_done()
        flow_id = await menu(hass, entry, "model")
        assert (await edit({"local_url": "", "local_model": ""}))["type"] == "create_entry"
        await hass.async_block_till_done()
        flow_id = await menu(hass, entry, "paid")
        assert (await edit({"paid_model": "test", "paid_token": "s", "paid_budget": 0}))["errors"] == {
            "base": "paid_disabled"
        }
        assert (
            await edit(
                {
                    "paid_model": "test",
                    "paid_token": "s",
                    "paid_budget": 1,
                    "paid_input_price": 2,
                    "paid_output_price": 3,
                }
            )
        )["type"] == "create_entry"
        await hass.async_block_till_done()
        assert entry.runtime_data.paid.calls == 0


@pytest.mark.asyncio
async def test_missing_owner_aborts_user_setup(installed, monkeypatch):
    from unittest.mock import AsyncMock

    hass, entry, _ = installed
    await hass.config_entries.async_remove(entry.entry_id)
    monkeypatch.setattr(type(hass.auth), "async_get_owner", AsyncMock(return_value=None))
    manager = hass.config_entries.flow
    flow = await manager.async_init(DOMAIN, context={"source": "user"})
    result = await manager.async_configure(
        flow["flow_id"], {"name": "Test", "language": "en", "use_model": False}
    )
    assert result["type"] == "abort" and result["reason"] == "owner_missing"
