"""Contract tests with native HA state events and the supported tracker attribute shapes."""

from datetime import datetime, timezone
from time import time
from types import SimpleNamespace

import pytest
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_send
from test_household import create, grant

from custom_components.jarvis_local import presence as presence_module
from custom_components.jarvis_local.sensor import LastPresence


async def enable(hass, entry):
    hass.config_entries.async_update_entry(entry, options={**entry.options, "presence_enabled": True})
    await hass.config_entries.async_reload(entry.entry_id)
    return entry.runtime_data


def gps(lat, home):
    return {
        "tracking_type": "position",
        "source_type": "gps",
        "latitude": lat,
        "longitude": 1.0,
        "gps_accuracy": 12.0,
        "in_zones": ["zone.home"] if home else [],
    }


@pytest.mark.asyncio
async def test_companion_real_shape_only_changed_position_is_device_evidence(installed, monkeypatch):
    hass, entry, owner = installed
    rt = await enable(hass, entry)
    phone = create(
        hass,
        "device_tracker",
        "phone",
        "Mobile tracker",
        value="home",
        attrs=gps(2, True),
        platform="mobile_app",
    )
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [phone])
    await grant(rt, owner.id, [phone], "role", role="gps")
    # Startup/reload must not re-stamp cached HA positions.
    assert rt.presence.state == "unknown"
    hass.states.async_set(phone, "home", dict(gps(2, True), battery_level=75))
    await hass.async_block_till_done()
    assert rt.presence.state == "unknown"
    hass.states.async_set(phone, "not_home", gps(3, False))
    await hass.async_block_till_done()
    assert (rt.presence.state, rt.presence.reason, rt.presence.last) == ("probably_away", "companion", None)
    hass.states.async_set(phone, "home", gps(2, True))
    await hass.async_block_till_done()
    assert rt.presence.state == "probably_present"
    stamp = rt.presence.motion[phone][1]
    rt.presence.motion[phone] = (rt.presence.motion[phone][0], stamp - 1900, "present")
    hass.states.async_set(phone, "home", dict(gps(2, True), battery_level=99))
    await hass.async_block_till_done()
    assert rt.presence.state == "unknown"
    await hass.config_entries.async_reload(entry.entry_id)
    assert entry.runtime_data.presence.state == "unknown"


@pytest.mark.asyncio
async def test_person_delegation_permissions_dedup_and_persistent_history(installed, monkeypatch):
    hass, entry, owner = installed
    rt = await enable(hass, entry)
    observed = datetime.now(timezone.utc)
    loc = dict(gps(2, True), gps_timestamp=observed.isoformat())
    tracker = create(hass, "device_tracker", "fix", "Fix", value="home", attrs=loc)
    person = create(
        hass,
        "person",
        "profile",
        "Profile",
        value="home",
        attrs={"source": tracker, "device_trackers": [tracker], "user_id": owner.id},
        platform="person",
    )
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [person])
    await grant(rt, owner.id, [person], "role", role="gps")
    assert rt.presence.state == "unknown" and tracker not in rt.presence.ids
    await grant(rt, owner.id, [tracker])
    assert rt.presence.state == "present" and tracker in rt.presence.ids
    await rt.presence.flush()
    assert rt.db.presence_log["source_id"] == person and rt.db.presence_log["evidence_id"] == tracker
    hass.states.async_set(tracker, "unavailable")
    await hass.async_block_till_done()
    assert rt.presence.state == "unknown"
    assert LastPresence(rt, "last_presence").native_value == observed
    await hass.config_entries.async_reload(entry.entry_id)
    rt = entry.runtime_data
    assert rt.presence.state == "unknown" and rt.presence.last == observed.timestamp()
    assert not rt.presence.motion
    await grant(rt, owner.id, [tracker], "revoke")
    await rt.presence.flush()
    assert rt.db.presence_log == {} and rt.presence.last is None and tracker not in rt.presence.ids


