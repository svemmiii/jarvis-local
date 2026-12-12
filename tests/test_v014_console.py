"""Live per-user web socket, upgrade preview and derived access tests."""

import asyncio

import aiohttp
import pytest
from homeassistant.auth.const import GROUP_ID_USER
from homeassistant.components.homeassistant.exposed_entities import async_expose_entity
from homeassistant.core import Context
from test_household import create, grant, say
from test_v014 import bind

from custom_components.friday_local import console, memory
from custom_components.friday_local.access import identify, permitted
from custom_components.friday_local.model import Rejected


async def test_authenticated_setup_and_legacy_consent(installed):
    from homeassistant.helpers.http import current_request

    from custom_components.friday_local.config_flow import FridayFlow

    hass, entry, owner = installed
    flow = FridayFlow()
    flow.hass = hass
    token = current_request.set({"hass_user": owner})
    try:
        form = await flow.async_step_user()
        assert form["description_placeholders"]["account"] == owner.name
        assert form["data_schema"]({})["everyday"] is True
    finally:
        current_request.reset(token)
    rt = entry.runtime_data
    old = create(hass, "light", "old", "Hall lamp")
    async_expose_entity(hass, "conversation", old, True)
    await rt.catalog.rebuild()
    hass.config_entries.async_update_entry(
        entry, data={k: v for k, v in entry.data.items() if k != "policy_version"}
    )
    plan = await console.prepare(rt, owner, {"everyday": True})
    assert plan["ambiguous"] >= 1 and not rt.automatic
    await console.apply(rt, owner, plan["token"])
    await hass.config_entries.async_reload(entry.entry_id)
    rt = entry.runtime_data
    new = create(hass, "light", "new", "Desk lamp")
    async_expose_entity(hass, "conversation", new, True)
    await rt.catalog.rebuild()
    assert old not in rt.automatic and new in rt.automatic


async def test_defaults_and_restrictions(installed):
    hass, entry, user = installed
    rt = entry.runtime_data
    acct = await hass.auth.async_create_user("Jamie", group_ids=[GROUP_ID_USER])
    e = create(hass, "light", "hafen", "Hafenlampe", "Studio")
    risky = create(hass, "light", "heater", "Heizung")
    switch = create(hass, "switch", "unknown", "Unknown")
    temp = create(hass, "sensor", "temper", "Temperatur", "Studio", "temperature", "°C", "22")
    for eid in [e, risky, switch, temp]:
        async_expose_entity(hass, "conversation", eid, eid != temp)
    await rt.catalog.rebuild()
    from custom_components.friday_local.access import profile_level

    assert profile_level(rt.settings, acct.id) == 0
    assert not rt.automatic
    p = await console.prepare(rt, user, {"everyday": True})
    assert p["added"] >= 1 and p["controls"] == 1 and p["protected"] >= 1, p
    with pytest.raises(Rejected):
        await console.apply(rt, user, "wrong")
    await console.apply(rt, user, p["token"])
    await hass.config_entries.async_reload(entry.entry_id)
    rt = entry.runtime_data
    assert (
        rt.settings["everyday"]
        and e in rt.automatic
        and temp not in rt.automatic
        and risky not in rt.automatic
    )
    actor = await identify(rt, Context(user_id=acct.id), None, None)
    assert actor.personal and permitted(rt, actor, rt.catalog.live(e), 2)
    assert not permitted(rt, actor, rt.catalog.live(switch), 2)
    assert "Jamie" in (await say(hass, entry, acct.id, "Wer bin ich?"))[0]
    answer, cid = await say(hass, entry, acct.id, "Wenn ich Kajüte sage, meine ich die Hafenlampe")
    assert "merken" in answer and not rt.journal.data["facts"], answer
    await say(hass, entry, acct.id, "Ja", cid)
    assert any(v["owner"] == acct.id and v["text"] == "Kajüte" for v in rt.journal.data["facts"].values())
    assert not rt.db.grants
    log = []
    bind(hass, "light", "turn_on turn_off", log)
    assert "eingeschaltet" in (await say(hass, entry, acct.id, "Schalte die Hafenlampe ein"))[0]
    assert len(log) == 1
    draft = await console.prepare(rt, user, {"wide_read": True, "blocked_functions": ["off"]})
    await console.apply(rt, user, draft["token"])
    await say(hass, entry, acct.id, "Schalte die Hafenlampe aus")
    assert len(log) == 1
    assert "22" in (await say(hass, entry, acct.id, "Wie warm ist es im Studio?"))[0]
    await grant(rt, user.id, [e], "revoke")
    assert rt.db.grants[e].block_bulk and not permitted(rt, actor, rt.catalog.live(e), 1)
    for k, v in [
        ("blocked_domains", ["sensor"]),
        ("blocked_entities", [temp]),
        ("blocked_users", [acct.id]),
        ("blocked_groups", [GROUP_ID_USER]),
    ]:
        rt.settings[k] = v
        assert not permitted(rt, actor, rt.catalog.live(temp), 1)
        rt.settings[k] = []
    from custom_components.friday_local.access import checked_search

    async def withdrawn_during_search():
        rt.rights_revision += 1
        return [temp]

    with pytest.raises(Rejected, match="targets_changed"):
        await checked_search(rt, actor, withdrawn_during_search())
    await memory.mutate(rt, actor, "note", "Notebook")
    await hass.auth.async_remove_user(acct)
    await asyncio.sleep(0.2)
    assert not rt.journal.data["facts"]


