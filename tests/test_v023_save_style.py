"""Panel write, WebSocket boundary, concurrent edits and persistence of the seven style fields."""

import asyncio

import aiohttp
import pytest
from homeassistant.auth.const import GROUP_ID_USER
from homeassistant.core import Context
from test_household import say
from test_v022_admin_revision import write

from custom_components.friday_local import console
from custom_components.friday_local.model import Rejected

STYLE = {
    "humor": 0,
    "length": 100,
    "initiative": 75,
    "formality": 10,
    "formal": False,
    "profile_name": "Nova",
    "honorific": "Captain",
}


@pytest.mark.parametrize(
    "changes",
    [
        None,
        [],
        {},
        {"humor": 50},
        {**STYLE, "everyday": True},
        {**STYLE, "language": "en"},
        {**STYLE, "formal": 1},
        {**STYLE, "length": True},
        {**STYLE, "length": -5},
        {**STYLE, "humor": 60.0},
        {**STYLE, "humor": 101},
        {**STYLE, "formality": 48},
        {**STYLE, "initiative": "50"},
        {**STYLE, "honorific": 5},
        {**STYLE, "honorific": "a" * 31},
        {**STYLE, "profile_name": "a" * 31},
        {**STYLE, "profile_name": "a\nb"},
    ],
)
async def test_bad_style_cannot_change_options(installed, changes):
    _, entry, user = installed
    rt = entry.runtime_data
    before = dict(entry.options), dict(rt.settings), console.version(rt)
    with pytest.raises(Rejected, match="denied"):
        await write(rt, user, "style_save", console.version(rt), changes)
    assert (entry.options, rt.settings, console.version(rt)) == before


async def test_style_requires_live_admin(installed, monkeypatch):
    hass, entry, owner = installed
    rt = entry.runtime_data
    revision = console.version(rt)
    user = await hass.auth.async_create_user("Other", group_ids=[GROUP_ID_USER])
    rt.settings.update(profile_readers=[user.id])
    assert not (await console.execute(rt, user, Context(user_id=user.id), {}))["admin"]
    for rev in [revision, "old"]:
        with pytest.raises(Rejected, match="denied"):
            await write(rt, user, "style_save", rev, STYLE)
    monkeypatch.setattr(rt, "closed", True)
    with pytest.raises(Rejected, match="conflict"):
        await write(rt, owner, "style_save", revision, STYLE)
    assert console.version(rt) == revision


async def test_update_failure_does_not_change_runtime(installed, monkeypatch):
    hass, entry, owner = installed
    rt = entry.runtime_data
    before = dict(entry.options), dict(rt.settings), console.version(rt)
    with monkeypatch.context() as m:
        m.setattr(hass.config_entries, "async_update_entry", lambda *a, **k: False)
        with pytest.raises(Rejected, match="conflict"):
            await write(rt, owner, "style_save", console.version(rt), STYLE)
    assert (entry.options, rt.settings, console.version(rt)) == before


async def test_concurrent_style_saves_and_reload(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data
    old = console.version(rt)
    other = {**STYLE, "honorific": "", "profile_name": ""}
    results = await asyncio.gather(
        *(write(rt, owner, "style_save", old, changes) for changes in (STYLE, other)),
        return_exceptions=True,
    )
    assert sum(isinstance(r, Rejected) and r.key == "conflict" for r in results) == 1
    assert sum(isinstance(r, dict) and r["saved"] for r in results) == 1
    current = console.version(rt)
    assert current != old
    assert (await write(rt, owner, "style_save", current, other))["saved"]
    current = console.version(rt)
    assert (await write(rt, owner, "style_save", current, other))["version"] == current
    await hass.config_entries.async_reload(entry.entry_id)
    rt = entry.runtime_data
    for stale in (old, current):
        with pytest.raises(Rejected, match="conflict"):
            await write(rt, owner, "style_save", stale, STYLE)
    assert all(rt.settings[k] == entry.options[k] == v for k, v in other.items())


async def test_websocket_preview_save_memory_and_reopen(installed):
    hass, entry, owner = installed
    await hass.async_start()
    rt = entry.runtime_data
    before = dict(entry.options)
    initial = rt.rights_revision, rt.db.revision, rt.provider.calls, rt.paid.calls
    url = f"http://127.0.0.1:{hass.http.server_port}/api/websocket"
    grant = await hass.auth.async_create_refresh_token(owner, client_id="https://example.test/")
    async with aiohttp.ClientSession() as session, asyncio.timeout(12), session.ws_connect(url) as ws:
        assert (await ws.receive_json())["type"] == "auth_required"
        await ws.send_json({"type": "auth", "access_token": hass.auth.async_create_access_token(grant)})
        assert (await ws.receive_json())["type"] == "auth_ok"

        async def send(seq, command="personal", **fields):
            await ws.send_json({"id": seq, "type": "friday_local/" + command, **fields})
            data = await ws.receive_json()
            assert data["id"] == seq
            return data

        rev = (await send(1))["result"]["version"]
        assert (
            "Captain Nova"
            in (await send(2, "style_preview", style=STYLE, language="de"))["result"]["sample"]
        )
        assert entry.options == before and console.version(rt) == rev
        first = await send(3, op="style_save", revision=rev, changes=STYLE)
        assert first["result"]["saved"] and entry.options == {**before, **STYLE}
        assert (await send(4, "list"))["result"]["style"] == STYLE
        stale = await send(5, op="style_save", revision=rev, changes={**STYLE, "formal": True})
        assert stale["error"]["code"] == "conflict"
        second = await send(
            6,
            op="preferences",
            revision=first["result"]["version"],
            changes={"memory_read": False, "memory_write": True},
        )
        assert second["result"]["version"] == (await send(7))["result"]["version"]
        assert second["result"]["version"] != first["result"]["version"]
        assert (
            await send(
                8, op="style_save", revision=second["result"]["version"], changes={**STYLE, "humor": 100}
            )
        )["result"]["saved"]
    assert initial == (rt.rights_revision, rt.db.revision, rt.provider.calls, rt.paid.calls)
    assert "Captain Nova" in (await say(hass, entry, owner.id, "Hallo"))[0]
    await hass.config_entries.async_reload(entry.entry_id)
    rt = entry.runtime_data
    assert rt.journal.data["prefs"][owner.id]["memory_read"] is False
    assert rt.settings["humor"] == 100
    assert "Captain Nova" in (await say(hass, entry, owner.id, "Hallo"))[0]
