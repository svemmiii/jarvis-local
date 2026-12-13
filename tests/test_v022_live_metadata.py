"""X01/X10/X22. Only an unchanged immutable description may be reused."""

import asyncio
from dataclasses import astuple, fields, replace

import pytest
from homeassistant.auth.permissions.const import POLICY_CONTROL
from homeassistant.components.homeassistant.exposed_entities import async_expose_entity
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import floor_registry as fr
from homeassistant.helpers import label_registry as lr
from test_household import create, grant
from test_v014 import lamp

from custom_components.friday_local.access import permitted


async def test_all_fields_participate_in_reuse(installed, monkeypatch):
    rt, eid, _, _ = await lamp(installed)
    cat = rt.catalog
    saved = cat.items[eid]
    assert cat.live(eid) is saved
    # Deliberately perturb each field of the *indexed* copy only. This includes
    # the exposure flag, which normal Item equality does not compare.
    for field in fields(saved):
        before = getattr(saved, field.name)
        if isinstance(before, bool):
            other = not before
        elif isinstance(before, tuple):
            other = (*before, "Neue Angabe")
        else:
            other = before + "-changed"
        stale = replace(saved, **{field.name: other})
        monkeypatch.setitem(cat.items, eid, stale)
        now = cat.live(eid)
        assert now is not stale and astuple(now) == astuple(saved), field.name
    monkeypatch.setitem(cat.items, eid, saved)
    assert cat.live(eid) is saved


@pytest.mark.parametrize("change", ["device", "area", "floor", "disabled", "label", "alias"])
async def test_live_registry_before_listener(installed, change):
    h, entry, owner = installed
    rt = entry.runtime_data
    device = dr.async_get(h).async_get_or_create(
        config_entry_id=entry.entry_id, identifiers={("fixture", "workshop")}, name="Decke"
    )
    eid = create(h, "light", "spot", "Spotlicht", "Werkraum")
    areas = ar.async_get(h)
    area = areas.async_get_area_by_name("Werkraum")
    floor = fr.async_get(h).async_create("Dachgeschoss")
    labels = lr.async_get(h)
    common = labels.async_create(name="Lesebereich")
    extra = labels.async_create(name="Nordseite")
    areas.async_update(area.id, floor_id=floor.floor_id, labels={common.label_id})
    dr.async_get(h).async_update_device(device.id, labels={common.label_id, extra.label_id})
    reg = er.async_get(h)
    reg.async_update_entity(eid, device_id=device.id, labels={common.label_id})
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [eid], "control")
    saved = rt.catalog.items[eid]
    assert saved.labels == ("Lesebereich", "Nordseite")
    assert rt.catalog.live(eid) is saved
    assert permitted(rt, rt.presence.owner, saved, 2, fresh=True)
    if change == "device":
        dr.async_get(h).async_update_device(device.id, name_by_user="Suedseite")
    elif change == "area":
        areas.async_update(area.id, aliases={"Ecke"})
    elif change == "floor":
        fr.async_get(h).async_update(floor.floor_id, name="Obergeschoss")
    elif change == "disabled":
        reg.async_update_entity(eid, disabled_by=er.RegistryEntryDisabler.USER)
    elif change == "label":
        labels.async_update(extra.label_id, name="Hauptschalter")
    else:
        reg.async_update_entity(eid, aliases={"Alarm"})
    # No await or manual rebuild between change and security check.
    assert rt.catalog.items[eid] is saved and rt.catalog.live(eid) is not saved
    assert not permitted(rt, rt.presence.owner, saved, 2, fresh=True)
    if change in {"label", "alias"}:
        assert rt.catalog.live(eid).restricted


async def test_ignore_no_exposure_changes(installed):
    hass, _, _ = installed
    rt, eid, _, _ = await lamp(installed)
    old = rt.catalog.items[eid]
    assert rt.catalog.live(eid) is old
    async_expose_entity(hass, "conversation", eid, not old.exposed)
    new = rt.catalog.live(eid)
    assert old == new and new is not old and new.exposed != old.exposed
    await rt.catalog.rebuild()
    assert rt.catalog.items[eid].exposed == new.exposed


async def test_same_metadata_never_reuses_permissions(installed, monkeypatch):
    _, _, owner = installed
    rt, eid, log, ask = await lamp(installed)
    item = rt.catalog.items[eid]
    actor = rt.presence.owner
    assert permitted(rt, actor, item, 2, fresh=True)
    cls = type(owner.permissions)
    original = cls.check_entity
    rt.hardware_slots = asyncio.Semaphore(1)
    async with rt.hardware_slots:
        pending = asyncio.create_task(ask("Schalte das Fensterlicht ein"))
        async with asyncio.timeout(3):
            while not rt.hardware_slots._waiters and not pending.done():
                await asyncio.sleep(0.005)
        assert not pending.done()
        monkeypatch.setattr(
            cls,
            "check_entity",
            lambda p, k, rule: False if k == eid and rule == POLICY_CONTROL else original(p, k, rule),
        )
        assert rt.catalog.live(eid) is item
        assert permitted(rt, actor, item, 1, fresh=True)
        assert not permitted(rt, actor, item, 2, fresh=True)
    await pending
    assert not log and not rt.planner.tasks and not rt.provider.calls