@pytest.mark.asyncio
async def test_manual_timestamp_survives_expiry_reload_and_clear(installed, monkeypatch):
    hass, entry, owner = installed
    rt = await enable(hass, entry)
    since = time()
    await rt.presence.set_override({"state": "present", "since": since, "until": since + 60})
    assert rt.db.presence_log["last_confirmed"] == since
    await hass.config_entries.async_reload(entry.entry_id)
    rt = entry.runtime_data
    monkeypatch.setattr(presence_module, "time", lambda: since + 80)
    rt.presence.update()
    assert rt.presence.state == "unknown" and rt.presence.last == since
    await rt.presence.set_override({})
    assert rt.presence.last is None and rt.db.presence_log == {}


@pytest.mark.asyncio
async def test_fritz_real_attribute_and_scoped_completed_scans(installed, monkeypatch):
    hass, entry, user = installed
    rt = await enable(hass, entry)
    now = time()
    clock = [now]
    monkeypatch.setattr(presence_module, "time", lambda: clock[0])
    mac = "00:00:00:00:00:01"
    remote = "fritz_config_entry"
    tracker_obj = SimpleNamespace(is_connected=True)
    coordinator = SimpleNamespace(
        signal_device_update="fixture-fritz-scan", devices={mac: tracker_obj}, device_discovery_enabled=True
    )
    fake_entry = SimpleNamespace(
        entry_id=remote,
        domain="fritz",
        runtime_data=coordinator,
        pref_disable_new_entities=False,
        disabled_by=None,
    )
    original = hass.config_entries.async_get_entry
    monkeypatch.setattr(
        hass.config_entries, "async_get_entry", lambda key: fake_entry if key == remote else original(key)
    )
    reg = er.async_get(hass)
    device = reg.async_get_or_create(
        "device_tracker",
        "fritz",
        mac + "_tracker",
        config_entry=fake_entry,
        suggested_object_id="fritz_tracker",
    ).entity_id
    attrs = {
        "tracking_type": "connection",
        "source_type": "router",
        "last_time_reachable": datetime.fromtimestamp(now - 5, timezone.utc).isoformat(),
        "in_zones": ["zone.home"],
    }
    hass.states.async_set(device, "home", attrs)
    await rt.catalog.rebuild()
    await grant(rt, user.id, [device])
    await grant(rt, user.id, [device], "role", role="router")
    assert rt.presence.state == "probably_present" and rt.presence.last is None
    clock[0] += 2000
    rt.presence.update()
    assert rt.presence.state == "unknown"
    tracker_obj.is_connected = False
    hass.states.async_set(device, "not_home", {**attrs, "in_zones": []})
    await hass.async_block_till_done()
    for _ in range(16):
        async_dispatcher_send(hass, coordinator.signal_device_update)
        await hass.async_block_till_done()
        clock[0] += 60
    assert rt.presence.state == "probably_away"
    clock[0] += 1900
    rt.presence.update()
    assert rt.presence.state == "unknown"
    hass.states.async_set(device, "unavailable")
    await hass.async_block_till_done()
    assert device not in rt.presence.negative
    await grant(rt, user.id, [device], "revoke")
    assert rt.presence.listener_count == 0


@pytest.mark.asyncio
async def test_equal_trust_conflict_does_not_confirm_local_presence(installed):
    hass, entry, user = installed
    rt = await enable(hass, entry)
    stamp = datetime.now(timezone.utc).isoformat()
    first = create(hass, "device_tracker", "x", "GPS 1", value="home", attrs={"gps_timestamp": stamp})
    second = create(hass, "device_tracker", "y", "GPS 2", value="not_home", attrs={"gps_timestamp": stamp})
    await rt.catalog.rebuild()
    for key in [first, second]:
        hass.states.async_set(key, "unknown")
        await grant(rt, user.id, [key])
        await grant(rt, user.id, [key], "role", role="gps")
    hass.states.async_set(second, "not_home", {"gps_timestamp": stamp})
    hass.states.async_set(first, "home", {"gps_timestamp": stamp})
    rt.presence.update()
    assert rt.presence.state == "unknown" and rt.presence.reason == "conflict"
    assert rt.presence.last is None and not rt.db.presence_log


