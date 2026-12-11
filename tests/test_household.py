"""Public HA conversation path with real registries and synthetic home devices."""

from datetime import datetime, timedelta, timezone
from time import time
from zoneinfo import ZoneInfo

import pytest
from homeassistant.components import conversation
from homeassistant.core import Context, SupportsResponse
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import entity_registry as er

from custom_components.friday_local import admin
from custom_components.friday_local.model import Rejected


def create(
    hass,
    domain,
    obj,
    name,
    area="",
    kind=None,
    unit=None,
    value="off",
    attrs=None,
    platform="fixture",
):
    reg = er.async_get(hass)
    entry = reg.async_get_or_create(
        domain,
        platform,
        obj,
        suggested_object_id=obj,
        original_name=name,
        original_device_class=kind,
        unit_of_measurement=unit,
    )
    if area:
        reg.async_update_entity(entry.entity_id, area_id=ar.async_get(hass).async_get_or_create(area).id)
    attributes = dict(attrs or {})
    if kind:
        attributes["device_class"] = kind
    if unit:
        attributes["unit_of_measurement"] = unit
    hass.states.async_set(entry.entity_id, value, attributes)
    return entry.entity_id


async def grant(rt, uid, ids, mode="read", scope="selected", role=None):
    plan = await admin.prepare(rt, uid, scope, mode, ids, role)
    await admin.apply(rt, uid, plan["token"])
    return plan


async def say(hass, entry, uid, line, cid=None, context=None, satellite_id=None):
    eid = er.async_get(hass).async_get_entity_id("conversation", "friday_local", entry.entry_id)
    response = await conversation.async_converse(
        hass,
        line,
        cid,
        context or Context(user_id=uid),
        "de",
        eid,
        satellite_id=satellite_id,
    )
    return response.response.speech["plain"]["speech"], response.conversation_id


@pytest.mark.asyncio
async def test_manual_follow_isolation_and_revoke(installed):
    hass, entry, user = installed
    rt = entry.runtime_data
    eid = create(
        hass,
        "light",
        "flur",
        "Flurlicht",
        "Flur",
        attrs={"supported_color_modes": ["brightness"]},
    )
    second = create(hass, "light", "bad", "Leuchte", "Bad")
    await rt.catalog.rebuild()
    calls = []

    async def device(call):
        calls.append((call.service, call.data["entity_id"], call.context.user_id))
        hass.states.async_set(
            call.data["entity_id"],
            "on" if call.service == "turn_on" else "off",
            {
                "brightness": round(255 * call.data.get("brightness_pct", 100) / 100),
                "supported_color_modes": ["brightness"],
            },
            context=call.context,
        )

    for service in ("turn_on", "turn_off"):
        hass.services.async_register("light", service, device)
    assert "Steuerfreigabe" in (await say(hass, entry, user.id, "Schalte das Flurlicht ein"))[0]
    await grant(rt, user.id, [eid, second], "control")
    reply, cid = await say(hass, entry, user.id, "Schalte das Licht im Flur an.")
    assert "eingeschaltet" in reply
    assert (await say(hass, entry, user.id, "Und jetzt wieder aus.", cid))[0].endswith("ausgeschaltet.")
    assert len(calls) == 2 and all(c[1:] == (eid, user.id) for c in calls)
    ctx = Context(user_id=user.id)
    assert (
        "Prozent" in (await say(hass, entry, user.id, "Stelle das Flurlicht auf 35 Prozent", cid, ctx))[0]
    )
    assert (
        "bereits" in (await say(hass, entry, user.id, "Stelle das Flurlicht auf 35 Prozent", cid, ctx))[0]
    )
    other = await hass.auth.async_create_user("Fixture guest")
    assert (await say(hass, entry, other.id, "Wieder aus", cid))[0] in {
        "Unauthorized",
        "Welches Gerät ist gemeint?",
    }
    assert "Welches" in (await say(hass, entry, other.id, "Wieder aus"))[0]
    await say(hass, entry, user.id, "Wie hoch ist der Mount Everest?", cid)
    assert "Welches" in (await say(hass, entry, user.id, "Wieder aus", cid))[0]
    assert len(calls) == 3
    reply, cid = await say(hass, entry, user.id, "Schalte alle Lichter ein")
    assert "Flurlicht" in reply
    await grant(rt, user.id, [eid], "revoke")
    await say(hass, entry, user.id, "Wieder aus", cid)
    # The first lamp was already on at 35%. Only the still-off target needed dispatch.
    assert calls[3:] == [("turn_on", second, user.id)] and rt.provider.calls == 0
    assert (
        await say(
            hass,
            entry,
            user.id,
            "Schalte das Licht im Bad an",
            satellite_id="assist_satellite.other",
        )
    )[0].startswith("Ich finde kein")


