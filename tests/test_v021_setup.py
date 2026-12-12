"""Access preview, setup, grouped advanced options and identity-bound bulk operation."""

import pytest
from homeassistant.components.homeassistant.exposed_entities import async_expose_entity
from homeassistant.helpers import entity_registry as er
from test_household import create
from test_options import menu

from custom_components.friday_local import admin, console
from custom_components.friday_local.config_flow import FridayFlow
from custom_components.friday_local.model import Rejected


@pytest.mark.parametrize("consent", [False, True])
async def test_first_run_preview_and_recheck(installed, consent):
    hass, entry, owner = installed
    flow = FridayFlow()
    flow.hass = hass
    eid = create(hass, "light", "oak", "Stehleuchte")
    async_expose_entity(hass, "conversation", eid, True)
    result = await flow.async_step_user({"name": "Example", "everyday": True})
    assert result["step_id"] == "access" and not result["data_schema"]({})["approve"]
    assert int(result["description_placeholders"]["control"]) >= 1
    async_expose_entity(hass, "conversation", eid, False)
    changed = await flow.async_step_access({"approve": True})
    assert changed["errors"] == {"base": "preview_changed"}
    confirmed = await flow.async_step_access({"approve": consent})
    assert confirmed["data"]["owner"] == owner.id
    assert confirmed["data"]["everyday"] == confirmed["data"]["adopt_existing"] == consent
    assert not entry.runtime_data.automatic


async def test_collapsed_options_reload(installed):
    hass, entry, _ = installed
    manager = hass.config_entries.options
    flow_id = await menu(hass, entry, "general")
    result = await manager.async_configure(flow_id, {"advanced": {"history_days": 18}, "formal": False})
    assert result["type"] == "create_entry"
    await hass.async_block_till_done()
    assert entry.runtime_data.settings["history_days"] == 18 and not entry.runtime_data.settings["formal"]
    assert "advanced" not in entry.options


async def test_100_manual_switches_and_replacement(installed):
    hass, entry, user = installed
    rt = entry.runtime_data
    ids = [create(hass, "switch", f"bank_{i}", f"Kanal {i}") for i in range(100)]
    risk = create(hass, "switch", "motor", "Sicherheitsventil")
    await rt.catalog.rebuild()
    with pytest.raises(Rejected):
        await admin.prepare(rt, user.id, "selected", "classify", ids[:1], purpose="lighting")
    with pytest.raises(Rejected):
        await admin.prepare(rt, user.id, "selected", "control", ids[:1])
    plan = await admin.prepare(rt, user.id, "selected", "control", [*ids, risk], purpose="lighting")
    assert plan["included_ids"] == ids and plan["excluded_ids"] == [risk]
    er.async_get(hass).async_update_entity(ids[-1], name="Heizung")
    with pytest.raises(Rejected):
        await admin.apply(rt, user.id, plan["token"])
    assert not rt.db.grants
    er.async_get(hass).async_update_entity(ids[-1], name="Kanal 99")
    await rt.catalog.rebuild()
    for mode in ["control", "read_only", "classify", "block"]:
        task = await admin.prepare(
            rt,
            user.id,
            "selected",
            mode,
            ids,
            purpose={"control": "lighting", "classify": "decoration"}.get(mode),
        )
        assert task["changed"] == 100
        await admin.apply(rt, user.id, task["token"])
        assert all(g.level == {"control": 2, "block": 0}.get(mode, 1) for g in rt.db.grants.values())
        if mode == "classify":
            assert task["purposes"] == ["decoration"]
    assert not rt.provider.calls


async def test_preview_rights_and_stale_registry(installed):
    hass, entry, user = installed
    rt = entry.runtime_data
    eid = create(hass, "light", "reading", "Leselicht")
    async_expose_entity(hass, "conversation", eid, True)
    await rt.catalog.rebuild()
    p = await console.prepare(rt, user, {"everyday": True, "adopt_existing": True, "no_control": ["light"]})
    row = next(i for i in p["items"] if i[0] == eid)
    assert row[1:3] == (0, 1) and "locked" in row[3] and "controls" not in row[3]
    async_expose_entity(hass, "conversation", eid, False)
    with pytest.raises(Rejected):
        await console.apply(rt, user, p["token"])
    assert not rt.automatic


async def test_identity_map_and_combined_correction(installed):
    from custom_components.friday_local.corrections import save

    hass, entry, user = installed
    rt = entry.runtime_data
    eid = create(hass, "light", "shade", "Blau")
    await rt.catalog.rebuild()
    item = rt.catalog.live(eid)
    with pytest.raises(Rejected, match="targets_changed"):
        await admin.prepare(rt, user.id, "selected", "control", [eid], identities={eid: "other"})
    p = await admin.prepare(rt, user.id, "selected", "control", [eid], identities={eid: item.identity})
    await admin.apply(rt, user.id, p["token"])
    assert rt.db.grants[eid].purpose == "lighting"
    revision = console.version(rt)
    with pytest.raises(Rejected, match="unsupported"):
        await save(rt, item, "mapping", "Nordlicht", room_value="alle", revision=revision)
    assert not rt.db.grants[eid].alias
    await save(rt, item, "mapping", "Nordlicht", room_value="Wintergarten", revision=revision)
    assert (rt.db.grants[eid].alias, rt.db.grants[eid].room) == ("Nordlicht", "Wintergarten")
    with pytest.raises(Rejected, match="conflict"):
        await save(rt, item, "mapping", "", room_value="", revision=revision)