async def test_personal_socket(installed):
    hass, entry, user = installed
    rt = entry.runtime_data
    second = await hass.auth.async_create_user("Pat", group_ids=[GROUP_ID_USER])
    await hass.async_start()
    other = foreign_timer = ""
    url = f"http://127.0.0.1:{hass.http.server_port}/api/websocket"
    async with aiohttp.ClientSession() as session, asyncio.timeout(15):
        for who in [user, second]:
            refresh = await hass.auth.async_create_refresh_token(who, client_id="https://example.test/")
            async with session.ws_connect(url) as ws:
                assert (await ws.receive_json())["type"] == "auth_required"
                await ws.send_json(
                    {"type": "auth", "access_token": hass.auth.async_create_access_token(refresh)}
                )
                assert (await ws.receive_json())["type"] == "auth_ok"
                seq = 0
                revision = ""

                async def run(op="get", ok=True, **kw):
                    nonlocal seq, revision
                    seq += 1
                    await ws.send_json(
                        {"id": seq, "type": "friday_local/personal", "op": op, "revision": revision, **kw}
                    )
                    data = await ws.receive_json()
                    assert data["success"] == ok, (op, data)
                    out = data.get("result", {})
                    revision = out.get("version", revision)
                    return out

                snapshot = await run()
                assert snapshot["admin"] == who.is_admin and not snapshot["facts"]
                if who.is_admin:
                    await run("habit_policy", changes={"categories": ["light"]})
                    await run("power_wait", changes={"seconds": 15})
                    await run()
                    await run(
                        "relation_preview",
                        False,
                        changes={"type": "group", "members": [], "name": "Unknown"},
                    )
                    plan = await run("preview", changes={"everyday": True})
                    await run("commit", key=plan["token"])
                    await run("commit", False, key=plan["token"])
                    await run()
                    await run("preview", False, changes={"admin": True})
                    await run("preview", False, changes={"everyday": 1})
                    await run("preview", False, changes={"blocked_groups": 42})
                    await run("preview", False, changes={"blocked_users": [user.id]})
                else:
                    assert "policy" not in snapshot
                    await run("habit_policy", False, changes={"categories": ["light"]})
                    await run("power_wait", False, changes={"seconds": 15})
                    await run("relation_evidence", False, changes={})
                    await run("relation_preview", False, changes={})
                    await run("relation_commit", False, key="another")
                    await run("preview", False, changes={"everyday": False})
                    await run("forget", False, key=other)
                    await run("delete", False, key=foreign_timer)
                actor = await identify(rt, Context(user_id=who.id), None, None)
                await memory.mutate(rt, actor, "note", "Private " + who.name)
                await say(hass, entry, who.id, "Timer für 10 Minuten")
                data = await run()
                assert len(data["facts"]) == len(data["jobs"]) == 1, data
                key = data["facts"][0]["id"]
                timer = data["jobs"][0]["id"]
                await run("edit", key=key, value="Changed")
                await run("edit", False, key=key, value="Stale")
                assert (await run())["facts"][0]["text"] == "Changed"
                await run("pause", key=timer)
                assert (await run())["jobs"][0]["status"] == "paused"
                await run("resume", key=timer)
                await run()
                await run("preferences", changes={"memory_read": False, "memory_write": False})
                assert not (await run())["settings"]["memory_read"]
                with pytest.raises(Rejected):
                    await memory.mutate(rt, actor, "note", "Ignored")
                if who.is_admin:
                    other, foreign_timer = key, timer
                else:
                    await run("forget", key=key)
                    await run()
                    await run("delete", key=timer)
                    assert not (await run())["facts"]
    await hass.config_entries.async_reload(entry.entry_id)
    assert entry.runtime_data.settings["everyday"]
    assert entry.runtime_data.journal.data["prefs"][user.id]["memory_read"] is False