@pytest.mark.asyncio
async def test_climate_and_ambiguity(installed):
    hass, entry, user = installed
    rt = entry.runtime_data
    ids = [
        create(hass, "sensor", obj, name, area, dc, unit, value)
        for obj, name, area, dc, unit, value in [
            ("co", "Innenluft", "Wohnzimmer", "carbon_dioxide", "ppm", "891"),
            ("co_forecast", "Vorhersage", "Wohnzimmer", "carbon_dioxide", "ppm", "981"),
            ("t1", "Luft", "Wohnzimmer", "temperature", "°C", "23"),
            ("t2", "Luft", "Küche", "temperature", "°F", "70.52"),
            ("t3", "Luft", "Bad", "temperature", "°C", "unavailable"),
            ("cpu", "CPU Temperatur", "Küche", "temperature", "°C", "60"),
        ]
    ]
    lamps = [
        create(hass, "light", "ceiling_" + str(pos), "Deckenlicht", area)
        for pos, area in enumerate(("Küche", "Flur"))
    ]
    await rt.catalog.rebuild()
    await grant(rt, user.id, ids + lamps)
    await grant(rt, user.id, lamps, "control")
    speech, cid = await say(hass, entry, user.id, "Wie hoch ist CO₂ im Wohnzimmer?")
    assert "891 ppm" in speech
    hass.states.async_set(ids[0], "894", {"unit_of_measurement": "ppm", "device_class": "carbon_dioxide"})
    assert "894 ppm" in (await say(hass, entry, user.id, "Und in ppm?", cid))[0]
    hass.states.async_set(ids[0], "unknown")
    assert "nicht verfügbar" in (await say(hass, entry, user.id, "Und in ppm?", cid))[0]
    speech, _ = await say(hass, entry, user.id, "Welcher Raum ist am wärmsten?")
    assert "Wohnzimmer mit 23 °C" in speech and "Bad" in speech and "CPU" not in speech
    hass.states.async_set(ids[3], "23", {"unit_of_measurement": "°C", "device_class": "temperature"})
    assert "Küche, Wohnzimmer" in (await say(hass, entry, user.id, "Welcher Raum ist am wärmsten?"))[0]
    reply, cid = await say(hass, entry, user.id, "Schalte das Deckenlicht ein")
    assert "Küche" in reply and "Flur" in reply
    events = []

    async def device(call):
        events.append(call.data["entity_id"])
        hass.states.async_set(call.data["entity_id"], "on")

    hass.services.async_register("light", "turn_on", device)
    assert "eingeschaltet" in (await say(hass, entry, user.id, "Küche", cid))[0]
    assert events == [lamps[0]]
    assert "eingeschaltet" in (await say(hass, entry, user.id, "Ist das Licht in der Küche an?"))[0]
    assert len(events) == 1 and rt.provider.calls == 0


@pytest.mark.asyncio
async def test_bulk_snapshot_and_identity(installed):
    hass, entry, user = installed
    rt = entry.runtime_data
    bulk = [
        create(hass, "sensor", f"air_{n}", f"Air {n}", "Room", "temperature", "°C", "22")
        for n in range(1000)
    ]
    private = create(hass, "sensor", "bed_rest", "Schlafstatus", value="on")
    await rt.catalog.rebuild()
    plan = await admin.prepare(rt, user.id, "all", "read", [])
    assert plan["changed"] == 1000 and plan["excluded"] >= 1
    with pytest.raises(Rejected):
        await admin.apply(rt, "different", plan["token"])
    await admin.apply(rt, user.id, plan["token"])
    assert len(rt.db.grants) == 1000 and all(g.level == 1 for g in rt.db.grants.values())
    assert private not in rt.db.grants
    later = create(hass, "sensor", "later", "New", "Room", "temperature", "°C", "24")
    reg = er.async_get(hass)
    reg.async_remove(bulk[0])
    hass.states.async_remove(bulk[0])
    repl = create(
        hass,
        "sensor",
        "air_0",
        "Replacement",
        "Room",
        "temperature",
        "°C",
        "99",
        platform="fixture_alt",
    )
    assert repl == bulk[0]
    await rt.catalog.rebuild()
    assert later not in rt.db.grants
    assert not admin.describe(rt, rt.catalog.items[repl])["level"]
    await grant(rt, user.id, [], "revoke", "revoke_all")
    assert not rt.db.grants