def state(value, **attrs):
    return SimpleNamespace(state=value, attributes=attrs)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (True, None),
        (float("nan"), None),
        (-1, None),
        (3, 3),
        (None, None),
        ("2026-01-03T11:00:00", None),
        ("bad", None),
        ("1970-01-01T00:00:03Z", 3),
    ],
)
def test_time_contract(raw, expected):
    from custom_components.jarvis_local.presence_sources import timestamp

    assert timestamp(raw) == expected


@pytest.mark.parametrize(
    ("s", "r", "p", "motion", "scan", "expected"),
    [
        (None, "gps", "mobile_app", None, None, None),
        (state("home", gps_timestamp=2010), "gps", "fixture", None, None, None),
        (
            state("work", in_zones=["zone.work"], gps_timestamp=1950),
            "gps",
            "fixture",
            None,
            None,
            ("gps", "away"),
        ),
        (
            state("work", tracking_type="position", gps_timestamp=1950),
            "gps",
            "fixture",
            None,
            None,
            ("gps", "away"),
        ),
        (state("strange"), "gps", "fixture", None, None, None),
        (state("home", observation_time=1950), "gps", "fixture", None, None, ("gps", "present")),
        (state("home", gps_timestamp=1950, tracking_type="connection"), "gps", "fixture", None, None, None),
        (state("home", gps_timestamp=1950), "gps", "fritz", None, None, None),
        (state("home", gps_timestamp=1950, source_type="router"), "gps", "fixture", None, None, None),
        (state("home"), "gps", "mobile_app", (1000, "present"), None, None),
        (state("home"), "gps", "mobile_app", (1950, "away"), None, None),
        (state("home"), "gps", "mobile_app", (1950, "present"), None, ("companion", "present")),
        (state("home"), "router", "mobile_app", None, None, None),
        (state("home", tracking_type="position"), "router", "fixture", None, None, None),
        (state("home"), "router", "fritz", None, None, None),
        (state("home", last_time_reachable=1901), "router", "fritz", None, None, ("router", "present")),
        (state("not_home"), "router", "fritz", None, (1000, 1950), ("router", "away")),
        (state("not_home"), "router", "fritz", None, (1800, 1950), None),
        (state("not_home"), "router", "fritz", None, (100, 1100), None),
        (state("off", observation_time=1950), "router", "fixture", None, None, None),
        (
            state("off", observation_time=1950, disconnected_since=1960),
            "router",
            "fixture",
            None,
            None,
            None,
        ),
        (
            state("off", observation_time=1950, disconnected_since=1900),
            "router",
            "fixture",
            None,
            None,
            None,
        ),
        (
            state("off", observation_time=1950, disconnected_since=1000),
            "router",
            "fixture",
            None,
            None,
            ("router", "away"),
        ),
        (state("home", observation_time=1950), "router", "fixture", None, None, ("router", "present")),
        (state("on", observation_time=1600), "router", "fixture", None, None, None),
    ],
)
def test_measurement_contract(s, r, p, motion, scan, expected):
    from custom_components.jarvis_local.presence_sources import measurement

    value, _ = measurement(s, r, p, 2000, 100, motion, scan)
    assert ((value.kind, value.direction) if value else None) == expected


def test_location_signature():
    from custom_components.jarvis_local.presence_sources import signature

    assert signature(None) is None
    assert signature(state("home", in_zones=["zone.home"])) == ("zones", ("zone.home",), "home")
    assert signature(state("not_home")) == ("location", "not_home")
    assert signature(state("home", latitude=999, longitude=9)) == ("location", "home")


