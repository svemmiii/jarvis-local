"""Regression cases for grant snapshots, revocation and HA policy intersections."""

import asyncio
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from custom_components.friday_local import admin
from custom_components.friday_local.access import Actor, edited_grant, permitted
from custom_components.friday_local.catalog import sensitive_name
from custom_components.friday_local.model import Grant, Item, Rejected


def runtime(items):
    items = {i.entity_id: i for i in items}
    database = SimpleNamespace(grants={}, writing_grants=False, lock=asyncio.Lock())

    async def commit(*, grants):
        database.grants = grants

    database.commit = commit
    return SimpleNamespace(
        db=database,
        catalog=SimpleNamespace(items=items, live=items.get, over_limit=False, revision=1),
        rights_revision=0,
        plans={},
        closed=False,
        presence=SimpleNamespace(bind=lambda: None),
        changed=lambda: None,
        dialogs=SimpleNamespace(sessions={}),
    )


@pytest.mark.asyncio
async def test_bulk_grant_excludes_protected_and_future_entities():
    sensors = [Item(f"sensor.t{n}", str(n), "Air", kind="temperature") for n in range(1000)]
    private = Item("person.test", "person", "Person", restricted=True)
    rt = runtime([*sensors, private])
    plan = await admin.prepare(rt, "admin", "all", "read", [])
    assert (plan["total"], plan["changed"], plan["excluded"]) == (1001, 1000, 1)
    rt.catalog.items["sensor.later"] = replace(sensors[0], entity_id="sensor.later", identity="later")
    assert rt.db.grants == {}
    with pytest.raises(Rejected, match="conflict"):
        await admin.apply(rt, "someone_else", plan["token"])
    await admin.apply(rt, "admin", plan["token"])
    assert set(rt.db.grants) == {i.entity_id for i in sensors}
    assert {(g.level, g.shared) for g in rt.db.grants.values()} == {(1, 0)}
    with pytest.raises(Rejected, match="conflict"):
        await admin.apply(rt, "admin", plan["token"])


@pytest.mark.asyncio
async def test_assist_import_snapshot_rechecks():
    light = Item("light.a", "a", "A", exposed=True)
    b = replace(light, entity_id="light.b", identity="b", exposed=False)
    rt = runtime([light, b])
    with pytest.raises(Rejected, match="denied"):
        await admin.prepare(rt, "admin", "assist", "control", [])
    p = await admin.prepare(rt, "admin", "assist", "read", [])
    rt.catalog.items[light.entity_id] = replace(light, exposed=False)
    with pytest.raises(Rejected, match="conflict"):
        await admin.apply(rt, "admin", p["token"])
    assert not rt.db.grants


@pytest.mark.asyncio
async def test_single_grant_can_be_revoked_after_registry_removal():
    item = Item("light.a", "a", "A")
    rt = runtime([item])
    g = edited_grant(item, None, "control")
    rt.db.grants[item.entity_id] = edited_grant(item, g, "share_control")
    rt.catalog.items.clear()
    plan = await admin.prepare(rt, "admin", "revoke_all", "revoke", [])
    await admin.apply(rt, "admin", plan["token"])
    assert not rt.db.grants


def test_only_harmless_allowed_and_dependent_rights_revoked():
    item = Item("light.a", "a", "A")
    g = edited_grant(item, None, "control")
    shared = edited_grant(item, g, "share_control")
    assert (shared.level, shared.shared) == (2, 2)
    assert edited_grant(item, shared, "read_only") == Grant("a", 1, 1, rule="read_only")
    for blocked in (
        replace(item, excluded=True),
        replace(item, restricted=True),
        replace(item, entity_id="lock.test"),
        replace(item, platform="group"),
    ):
        with pytest.raises(Rejected, match="denied"):
            edited_grant(blocked, None, "control")
    with pytest.raises(Rejected, match="role_invalid"):
        edited_grant(item, g, "role", "gps")


def test_ha_policy_revocation_and_identity_replacement():
    item = Item("light.a", "A1", "Light A")
    rt = runtime([item])
    rt.db.grants[item.entity_id] = Grant("A1", 2, 1)
    user = SimpleNamespace(is_active=True, is_admin=False, permissions=Mock())
    user.permissions.check_entity.return_value = True
    owner = Actor("owner", (user,), True, False, None, "text")
    guest = Actor("sat", (user,), False, True, None, "voice")
    assert permitted(rt, owner, item, 2, fresh=True)
    assert permitted(rt, guest, item, 1) and not permitted(rt, guest, item, 2)
    user.permissions.check_entity.return_value = False
    assert not permitted(rt, owner, item, 1)
    user.permissions.check_entity.return_value = True
    rt.db.writing_grants = True
    assert not permitted(rt, owner, item, 1)
    rt.db.writing_grants = False
    rt.catalog.items[item.entity_id] = replace(item, identity="A2")
    assert not permitted(rt, owner, item, 1, fresh=True)


def test_fan_and_valve_have_different_protection():
    assert not sensitive_name("fan.bad ventilator")
    assert not sensitive_name("sensor.indoor temperature")
    assert sensitive_name("switch.bad magnetventil")
    assert sensitive_name("fan.medizinischer ventilator")
    assert sensitive_name("switch.indoor door lock")


