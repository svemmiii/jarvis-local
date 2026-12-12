"""Authenticated scope transitions, real Recorder histories and explicit physical choices."""

import asyncio
from datetime import UTC, datetime, timedelta
from unittest.mock import patch

import pytest
from homeassistant.auth.const import GROUP_ID_USER
from homeassistant.core import Context
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.recorder import get_instance
from homeassistant.util.dt import get_default_time_zone
from test_household import create, grant
from test_v020 import fixture_device
from test_v021_devices import dialogue

from custom_components.friday_local import admin, console, habits, people
from custom_components.friday_local.access import identify, permitted
from custom_components.friday_local.model import Rejected


async def edit(rt, user, op, changes, key=""):
    return await console.execute(
        rt,
        user,
        Context(user_id=user.id),
        dict(op=op, changes=changes, key=key, revision=console.version(rt)),
    )


async def start(h):
    await h.async_start()
    db = get_instance(h)
    await asyncio.wait_for(db.async_recorder_ready.wait(), 10)
    return db


@pytest.mark.parametrize("installed", ["recorder"], indirect=True)
async def test_history_choice_and_facts(installed):
    h, entry, user = installed
    rt = entry.runtime_data
    db = await start(h)
    zone = get_default_time_zone()
    today = datetime.now(zone).replace(hour=0, minute=0, second=0, microsecond=0)
    with patch.object(er, "utcnow", return_value=datetime.now(UTC) - timedelta(days=5)):
        ids = [
            create(h, "sensor", name.lower(), name + " Temperatur", name, "temperature", "°C", "17")
            for name in ("Lesesaal", "Depot")
        ]
        co = create(h, "sensor", "level", "Luftwert", "Depot", "carbon_dioxide", "ppm", "300")
    for n, key in enumerate([*ids, co]):
        values = [15 + n, 18 + n, 22 + n] if n < 2 else [440, 540, 940]
        attrs = {
            "device_class": "temperature" if n < 2 else "carbon_dioxide",
            "unit_of_measurement": "°C" if n < 2 else "ppm",
        }
        for hours, v in zip((49, 25, 12), values, strict=True):
            h.states.async_set(key, str(v), attrs, timestamp=(today - timedelta(hours=hours)).timestamp())
    await db.async_block_till_done()
    await rt.catalog.rebuild()
    await grant(rt, user.id, [*ids, co])
    rt.settings.update(diagnostic_trace=True)
    ask = dialogue(installed)
    line = await ask("Wie warm war es gestern?")
    assert "Lesesaal" in line and "Depot" in line, line
    line = await ask("Temperatur")
    assert "Lesesaal" in line and "Depot" in line and "Mittelwert" not in line, line
    line = await ask("Depot")
    assert "Mittelwert" in line and "21 °C" in line, line
    line = await ask("Und vorgestern?")
    assert "Depot" in line and "16,13" in line or "Depot" in line and "16,12" in line, line
    line = await ask("Wie hoch war CO₂ gestern maximal?")
    assert "940" in line and "12:00" in line, line
    line = await ask("Und wann war das?")
    assert "12:00" in line and not rt.traces[-1][1].get("recorder_called"), line
    line = await ask("Wie hoch war er gestern im Durchschnitt?")
    assert "740 ppm" in line and "Mittelwert" in line, line
    assert "kein genauer Zeitpunkt" in await ask("Und wann war das?")
    await grant(rt, user.id, [co], "block")
    assert "740" not in await ask("Und vorgestern?")
    assert not rt.provider.calls


async def test_local_humidity_disagreement(installed):
    h, entry, user = installed
    rt = entry.runtime_data
    ids = [
        create(h, "sensor", f"h_{i}", label, "Archiv", "humidity", "%", str(value))
        for i, (label, value) in enumerate(
            [("Nord", 0), ("West", 48), ("Differenz", 16), ("Prognose", 87), ("Ost", 101)]
        )
    ]
    await rt.catalog.rebuild()
    await grant(rt, user.id, ids)
    line = await dialogue(installed)("Wie feucht ist es im Archiv?")
    assert all(v in line for v in ("West", "48", "Nord", "0 %", "auffällig")), line
    assert all(v not in line for v in ("101", "87", "16", "0 bis 48")), line
    assert not rt.provider.calls


