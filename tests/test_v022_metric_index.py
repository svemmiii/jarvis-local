"""X04, X05, X10, X22. Search cost and authorization are independent."""

from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from homeassistant.core import Context
from homeassistant.helpers import entity_registry as er
from test_household import create, grant, say
from test_v021_homes import converse

from custom_components.friday_local import access, router
from custom_components.friday_local.conversation import FridayAgent
from custom_components.friday_local.model import Grant, Rejected

ROOM = "Musikzimmer"
METRICS = (
    ("carbon_dioxide", "CO₂", "ppm", "834"),
    ("temperature", "Temperatur", "°C", "22"),
    ("humidity", "Luftfeuchte", "%", "57"),
)


async def home(installed, *, noise=70, trace=True):
    hass, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(everyday=True, wide_read=True, diagnostic_trace=trace, language="auto")
    sensors = {
        kind: create(hass, "sensor", f"indoor_{kind}", name, ROOM, kind, unit, value)
        for kind, name, unit, value in METRICS
    }
    for i in range(noise):
        create(hass, "sensor", f"plug_{i}", f"Verbraucher {i}", ROOM, "power", "W", "8991")
    await hass.async_block_till_done()
    await rt.catalog.rebuild()
    assert len(rt.automatic) == noise + 3
    return rt, sensors


@pytest.mark.parametrize("trace", [True, False])
@pytest.mark.parametrize("noise", [10, 131])
@pytest.mark.parametrize(
    ("line", "kind", "value"),
    [
        ("Wie ist der CO₂-Wert im Musikzimmer?", "carbon_dioxide", "834"),
        ("Wie hoch ist die Luftfeuchtigkeit im Musikzimmer?", "humidity", "57"),
        ("Wie hoch ist die Temperatur im Musikzimmer?", "temperature", "22"),
    ],
)
async def test_one_role_no_unrelated_permission_walk(
    installed, monkeypatch, trace, noise, line, kind, value
):
    h, entry, user = installed
    rt, sensors = await home(installed, noise=noise, trace=trace)
    checks = Mock(wraps=access.permitted)
    monkeypatch.setattr(access, "permitted", checks)
    monkeypatch.setattr(router, "permitted", checks)
    out, _ = await say(h, entry, user.id, line, "room")
    assert value in out and "8991" not in out, out
    reads = {call.args[2].entity_id for call in checks.call_args_list}
    assert reads == {sensors[kind]}
    assert any(call.kwargs.get("fresh") for call in checks.call_args_list)
    assert not rt.provider.calls and not rt.planner.tasks
    if trace:
        assert rt.traces[-1][1]["target_index"] == "metric"


@pytest.mark.parametrize(
    ("line", "value"),
    [
        ("How warm is it in the Musikzimmer?", "22"),
        ("How high is the humidity in the Musikzimmer?", "57"),
        ("How high is the CO2 level in the Musikzimmer?", "834"),
    ],
)
async def test_english_metric(installed, line, value):
    h, entry, user = installed
    rt, _ = await home(installed)
    out = await converse(h, entry, user, "en", line, "english")
    assert value in out and "8991" not in out, out
    assert not rt.provider.calls


@pytest.mark.parametrize("kind", ["temperature", "humidity", "carbon_dioxide"])
async def test_index_matches_full_selection(installed, monkeypatch, kind):
    h, entry, user = installed
    rt, sensors = await home(installed)
    other = create(h, "sensor", "unbound", "Nebenwert", ROOM, unit="ppm", value="945")
    odd = create(h, "sensor", "odd", "Zusatz", ROOM, kind="enum")
    thermo = create(h, "climate", "control", "Regler", ROOM)
    await h.async_block_till_done()
    await rt.catalog.rebuild(incremental=True)
    full = {
        key
        for key, item in rt.catalog.items.items()
        if (item.domain in {"sensor", "binary_sensor"} and item.kind in {kind, "enum", ""})
        or (item.domain == "climate" and kind == "temperature")
    }
    choices = set(rt.catalog.measurement_candidates(kind, 500))
    assert choices == full and {other, odd, sensors[kind]} <= choices
    assert (thermo in choices) == (kind == "temperature")
    assert rt.catalog.measurement_candidates(kind, len(choices)) is None
    line = {
        "temperature": "Wie warm ist es im Musikzimmer?",
        "humidity": "Wie ist die Luftfeuchtigkeit im Musikzimmer?",
        "carbon_dioxide": "Wie hoch ist der CO₂-Wert im Musikzimmer?",
    }[kind]
    first, _ = await say(h, entry, user.id, line, "narrowed")
    monkeypatch.setattr(rt.catalog, "measurement_candidates", lambda *_: None)
    second, _ = await say(h, entry, user.id, line, "complete")
    assert first == second, (first, second)