@pytest.mark.asyncio
async def test_hiding_existing_entity_requires_new_individual_grant(installed):
    from homeassistant.helpers import entity_registry as er

    hass, entry, owner = installed
    rt = entry.runtime_data
    registry = er.async_get(hass)
    entity = registry.async_get_or_create(
        "sensor", "fixture", "example", original_name="Air", original_device_class="temperature"
    )
    await rt.catalog.rebuild()
    approved = await admin.prepare(rt, owner.id, "all", "read", [])
    await admin.apply(rt, owner.id, approved["token"])
    assert entity.entity_id in rt.db.grants
    registry.async_update_entity(entity.entity_id, hidden_by=er.RegistryEntryHider.USER)
    await rt.catalog.rebuild()
    hidden = rt.catalog.items[entity.entity_id]
    assert hidden.restricted and not hidden.bulk
    assert admin.describe(rt, hidden)["level"] == 0
    selected = await admin.prepare(rt, owner.id, "selected", "read", [entity.entity_id])
    await admin.apply(rt, owner.id, selected["token"])
    assert admin.describe(rt, hidden)["level"] == 1


async def test_policy_levels_roles_and_transitions():
    from custom_components.friday_local.access import candidates, require, valid_role

    lamp = Item("light.desk", "1", "Desk")
    sensor = Item("sensor.air", "2", "Air", kind="temperature")
    protected = replace(lamp, restricted=True)
    excluded = replace(lamp, excluded=True)
    read = edited_grant(lamp, None, "read")
    shared = edited_grant(lamp, read, "share_read")
    assert shared == Grant("1", 1, 1, rule="allow")
    assert edited_grant(lamp, shared, "unshare") == read
    assert edited_grant(excluded, shared, "revoke") is None
    for item, mode in (
        (protected, "share_read"),
        (excluded, "read"),
        (lamp, "share_control"),
        (lamp, "invalid"),
    ):
        with pytest.raises(Rejected, match="denied"):
            edited_grant(item, read, mode)
    assert valid_role(sensor, "") and valid_role(sensor, "temperature")
    assert not valid_role(sensor, "humidity")
    assert edited_grant(sensor, None, "read", "temperature", 1440).fresh_minutes == 1440
    for value in (True, 0, 1441):
        with pytest.raises(Rejected, match="role_invalid"):
            edited_grant(sensor, None, "read", "temperature", value)
    rt = runtime([lamp])
    actor = Actor(
        "owner", (SimpleNamespace(is_active=True, permissions=Mock()),), True, False, None, "text"
    )
    with pytest.raises(Rejected, match="denied"):
        require(rt, actor, lamp)
    rt.db.grants[lamp.entity_id] = read
    require(rt, actor, lamp)
    rt.catalog.over_limit = True
    with pytest.raises(Rejected, match="index_limit"):
        await candidates(rt, actor)


@pytest.mark.asyncio
async def test_plans_scope_limits_stale_idempotent_and_multi_selection():
    lamp = Item("light.desk", "a", "Desk")
    fan = Item("fan.desk", "b", "Desk fan")
    rt = runtime([lamp, fan])
    rt.catalog.over_limit = True
    with pytest.raises(Rejected, match="index_limit"):
        await admin.prepare(rt, "a", "selected", "read", [lamp.entity_id])
    rt.catalog.over_limit = False
    with pytest.raises(Rejected, match="denied"):
        await admin.prepare(rt, "a", "selected", "control", [fan.entity_id])
    plan = await admin.prepare(rt, "a", "selected", "control", [lamp.entity_id, fan.entity_id])
    assert (plan["changed"], plan["excluded"]) == (1, 1)
    rt.catalog.over_limit = True
    with pytest.raises(Rejected, match="conflict"):
        await admin.apply(rt, "a", plan["token"])
    rt.catalog.over_limit = False
    for phase in ("expire", "replace", "apply", "repeat"):
        plan = await admin.prepare(rt, "a", "selected", "read", [lamp.entity_id])
        if phase in ("expire", "replace"):
            if phase == "expire":
                rt.plans[plan["token"]].expires = 0
            else:
                rt.rights_revision += 1
            with pytest.raises(Rejected, match="conflict"):
                await admin.apply(rt, "a", plan["token"])
        else:
            assert plan["changed"] == (phase == "apply")
            previous = rt.rights_revision
            await admin.apply(rt, "a", plan["token"])
            assert rt.rights_revision == previous + (phase == "apply")
    for i in range(8):
        await admin.prepare(rt, str(i), "selected", "read", [])
    with pytest.raises(Rejected, match="busy"):
        await admin.prepare(rt, "extra", "selected", "read", [])
    rt.plans.clear()
    lights = [replace(lamp, entity_id=f"light.room_{i}") for i in range(66)]
    rt.catalog.items.update((x.entity_id, x) for x in lights)
    asyncio.get_running_loop().call_soon(setattr, rt, "rights_revision", rt.rights_revision + 1)
    with pytest.raises(Rejected, match="conflict"):
        await admin.prepare(rt, "a", "all", "read", [])
    assert not rt.plans
