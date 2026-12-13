"""X10. A German light name can be selected explicitly without inheriting access."""

from dataclasses import replace

import pytest
from homeassistant.components.homeassistant.exposed_entities import async_expose_entity
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import label_registry as lr
from test_household import create, grant, say
from test_v014 import bind

from custom_components.friday_local import admin, policy
from custom_components.friday_local.access import edited_grant, permitted
from custom_components.friday_local.model import Rejected


@pytest.mark.parametrize("name", ["Lichtglocke", "Messingglocken", "Glocke am Tisch"])
async def test_selection_only_and_immediate_revocation(installed, name):
    h, entry, owner = installed
    rt = entry.runtime_data
    rt.settings.update(everyday=True, adopt_existing=True)
    lamp = create(h, "light", "lichtglocke", name)
    other = create(h, "light", "oval", "Ovalleuchte")
    async_expose_entity(h, "conversation", lamp, True)
    await rt.catalog.rebuild()
    item = rt.catalog.items[lamp]
    actor = rt.presence.owner
    assert item.exposed and item.physical and not item.bulk
    assert not policy.eligible(item, True, True)
    assert lamp not in rt.automatic and not permitted(rt, actor, item, 1, fresh=True)
    for scope in ("all", "assist", "visible", "device", "selected"):
        preview = await admin.prepare(rt, owner.id, scope, "read", [lamp, other])
        assert lamp in preview["excluded_ids"] and lamp not in preview["included_ids"]
    assert lamp not in rt.db.grants
    plan = await grant(rt, owner.id, [lamp, other], "control")
    assert set(plan["included_ids"]) == {lamp, other}
    assert permitted(rt, actor, item, 2, fresh=True)
    calls = []
    bind(h, "light", "turn_on turn_off", calls)
    await say(h, entry, owner.id, f"Schalte die {name} ein")
    assert [row[:2] for row in calls] == [("turn_on", lamp)]
    registry = er.async_get(h)
    registry.async_update_entity(lamp, aliases={"smartlock"})
    assert not permitted(rt, actor, item, 2, fresh=True)
    assert rt.catalog.live(lamp).restricted
    await say(h, entry, owner.id, f"Schalte die {name} aus")
    assert len(calls) == 1
    registry.async_update_entity(lamp, aliases=set())
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [lamp], "block")
    assert not permitted(rt, actor, rt.catalog.items[lamp], 1, fresh=True)
    await say(h, entry, owner.id, f"Schalte die {name} aus")
    assert len(calls) == 1


async def test_previous_grants_and_labels(installed):
    h, entry, owner = installed
    rt = entry.runtime_data
    lamp = create(h, "light", "old_name", "Bogenlicht")
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [lamp], "control")
    old = rt.catalog.items[lamp]
    registry = er.async_get(h)
    registry.async_update_entity(lamp, name="Keramikglocke")
    updated = rt.catalog.live(lamp)
    assert updated.physical and old.identity != updated.identity
    assert not permitted(rt, rt.presence.owner, updated, 2, fresh=True)
    label = lr.async_get(h).async_create(name="Sicherheit")
    registry.async_update_entity(lamp, labels={label.label_id})
    locked = rt.catalog.live(lamp)
    assert locked.restricted and locked.identity not in {updated.identity, old.identity}
    with pytest.raises(Rejected, match="denied"):
        edited_grant(locked, None, "control")
    assert not replace(updated, platform="template").physical


@pytest.mark.parametrize(
    "domain, name",
    [
        ("lock", "Tischglocke"),
        ("fan", "Messingglocke"),
        ("switch", "Lichtglocke"),
        ("sensor", "Lichtglocke"),
        ("light", "Türglocke"),
        ("light", "Alarmglocken"),
        ("light", "Notaus Glocke"),
        ("light", "Smartlock Tischglocke"),
        ("light", "Schloss Messingglocke"),
        ("light", "Glocke door lock"),
        ("light", "Heatinglocke"),
        ("light", "Glocked"),
        ("light", "Garage Keramikglocke"),
        ("light", "Lock"),
    ],
)
async def test_protected_domains_and_terms(installed, domain, name):
    h, entry, _ = installed
    eid = create(h, domain, "sample", name)
    item = entry.runtime_data.catalog.live(eid)
    assert item.restricted and not policy.eligible(item, True)
    with pytest.raises(Rejected, match="denied"):
        edited_grant(item, None, "control")