@pytest.mark.parametrize("change", ["update", "unavailable", "block", "disabled", "remove", "room", "type"])
async def test_live_read_and_invalidation(installed, change):
    h, entry, user = installed
    rt, sensors = await home(installed)
    eid = sensors["carbon_dioxide"]
    line = "Wie hoch ist der CO₂-Wert im Musikzimmer?"
    assert "834" in (await say(h, entry, user.id, line, "old"))[0]
    reg = er.async_get(h)
    if change == "block":
        await grant(rt, user.id, [eid], "block")
    elif change == "disabled":
        reg.async_update_entity(eid, disabled_by=er.RegistryEntryDisabler.USER)
    elif change == "remove":
        reg.async_remove(eid)
    elif change == "type":
        reg.async_update_entity(eid, device_class="power")
    elif change == "room":
        from homeassistant.helpers import area_registry as ar

        room = ar.async_get(h).async_get_or_create("Werkraum")
        reg.async_update_entity(eid, area_id=room.id)
    else:
        h.states.async_set(
            eid, "882" if change == "update" else "unavailable", h.states.get(eid).attributes
        )
    await h.async_block_till_done()
    await rt.catalog.rebuild(incremental=True)
    out, _ = await say(h, entry, user.id, line, "renewed")
    assert "834" not in out and "8991" not in out, out
    assert ("882" in out) == (change == "update"), out
    if change == "room":
        assert "834" in (await say(h, entry, user.id, line.replace("Musikzimmer", "Werkraum"), "moved"))[0]
    assert not rt.provider.calls


@pytest.mark.parametrize("explicit", ["id", "name"])
async def test_explicit_block_does_not_redirect_to_another_sensor(installed, explicit):
    h, entry, user = installed
    rt, _ = await home(installed)
    eid = create(h, "sensor", "cabinet_air", "Glasvitrine", ROOM, "carbon_dioxide", "ppm", "1999")
    await rt.catalog.rebuild()
    await grant(rt, user.id, [eid], "block")
    label = eid if explicit == "id" else "Glasvitrine"
    out, _ = await say(h, entry, user.id, f"Wie hoch ist der CO2-Wert von {label}?", "protected")
    assert not any(n in out for n in ("834", "1999", "8991")), out
    assert not rt.provider.calls and not rt.planner.tasks


@pytest.mark.parametrize("unit", ["ppm", None])
async def test_untyped_manually_classified_source(installed, unit):
    h, entry, user = installed
    rt, _ = await home(installed)
    eid = create(h, "sensor", "separate", "Luftmesser", "Leseecke", unit=unit, value="1356")
    await h.async_block_till_done()
    await rt.catalog.rebuild(incremental=True)
    await grant(rt, user.id, [eid])
    await grant(rt, user.id, [eid], "role", role="carbon_dioxide")
    h.states.async_set(eid, "1356", {"unit_of_measurement": "ppm"})
    out, _ = await say(h, entry, user.id, "Wie ist der CO₂-Wert in der Leseecke?", "untagged")
    assert "1356" in out and "834" not in out, out
    assert not rt.provider.calls