@pytest.mark.asyncio
async def test_optional_native_entities_follow_changes(installed):
    hass, entry, owner = installed
    rt = await enable(hass, entry)
    reg = er.async_get(hass)
    names = {}
    for domain, keys in [
        (
            "sensor",
            ("presence", "rest", "last_presence", "presence_reason", "confirmed_count", "expected_count"),
        ),
        ("binary_sensor", ("sleeping", "quiet")),
    ]:
        for key in keys:
            name = reg.async_get_entity_id(domain, "jarvis_local", entry.entry_id + "_" + key)
            assert name and reg.async_get(name).disabled_by
            names[key] = name
            reg.async_update_entity(name, disabled_by=None)
    await hass.config_entries.async_reload(entry.entry_id)
    rt = entry.runtime_data
    await hass.async_block_till_done()

    def value(key):
        return hass.states.get(names[key]).state

    assert value("last_presence") == "unknown" and value("confirmed_count") == "unknown"
    h = create(hass, "input_boolean", "rest", "Sleep", value="on")
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [h])
    await grant(rt, owner.id, [h], "role", role="sleep")
    assert value("rest") == "asleep" and value("sleeping") == "unknown"
    now = time()
    await rt.presence.set_override({"state": "present", "since": now, "until": now + 300})
    assert value("presence") == "present" and value("presence_reason") == "manual"
    assert value("sleeping") == "on" and value("quiet") == "on"
    assert value("confirmed_count") == value("expected_count") == "1"
    assert datetime.fromisoformat(value("last_presence")).timestamp() == int(now)
    hass.states.async_set(h, "off")
    await hass.async_block_till_done()
    assert value("rest") == "awake" and value("sleeping") == value("quiet") == "off"
    await rt.presence.set_override({"state": "away", "since": now, "until": now + 300})
    hass.states.async_set(h, "on")
    await hass.async_block_till_done()
    assert value("quiet") == value("sleeping") == "off" and value("confirmed_count") == "0"
    await rt.presence.set_override({})
    hass.states.async_set(h, "unavailable")
    local = datetime.now().astimezone()
    from zoneinfo import ZoneInfo

    clock = local.astimezone(ZoneInfo(hass.config.time_zone)).strftime("%H:%M")
    rt.settings.update(quiet_start=clock, quiet_end="12:01" if clock != "12:01" else "12:02")
    rt.presence.update()
    assert value("quiet") == "on" and value("sleeping") == "unknown"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "change", [{"user_id": "different-user"}, {"device_trackers": []}, {"device_trackers": None}]
)
async def test_person_assignment_withdrawal_purges_historical_conclusion(installed, change):
    hass, entry, owner = installed
    rt = await enable(hass, entry)
    stamp = datetime.now(timezone.utc).isoformat()
    tracker = create(
        hass, "device_tracker", "dedicated", "GPS", value="home", attrs={"gps_timestamp": stamp}
    )
    attrs = {"source": tracker, "device_trackers": [tracker], "user_id": owner.id}
    person = create(
        hass, "person", "local_profile", "Profile", value="home", attrs=attrs, platform="person"
    )
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [tracker])
    await grant(rt, owner.id, [person])
    await grant(rt, owner.id, [person], "role", role="gps")
    await rt.presence.flush()
    assert rt.presence.state == "present" and rt.db.presence_log["source_id"] == person
    hass.states.async_set(person, "home", {**attrs, **change})
    await hass.async_block_till_done()
    await rt.presence.flush()
    assert rt.presence.state == "unknown" and tracker not in rt.presence.ids
    assert rt.presence.last is None and not rt.db.presence_log


@pytest.mark.asyncio
async def test_arrival_requires_new_observation_and_writer_retries(installed, monkeypatch):
    hass, entry, owner = installed
    rt = await enable(hass, entry)
    now = time()
    attrs = {"gps_timestamp": now - 60}
    source = create(hass, "device_tracker", "arriving", "GPS", value="not_home", attrs=attrs)
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [source])
    await grant(rt, owner.id, [source], "role", role="gps")
    events = []
    monkeypatch.setattr(rt.scheduler, "arrive", lambda: events.append(1))
    original = rt.db.commit

    async def disk_error(**kwargs):
        raise OSError("Temporary write failure")

    monkeypatch.setattr(rt.db, "commit", disk_error)
    hass.states.async_set(source, "home", attrs)
    await hass.async_block_till_done()
    assert rt.presence.state == "present" and events == [1]
    assert rt.last_error == "disk" and not rt.db.presence_log and rt.presence.write_timer
    monkeypatch.setattr(rt.db, "commit", original)
    await rt.presence.flush()
    assert rt.db.presence_log["last_confirmed"] == now - 60
    hass.states.async_set(source, "home", {"gps_timestamp": now})
    await hass.async_block_till_done()
    assert rt.presence.last == now and events == [1]
    await hass.config_entries.async_reload(entry.entry_id)
    assert entry.runtime_data.db.presence_log["last_confirmed"] == now