@pytest.mark.asyncio
async def test_timers_restart_notify_once(installed):
    hass, entry, user = installed
    delivered = []

    async def phone(call):
        delivered.append(dict(call.data))

    hass.services.async_register("notify", "mobile_app_fixture", phone)
    hass.config_entries.async_update_entry(
        entry, options={"jobs": True, "private_notify": "mobile_app_fixture"}
    )
    await hass.config_entries.async_reload(entry.entry_id)
    assert "gespeichert" in (await say(hass, entry, user.id, "Baguette-Timer für 7 Minuten"))[0]
    assert "gespeichert" in (await say(hass, entry, user.id, "Timer für 40 Sekunden"))[0]
    assert "mehrere" in (await say(hass, entry, user.id, "Wie lange hat der Timer noch?"))[0]
    assert "aktualisiert" in (await say(hass, entry, user.id, "Pausiere Baguette Timer"))[0]
    assert "Sekunden" in (await say(hass, entry, user.id, "Restzeit Baguette Timer"))[0]
    assert (
        "gespeichert"
        in (
            await say(
                hass,
                entry,
                user.id,
                "Erinnere mich in drei Stunden an Müll rausbringen",
            )
        )[0]
    )
    await hass.config_entries.async_reload(entry.entry_id)
    rt = entry.runtime_data
    assert len(rt.db.jobs) == 3 and any(j["status"] == "paused" for j in rt.db.jobs.values())
    assert not delivered
    async with rt.db.lock:
        key = next(k for k, j in rt.db.jobs.items() if j["kind"] == "reminder")
        await rt.db.commit(jobs={**rt.db.jobs, key: {**rt.db.jobs[key], "due": time() - 120}})
    await rt.scheduler.drain()
    await rt.scheduler.drain()
    assert len(delivered) == 1 and "Müll rausbringen" in delivered[0]["message"]
    assert rt.db.jobs[key]["status"] == "submitted"
    await hass.config_entries.async_reload(entry.entry_id)
    await entry.runtime_data.scheduler.drain()
    assert len(delivered) == 1


@pytest.mark.asyncio
async def test_presence_restore_and_permissions(installed):
    hass, entry, user = installed
    rt = entry.runtime_data
    rt.settings["presence_enabled"] = True
    old = datetime.now(timezone.utc) - timedelta(days=30)
    key = create(
        hass,
        "device_tracker",
        "p1",
        "Personal tracker",
        value="home",
        attrs={"gps_timestamp": old.isoformat()},
    )
    await rt.catalog.rebuild()
    await grant(rt, user.id, [key])
    await grant(rt, user.id, [key], "role", role="gps")
    assert rt.presence.state == "unknown"
    hass.states.async_set(key, "home", {"gps_timestamp": datetime.now(timezone.utc).isoformat()})
    rt.presence.update()
    assert rt.presence.state == "present"
    hass.states.async_set(
        key,
        "home",
        {"restored": True, "gps_timestamp": datetime.now(timezone.utc).isoformat()},
    )
    rt.presence.update()
    assert rt.presence.state == "unknown"
    await grant(rt, user.id, [key], "revoke")
    assert not rt.presence.ids and rt.presence.state == "unknown"


@pytest.mark.asyncio
async def test_weather_forecast_home_only(installed):
    hass, entry, user = installed
    rt = entry.runtime_data
    eid = create(
        hass,
        "weather",
        "city",
        "Wetterquelle",
        value="rainy",
        attrs={"temperature": 10, "temperature_unit": "°C", "supported_features": 1},
    )
    await rt.catalog.rebuild()
    await grant(rt, user.id, [eid])
    tomorrow = datetime.now(ZoneInfo(hass.config.time_zone)).date() + timedelta(days=1)

    async def forecast(call):
        assert call.context.user_id == user.id and call.data["type"] == "daily"
        return {eid: {"forecast": [{"datetime": tomorrow.isoformat(), "condition": "rainy"}]}}

    hass.services.async_register(
        "weather", "get_forecasts", forecast, supports_response=SupportsResponse.ONLY
    )
    assert "10 °C" in (await say(hass, entry, user.id, "Wie ist das Wetter?"))[0]
    assert "regnerisch" in (await say(hass, entry, user.id, "Regnet es morgen?"))[0]
    assert "keine Quelle" in (await say(hass, entry, user.id, "Wie ist das Wetter in Berlin?"))[0]
    assert rt.provider.calls == 0
