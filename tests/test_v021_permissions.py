"""Authenticated analysis, explicit opt-in and time series from Home Assistant's Recorder."""

from datetime import UTC, datetime, timedelta
from unittest.mock import patch

import pytest
from homeassistant.auth.const import GROUP_ID_USER
from homeassistant.core import Context
from homeassistant.helpers import entity_registry as er
from homeassistant.util.dt import get_default_time_zone
from test_household import create, grant
from test_v021_sources import dialogue, edit, start

from custom_components.friday_local import equipment, habits
from custom_components.friday_local.access import identify
from custom_components.friday_local.model import Rejected


@pytest.mark.parametrize("installed", ["recorder"], indirect=True)
async def test_homecoming_person_and_tracker(installed):
    h, entry, user = installed
    rt = entry.runtime_data
    db = await start(h)
    zone = get_default_time_zone()
    today = datetime.now(zone)
    with patch.object(er, "utcnow", return_value=datetime.now(UTC) - timedelta(days=40)):
        reg = er.async_get(h)
        person = reg.async_get_or_create("person", "person", "self", original_name="Einwohner").entity_id
        tracker = reg.async_get_or_create(
            "device_tracker", "mqtt", "rover", original_name="Schlüssel"
        ).entity_id
    attrs = {"user_id": user.id, "device_trackers": [tracker]}
    for n in range(28, 0, -1):
        instant = (
            (today - timedelta(days=n)).replace(hour=18, minute=15, second=0, microsecond=0).timestamp()
        )
        # Person and GPS events refer to the same trip. Only GPS carries an observation time.
        for value, stamp in (("not_home", instant - 4000), ("home", instant)):
            h.states.async_set(person, value, attrs, timestamp=stamp)
            h.states.async_set(
                tracker, value, {"source_type": "gps", "gps_timestamp": stamp}, timestamp=stamp
            )
    h.states.async_set(person, "home", attrs, force_update=True)
    h.states.async_set(tracker, "home", force_update=True)
    await db.async_block_till_done()
    await rt.catalog.rebuild()
    await grant(rt, user.id, [person], "read_only")
    await grant(rt, user.id, [tracker], "read_only")
    actor = await identify(rt, Context(user_id=user.id), None, None)
    person_row, tracker_row = map(rt.catalog.live, [person, tracker])
    await edit(
        rt,
        user,
        "analysis",
        {"policy": ["personal"], "personal": ["personal"], "excluded": [], "keep_legacy": False},
    )
    assert habits.person_authorized(rt, actor, person_row)
    assert habits.person_authorized(rt, actor, tracker_row)
    ask = dialogue(installed)
    line = await ask("Wann komme ich normalerweise werktags nach Hause?")
    assert "18:15" in line and "Einwohner" in line, line
    await ask("Nein")
    data = await habits.estimate(rt, actor, tracker_row, "arrival", "weekday", False, False)
    assert data["median"] == 1095 and data["samples"] >= 10
    h.states.async_set("person.other", "home", dict(user_id="other", device_trackers=[tracker]))
    assert not habits.person_authorized(rt, actor, person_row)
    assert not habits.person_authorized(rt, actor, tracker_row)
    with pytest.raises(Rejected, match="denied"):
        habits.authority(rt, actor, person_row, "arrival")
    h.states.async_remove("person.other")
    h.states.async_set(person, "unknown", attrs)
    assert not habits.person_authorized(rt, actor, person_row)
    h.states.async_set(person, "home", dict(attrs, user_id="other"))
    assert not habits.person_authorized(rt, actor, person_row)
    assert not habits.person_authorized(rt, actor, tracker_row)
    assert not rt.provider.calls


async def test_invalid_scopes_and_nonadmin(installed):
    hass, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(everyday=True, adopt_existing=True)
    other = await hass.auth.async_create_user("Local One", group_ids=[GROUP_ID_USER])
    base = {"personal": [], "excluded": [], "keep_legacy": False}
    for values in (
        {"other": []},
        {"keep_legacy": 1},
        {"personal": ["all"]},
        {"excluded": "bad"},
        {"excluded": ["yesterday"]},
        {"personal": ["personal"]},
    ):
        with pytest.raises(Rejected):
            await edit(rt, user, "analysis", {**base, **values})
    with pytest.raises(Rejected):
        await edit(rt, other, "analysis", {**base, "policy": ["devices"]})
    await edit(rt, user, "analysis", {**base, "policy": ["devices"]})
    await edit(rt, other, "analysis", {**base, "personal": ["devices"]})
    assert not habits.scopes(rt, user.id) and habits.scopes(rt, other.id) == {"devices"}
    actor = await identify(rt, Context(user_id=other.id), None, None)
    with pytest.raises(Rejected, match="conflict"):
        await habits.configure(rt, actor, base, "stale")
    await edit(rt, user, "analysis", {**base, "policy": []})
    assert not habits.scopes(rt, other.id)
    assert not rt.provider.calls


async def test_source_disambiguation_no_history_or_control(installed):
    h, entry, user = installed
    rt = entry.runtime_data
    ids = [
        create(h, "light", "zone_" + str(i), label, room)
        for i, (label, room) in enumerate([("Bogen", "Flur"), ("Linde", "Saal")])
    ]
    await rt.catalog.rebuild()
    await grant(rt, user.id, ids)
    await edit(
        rt,
        user,
        "analysis",
        {"policy": ["devices"], "personal": ["devices"], "excluded": [], "keep_legacy": False},
    )
    ask = dialogue(installed)
    line = await ask("Wann geht normalerweise das Licht werktags an?")
    assert "Bogen" in line and "Linde" in line, line
    line = await ask("Licht")
    assert "Bogen" in line and "Linde" in line, line
    line = await ask("Saal")
    assert "Verlaufsdatenbank" in line, line
    await ask("Wann geht üblicherweise das Flurlicht werktags an?")
    assert not rt.provider.calls and all(h.states.get(e).state == "off" for e in ids)
    with pytest.raises(Rejected):
        habits.operation("wann kommt er nach hause")
    assert habits.operation("sonst nichts") == ""
    assert equipment.activity("media_player", "idle") == "off"
    assert equipment.activity("media_player", "playing") == "on"
    assert equipment.activity("media_player", "buffering") == "unknown"
    assert equipment.activity("cover", "open") == "unknown"
    assert equipment.activity("person", "away") == "unknown"
    assert equipment.activity("device_tracker", "home") == "home"