@pytest.mark.parametrize("installed", ["recorder"], indirect=True)
async def test_read_only_switch_and_generic_habits(installed):
    h, entry, user = installed
    rt = entry.runtime_data
    db = await start(h)
    zone = get_default_time_zone()
    today = datetime.now(zone)
    with patch.object(er, "utcnow", return_value=datetime.now(UTC) - timedelta(days=35)):
        eid = (
            er.async_get(h)
            .async_get_or_create("switch", "fixture", "extract", original_name="Cirrus")
            .entity_id
        )
    for n in range(28, 0, -1):
        start_ts = (
            (today - timedelta(days=n)).replace(hour=11, minute=0, second=0, microsecond=0).timestamp()
        )
        for status, offset in (("off", -2), ("on", 0), ("off", 720), ("on", 9000), ("off", 9720)):
            h.states.async_set(eid, status, timestamp=start_ts + offset)
    await db.async_block_till_done()
    await rt.catalog.rebuild()
    await grant(rt, user.id, [eid], "read_only")
    p = await admin.prepare(rt, user.id, "selected", "classify", [eid], purpose="comfort_fan")
    await admin.apply(rt, user.id, p["token"])
    actor = await identify(rt, Context(user_id=user.id), None, None)
    assert not permitted(rt, actor, rt.catalog.live(eid), 2)
    ask = dialogue(installed, "habits21")
    line = await ask("Wie lange lief der Lüfter gestern?")
    assert "1440 s" in line, line
    q = "Wie lange läuft der Lüfter normalerweise?"
    await edit(rt, user, "habit_policy", {"categories": ["duration"]})
    await edit(rt, user, "habit_options", {"opt_in": True, "excluded": []})
    assert not habits.scopes(rt, user.id)
    assert "Minuten" not in await ask(q)
    scopes = {"policy": ["devices"], "personal": ["devices"], "excluded": [], "keep_legacy": False}
    await edit(rt, user, "analysis", scopes)
    line = await ask(q)
    assert "Wochenende" in line, line
    line = await ask("Werktags")
    assert "12 min" in line and "merken" in line, line
    assert not habits.visible(rt, actor)
    await ask("Ja")
    assert len(habits.visible(rt, actor)) == 1
    line = await ask("Wie oft läuft Cirrus normalerweise werktags?")
    assert "2 Mal" in line, line
    await ask("Nein")
    line = await ask("Wann geht der Lüfter üblicherweise werktags an?")
    assert "11:00" in line, line
    await h.config_entries.async_reload(entry.entry_id)
    rt = entry.runtime_data
    assert habits.scopes(rt, user.id) == {"devices"}
    assert rt.db.grants[eid].function == "comfort_fan" and rt.db.grants[eid].level == 1
    assert len(habits.visible(rt, actor)) == 1
    await edit(rt, user, "analysis", {**scopes, "personal": []})
    assert not habits.visible(rt, actor)
    assert "Zustimmung" in await ask(q)
    await edit(rt, user, "forget_habits", {})
    assert not habits.own(rt, user.id)["habits"] and not rt.provider.calls


async def test_two_party_link_consent_replacement_and_revocation(installed):
    h, entry, admin_user = installed
    rt = entry.runtime_data
    rt.settings.update(everyday=True, adopt_existing=True)
    user = await h.auth.async_create_user("Local Test", group_ids=[GROUP_ID_USER])
    device, ids = await fixture_device(h, user.id, "Birch", "Phone", "72")
    reg = er.async_get(h)
    companion = h.config_entries.async_get_entry(reg.async_get(ids[0]).config_entry_id)
    h.config_entries.async_update_entry(
        companion, data={k: v for k, v in companion.data.items() if k != "user_id"}
    )
    person = reg.async_get_or_create("person", "person", "sample_member", original_name="Sample member")
    h.states.async_set(person.entity_id, "home", dict(user_id=user.id, device_trackers=[ids[2]]))
    await rt.catalog.rebuild()
    caller = await identify(rt, Context(user_id=user.id), None, None)
    item = rt.catalog.live(ids[0])
    data = await edit(rt, user, "get", {})
    issue = data["device_issues"][0]
    assert issue["reason"] == "confirm_owner" and not data["devices"]
    assert not permitted(rt, caller, item, 1)
    identity = {"identity": issue["identity"]}
    with pytest.raises(Rejected):
        await edit(rt, admin_user, "bind_device", {**identity, "account": user.id}, device.id)
    await edit(rt, user, "bind_device", identity, device.id)
    assert not permitted(rt, caller, item, 1)
    assert len((await edit(rt, admin_user, "get", {}))["device_approvals"]) == 1
    await edit(rt, admin_user, "bind_device", {**identity, "account": user.id}, device.id)
    assert permitted(rt, caller, item, 1)
    assert people.cards(rt, caller)[0]["manual"]
    await edit(rt, user, "bind_device", {**identity, "remove": True}, device.id)
    assert not permitted(rt, caller, item, 1)
    await edit(rt, user, "bind_device", identity, device.id)
    await edit(rt, admin_user, "bind_device", {**identity, "account": user.id}, device.id)
    reg.async_update_entity(ids[-1], new_unique_id="replacement")
    assert not permitted(rt, caller, item, 1)
