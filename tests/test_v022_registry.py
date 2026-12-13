"""X10/X22. Reuse classification work only. Registry, grants, state and expiry stay live."""

from unittest.mock import patch

import pytest
from homeassistant.components.homeassistant.exposed_entities import async_expose_entity
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import label_registry as lr
from test_household import create, grant

from custom_components.friday_local import catalog
from custom_components.friday_local.access import permitted


async def test_classification_reuse_and_sync_change(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data
    lamp = create(hass, "light", "amber", "Bogenlicht", "Werkraum")
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [lamp], "control")
    await hass.async_block_till_done()
    original = rt.catalog.items[lamp]
    rt.catalog.changed()
    with patch.object(catalog, "sensitive_name", wraps=catalog.sensitive_name) as classify:
        for _ in range(50):
            assert permitted(rt, rt.presence.owner, original, 2, fresh=True)
        assert classify.call_count == 1
        # The registry has changed before the scheduled registry event can clear anything.
        registry = er.async_get(hass)
        registry.async_update_entity(lamp, aliases={"Alarm"})
        assert not permitted(rt, rt.presence.owner, original, 2, fresh=True)
        assert rt.catalog.live(lamp).restricted
        registry.async_update_entity(lamp, aliases={"Leselicht"})
        assert not rt.catalog.live(lamp).restricted
        assert not permitted(rt, rt.presence.owner, original, 2, fresh=True)
        registry.async_update_entity(lamp, name="Garagentor")
        assert rt.catalog.live(lamp).restricted
        assert classify.call_count == 4


async def test_labels_and_exposure_always_live(installed):
    h, entry, owner = installed
    rt = entry.runtime_data
    eid = create(h, "light", "lightboat", "Blaulicht", "Nische")
    await rt.catalog.rebuild()
    original = rt.catalog.live(eid)
    assert not original.restricted
    async_expose_entity(h, "conversation", eid, True)
    assert rt.catalog.live(eid).exposed
    async_expose_entity(h, "conversation", eid, False)
    assert not rt.catalog.live(eid).exposed
    labels = lr.async_get(h)
    sensitive = labels.async_create(name="Hauptschalter")
    areas = ar.async_get(h)
    area = areas.async_get_area_by_name("Nische")
    areas.async_update(area.id, labels={sensitive.label_id})
    assert rt.catalog.live(eid).restricted
    labels.async_update(sensitive.label_id, name="Nordlicht")
    assert not rt.catalog.live(eid).restricted
    assert rt.catalog.live(eid).labels == ("Nordlicht",)
    registry = er.async_get(h)
    registry.async_remove(eid)
    assert rt.catalog.live(eid) is None
    h.states.async_remove(eid)
    again = registry.async_get_or_create(
        "light", "fixture", "replacement", suggested_object_id="lightboat", original_name="Blaulicht"
    ).entity_id
    registry.async_update_entity(again, area_id=area.id)
    assert again == eid and rt.catalog.live(eid).identity != original.identity


async def test_repeated_lookup_can_never_cache_permission(installed):
    h, entry, user = installed
    rt = entry.runtime_data
    eid = create(h, "input_boolean", "rest_source", "Status")
    rt.settings.update(presence_enabled=True)
    await rt.catalog.rebuild()
    await grant(rt, user.id, [eid])
    await grant(rt, user.id, [eid], "role", role="sleep")
    for n in range(20):
        h.states.async_set(eid, "on" if n % 2 else "off")
        assert rt.presence.rest == ("asleep" if n % 2 else "awake")
    rt.settings["blocked_entities"] = [eid]
    h.states.async_set(eid, "off")
    assert rt.presence.rest == "unknown" and not rt.presence.readable(eid)
    rt.settings["blocked_entities"] = []
    rt.presence.bind()
    assert rt.presence.rest == "awake"
    await grant(rt, user.id, [eid], "block")
    assert not rt.presence.readable(eid)
    assert not rt.presence.ids and not rt.presence.deadline


async def test_risk_names_are_bounded_and_entry_local(installed):
    h, entry, _ = installed
    rt = entry.runtime_data
    ids = [create(h, "light", f"star_{i}", f"Lampe {i}") for i in range(128)]
    await rt.catalog.rebuild()
    for eid in ids:
        assert rt.catalog.live(eid) == rt.catalog.items[eid]
    assert rt.catalog._name_risk.cache_info().currsize == 64
    rt.catalog.changed()
    assert not rt.catalog._name_risk.cache_info().currsize
    rt.catalog.live(ids[0])
    assert await h.config_entries.async_reload(entry.entry_id)
    assert rt.closed and not rt.catalog._name_risk.cache_info().currsize
    assert entry.runtime_data.catalog._name_risk is not rt.catalog._name_risk


async def test_one_expiry_wakeup_per_burst(installed):
    hass, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(presence_enabled=True)
    key = create(hass, "input_boolean", "rest_source", "Ruhe")
    await rt.catalog.rebuild()
    await grant(rt, user.id, [key])
    await grant(rt, user.id, [key], "role", role="sleep")
    await hass.async_block_till_done()
    p = rt.presence
    first = p.deadline
    assert first and not first.cancelled()
    for n in range(200):
        hass.states.async_set(key, "off" if n % 2 else "on", {"n": n})
        assert p.rest == ("awake" if n % 2 else "asleep")
    assert p.deadline is first and not first.cancelled()
    hass.states.async_set(key, "unavailable")
    assert first.cancelled() and p.deadline is None and p.rest == "unknown"


@pytest.mark.parametrize("advance", [0.002, 0.2, 0.95, 30])
async def test_earlier_expiry_is_never_delayed(installed, advance):
    h, entry, user = installed
    rt = entry.runtime_data
    p = rt.presence
    with patch.object(h.loop, "time", return_value=h.loop.time()):
        p._arm_expiry(70)
        first = p.deadline
        p._arm_expiry(70 - advance)
    immediate = p.deadline
    assert first.cancelled() and immediate.when() < first.when()
    p._arm_expiry(90)
    assert immediate.cancelled()
    later = p.deadline
    p._arm_expiry(None)
    assert later.cancelled() and p.deadline is None


async def test_retained_wakeup_checks_expiry_and_rearms(installed):
    from time import time

    h, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(presence_enabled=True)
    eid = create(h, "input_boolean", "rest_pulse", "Ruhephase", value="on")
    await rt.catalog.rebuild()
    await grant(rt, user.id, [eid])
    await grant(rt, user.id, [eid], "role", role="sleep")
    p = rt.presence
    assert p.rest == "asleep"
    now = time()
    p.deadline.cancel()
    p._expire()
    assert p.deadline is not None and not p.deadline.cancelled() and p.rest == "asleep"
    expires = h.states.get(eid).last_reported.timestamp() + rt.db.grants[eid].fresh_minutes * 60
    assert expires > now
    p.deadline.cancel()
    with patch("custom_components.friday_local.presence.time", return_value=expires):
        p._expire()
    assert not p.deadline and p.rest == "unknown"