@pytest.mark.parametrize("change", ["add", "rename", "remove", "class", "replace"])
async def test_inflight_metadata_snapshot(installed, change):
    h, entry, user = installed
    rt, sensors = await home(installed)
    index = rt.catalog
    original = sensors["temperature"]
    reg = er.async_get(h)
    snapshot = index.measurement_candidates("temperature", 1000)
    assert snapshot is not None
    current = original
    if change == "add":
        current = create(h, "sensor", "air_two", "Raumluft", "Balkon", "temperature", "°C", "15")
    elif change == "rename":
        current = "sensor.indoor_renamed"
        reg.async_update_entity(original, new_entity_id=current)
    elif change == "remove":
        reg.async_remove(original)
    elif change == "class":
        reg.async_update_entity(original, device_class="humidity")
    elif change == "replace":
        reg.async_remove(original)
        current = create(h, "sensor", "new_sensor", "Temperatur", ROOM, "temperature", "°C", "19")
    await h.async_block_till_done()
    await index.rebuild(incremental=True)
    assert set(snapshot) == {original}
    keys = set(index.measurement_candidates("temperature", 1000) or ())
    assert keys == (
        {current, original} if change == "add" else set() if change in {"remove", "class"} else {current}
    )
    if change == "class":
        assert original in set(index.measurement_candidates("humidity", 1000))
    await index.rebuild()
    assert keys == set(index.measurement_candidates("temperature", 1000) or ())


@pytest.mark.parametrize("flag", ["_dirty", "_full", "_building", "over_limit", "closed"])
async def test_pending_reclassification_has_no_shortcut(installed, monkeypatch, flag):
    rt, sensors = await home(installed)
    c = rt.catalog
    assert c.measurement_candidates("air_quality", 500) is None
    assert c.measurement_candidates("carbon_dioxide", 500) is not None
    monkeypatch.setattr(c, flag, {sensors["temperature"]} if flag == "_dirty" else True)
    assert c.measurement_candidates("carbon_dioxide", 500) is None


@pytest.mark.parametrize("change", ["catalog", "policy", "grants"])
async def test_change_during_authorization_fails_closed(installed, monkeypatch, change):
    h, entry, user = installed
    rt, _ = await home(installed)
    actor = await access.identify(rt, Context(user_id=user.id), None, None)
    original = router.search_items

    async def interrupted(rows):
        async for eid in original(rows):
            yield eid
        if change == "catalog":
            rt.catalog.changed()
        elif change == "policy":
            rt.rights_revision += 1
        else:
            rt.db.grants = rt.db.grants.copy()

    monkeypatch.setattr(router, "search_items", interrupted)
    s = "wie hoch ist der co2 wert im musikzimmer"
    with pytest.raises(Rejected, match="targets_changed"):
        await router.scoped_items(rt, actor, s, s, narrow=True)


@pytest.mark.parametrize(
    "case", ["sensors", "enabled", "blocked", "read_only", "stale", "removed", "manual"]
)
async def test_control_feature_does_not_enumerate_read_grants(installed, case):
    h, entry, user = installed
    rt, _ = await home(installed)
    if case != "sensors":
        eid = create(h, "light", "sky", "Sternenhimmel", ROOM)
        await rt.catalog.rebuild()
        item = rt.catalog.items[eid]
        auto = Grant(item.identity, 2, purpose="lighting")
        rt.automatic[eid] = auto
        if case in {"blocked", "read_only", "stale"}:
            rt.db.grants[eid] = {
                "blocked": Grant(item.identity),
                "read_only": Grant(item.identity, 1),
                "stale": replace(auto, identity="obsolete"),
            }[case]
        if case == "manual":
            rt.automatic.pop(eid)
            rt.db.grants[eid] = auto
        if case == "removed":
            er.async_get(h).async_remove(eid)
            await h.async_block_till_done()
            await rt.catalog.rebuild(incremental=True)

    class NoScan(dict):
        def __iter__(self):
            raise AssertionError("all sensor grants iterated")

        def keys(self):
            raise AssertionError("all sensor keys requested")

        def items(self):
            raise AssertionError("all sensor grants requested")

    proxy = SimpleNamespace(catalog=rt.catalog, db=rt.db, automatic=NoScan(rt.automatic))
    agent = FridayAgent(SimpleNamespace(runtime_data=proxy, entry_id=entry.entry_id, title="Test"))
    assert bool(agent.supported_features) == (case in {"enabled", "manual"})
