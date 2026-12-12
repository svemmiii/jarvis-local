"""Verify the admin transport, private diagnostic export and notification provenance."""

import re
from time import time

import aiohttp
import pytest
from homeassistant.components import conversation
from homeassistant.core import Context
from homeassistant.helpers import entity_registry as er
from test_household import create, grant, say


async def test_panel_mapping_trace_and_authorization(installed):
    hass, entry, user = installed
    rt = entry.runtime_data
    eid = create(hass, "sensor", "unlocated", "Raumluft", kind="carbon_dioxide", unit="ppm", value="945")
    await rt.catalog.rebuild()
    await grant(rt, user.id, [eid])
    await hass.async_start()
    guest = await hass.auth.async_create_user("Guest")
    async with aiohttp.ClientSession() as session:
        for actor in (guest, user):
            token = await hass.auth.async_create_refresh_token(actor, client_id="https://example.test/")
            async with session.ws_connect(f"http://127.0.0.1:{hass.http.server_port}/api/websocket") as ws:
                await ws.receive_json()
                await ws.send_json(
                    {"type": "auth", "access_token": hass.auth.async_create_access_token(token)}
                )
                assert (await ws.receive_json())["type"] == "auth_ok"
                seq = 0

                async def call(command, **params):
                    nonlocal seq
                    seq += 1
                    await ws.send_json({"id": seq, "type": "friday_local/" + command, **params})
                    return await ws.receive_json()

                edit = {
                    "entity": eid,
                    "identity": rt.catalog.items[eid].identity,
                    "field": "room",
                    "value": "Studio",
                }
                if actor is guest:
                    for command, params in (
                        ("trace", {"enabled": True}),
                        ("diagnosis", {}),
                        ("mapping", edit),
                    ):
                        assert not (await call(command, **params))["success"]
                    assert not rt.settings["diagnostic_trace"]
                    continue
                assert not (await call("trace"))["success"]
                assert (await call("trace", mode="test"))["success"]
                assert rt.traces.maxlen == 128 and rt.tracing()
                for n in range(130):
                    await say(hass, entry, user.id, "Welche Version bist du?", f"testmode-{n % 4}")
                assert (
                    0 < len(rt.traces) <= 128
                    and sum(rt.trace_sizes) <= 512 * 1024
                    and rt.trace_dropped >= 2
                )
                rt.trace_until = 0
                size = len(rt.traces)
                await say(hass, entry, user.id, "Wie viele Entitäten kennst du?")
                assert not rt.tracing() and len(rt.traces) == size
                assert (await call("trace", mode="stop"))["success"] and len(rt.traces) == size
                assert (await call("trace", mode="clear"))["success"] and not rt.traces
                assert not (await call("mapping", **{**edit, "identity": "obsolete"}))["success"]
                assert (await call("mapping", **edit))["success"]
                assert (await call("trace", enabled=True))["success"]
                assert entry.options["diagnostic_trace"] and rt.db.grants[eid].level == 1
                assert "945 ppm" in (await say(hass, entry, user.id, "Wie ist der CO₂-Wert im Studio?"))[0]
                report = (await call("diagnosis"))["result"]["stats"]
                row = report["diagnostic_trace"][-1]
                assert row["path"] == "local" and row["model_calls"] == 0 and row["candidates"] == 1
                assert all(x not in str(row) for x in ("Studio", eid, user.id, "Raumluft"))
                # The millisecond timestamp and opaque IDs can contain these three digits.
                assert not re.search(r"(?<![\w.:\-])945(?:[.,]0+)?(?![\w.:\-])", str(row))
                assert all(value != 945 for value in row.values())
                assert (await call("mapping", **{**edit, "value": ""}))["success"]
                index = (await call("list"))["result"]["items"]
                item = next(i for i in index if i["id"] == eid)
                assert (
                    item["inferred_role"] == "carbon_dioxide"
                    and not item["area"]
                    and item["assignment"] == "unknown"
                )
                assert (await call("trace", enabled=False))["success"]
                assert not (await call("diagnosis"))["result"]["stats"]["diagnostic_trace"]


@pytest.mark.parametrize(
    ("language", "command", "expected"),
    [
        ("de", "Baguette-Timer für zwei Minuten", "Jetzt fällig:"),
        ("en", "Baguette timer for two minutes", "Due now:"),
    ],
)
async def test_timer_notification_origin_and_locale(installed, language, command, expected):
    hass, entry, user = installed
    delivered = []

    async def notify(call):
        delivered.append(dict(call.data))

    hass.services.async_register("notify", "mobile_app_fixture", notify)
    rt = entry.runtime_data
    rt.settings.update(jobs=True, private_notify="mobile_app_fixture", language=language)
    agent = er.async_get(hass).async_get_entity_id("conversation", "friday_local", entry.entry_id)
    await conversation.async_converse(hass, command, None, Context(user_id=user.id), language, agent)
    assert len(rt.db.jobs) == 1
    key, job = next(iter(rt.db.jobs.items()))
    assert job["language"] == language and "baguette" in job["name"].lower()
    async with rt.db.lock:
        await rt.db.commit(jobs={key: {**job, "due": time() - 1}})
    await rt.scheduler.drain()
    await rt.scheduler.drain()
    assert len(delivered) == 1
    assert delivered[0]["title"] == "FRIDAY Local" and delivered[0]["data"]["tag"] == "friday-" + key
    assert expected in delivered[0]["message"] and "Baguette" in delivered[0]["message"]
