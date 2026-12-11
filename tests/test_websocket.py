"""Exercise the actual HA HTTP server and authenticated administrative commands."""

import asyncio

import aiohttp
import pytest
from homeassistant.helpers import entity_registry as er
from test_household import create


@pytest.mark.asyncio
async def test_live_permission_console(installed):
    hass, entry, owner = installed
    guest = await hass.auth.async_create_user("Fixture non-admin")
    entry.runtime_data.settings.update(
        profile_readers=[guest.id], profiles={guest.id: {"profile_name": "Nova"}}, diagnostic_trace=True
    )
    agent = er.async_get(hass).async_get_entity_id("conversation", "friday_local", entry.entry_id)
    await hass.async_start()
    light = create(hass, "light", "panel_fixture", "Panel fixture")
    await entry.runtime_data.catalog.rebuild()
    url = f"http://127.0.0.1:{hass.http.server_port}"
    async with aiohttp.ClientSession() as session, asyncio.timeout(12):
        async with session.get(url + "/friday_local_assets/rights.js") as asset:
            assert asset.status == 200 and "friday-local-rights" in await asset.text()
        for user in (guest, owner):
            refresh = await hass.auth.async_create_refresh_token(user, client_id="https://example.test/")
            token = hass.auth.async_create_access_token(refresh)
            async with session.ws_connect(url + "/api/websocket") as ws:
                assert (await ws.receive_json())["type"] == "auth_required"
                await ws.send_json({"type": "auth", "access_token": token})
                assert (await ws.receive_json())["type"] == "auth_ok"
                await ws.send_json({"id": 1, "type": "friday_local/list"})
                listing = await ws.receive_json()
                if user.id == guest.id:
                    assert not listing["success"]
                    assert "result" not in listing
                    await ws.send_json(
                        {"id": 2, "type": "friday_local/preview", "mode": "read", "scope": "all"}
                    )
                    assert not (await ws.receive_json())["success"]
                    for seq, question, expected in (
                        (3, "Wie heiße ich?", "Nova"),
                        (4, "Wie viel sind 12,5 × 3,2?", "40"),
                        (5, "Wie viel sind 1500 W in kW?", "1,5"),
                    ):
                        await ws.send_json(
                            {
                                "id": seq,
                                "type": "conversation/process",
                                "agent_id": agent,
                                "text": question,
                                "language": "de",
                            }
                        )
                        reply = await ws.receive_json()
                        assert reply["success"], reply
                        assert expected in reply["result"]["response"]["speech"]["plain"]["speech"], reply
                        info = entry.runtime_data.traces[-1][1]
                        assert info["profile"] == "personal" and info["model_calls"] == 0
                    continue
                assert listing["success"] and any(row["id"] == light for row in listing["result"]["items"])
                await ws.send_json(
                    {
                        "id": 2,
                        "type": "friday_local/preview",
                        "mode": "read",
                        "scope": "selected",
                        "ids": [light],
                    }
                )
                preview = await ws.receive_json()
                assert preview["success"] and preview["result"]["changed"] == 1
                await ws.send_json(
                    {"id": 3, "type": "friday_local/commit", "token": preview["result"]["token"]}
                )
                assert (await ws.receive_json())["success"]
                assert entry.runtime_data.db.grants[light].level == 1
                style = listing["result"]["style"]
                assert set(style) == {
                    "formal",
                    "honorific",
                    "profile_name",
                    "humor",
                    "length",
                    "formality",
                    "initiative",
                }
                await ws.send_json(
                    {"id": 4, "type": "friday_local/style_preview", "style": style, "language": "en"}
                )
                rendered = await ws.receive_json()
                assert rendered["success"] and "light" in rendered["result"]["sample"].lower()
                await ws.send_json(
                    {
                        "id": 5,
                        "type": "friday_local/style_preview",
                        "style": {**style, "humor": 3},
                        "language": "de",
                    }
                )
                assert not (await ws.receive_json())["success"]
                assert entry.runtime_data.provider.calls == 0
                for request, code in (
                    ({"id": 6, "type": "friday_local/commit", "token": "old"}, "conflict"),
                    (
                        {"id": 7, "type": "friday_local/preview", "mode": "control", "scope": "all"},
                        "denied",
                    ),
                    (
                        {
                            "id": 8,
                            "type": "friday_local/style_preview",
                            "style": {**style, "humor": False},
                            "language": "en",
                        },
                        "unsupported",
                    ),
                ):
                    await ws.send_json(request)
                    response = await ws.receive_json()
                    assert not response["success"] and response["error"]["code"] == code
                await ws.send_json({"id": 10, "type": "friday_local/list", "profile": guest.id})
                per = await ws.receive_json()
                assert per["success"] and per["result"]["profile"] == guest.id
                assert per["result"]["stats"]["saved_read"] == 1
                await ws.send_json({"id": 11, "type": "friday_local/list", "profile": "unknown"})
                assert not (await ws.receive_json())["success"]
                assert await hass.config_entries.async_unload(entry.entry_id)
                await ws.send_json({"id": 12, "type": "friday_local/list"})
                response = await ws.receive_json()
                assert not response["success"] and response["error"]["code"] == "offline"
