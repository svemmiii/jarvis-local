"""Semantic reads transmit only a small authorized metadata selection to the local model."""

import json
from unittest.mock import AsyncMock

import pytest
from homeassistant.core import Context
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import entity_registry as er

from custom_components.friday_local import admin
from custom_components.friday_local.access import candidates, identify
from custom_components.friday_local.const import DEFAULTS
from custom_components.friday_local.context import Session
from custom_components.friday_local.model import Rejected
from custom_components.friday_local.provider import Provider
from custom_components.friday_local.semantic import semantic_read


def proposal(intent, refs):
    return {"choices": [{"message": {"content": json.dumps({"intent": intent, "target_refs": refs})}}]}


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "intent,refs",
    [("control", ["e1"]), ("read", ["wrong"]), ("read", ["e1", "e2"]), ("read", False), ("answer", [])],
)
async def test_selector_rejects_nonread_and_unknown_refs(intent, refs):
    p = Provider(None)
    p.request = AsyncMock(return_value=proposal(intent, refs))
    with pytest.raises(Rejected, match="schema"):
        await p.select_read(
            {**DEFAULTS, "local_url": "http://127.0.0.1", "local_model": "fixture"}, lambda: [], {"e1"}
        )


@pytest.mark.asyncio
async def test_semantic_read_local_metadata_live_value_and_revocation(installed):
    hass, entry, user = installed
    rt = entry.runtime_data
    registry = er.async_get(hass)
    room = ar.async_get(hass).async_get_or_create("Salon")

    def entity(uid, name, value):
        e = registry.async_get_or_create(
            "sensor",
            "fixture",
            uid,
            suggested_object_id=uid,
            original_name=name,
            original_device_class="temperature",
            unit_of_measurement="°C",
        )
        registry.async_update_entity(e.entity_id, area_id=room.id)
        hass.states.async_set(
            e.entity_id, value, {"unit_of_measurement": "°C", "device_class": "temperature"}
        )
        return e.entity_id

    target = entity("reading", "Sofa", "21.73")
    entity("secret", "Vertraulicher Sofa-Sensor", "37.56")
    await rt.catalog.rebuild()
    plan = await admin.prepare(rt, user.id, "selected", "read", [target])
    await admin.apply(rt, user.id, plan["token"])
    actor = await identify(rt, Context(user_id=user.id), None, None)
    rt.settings.update(local_url="http://127.0.0.1", local_model="fixture", paid_model="cloud")
    rt.paid.answer = AsyncMock(side_effect=AssertionError("paid provider called"))
    params = []

    async def local(base, path, token, body, timeout):
        assert base == "http://127.0.0.1/v1"
        assert path == "/chat/completions" and "tools" not in body
        prompt = body["messages"]
        params.append(json.loads(prompt[-1]["content"]))
        assert all(t not in str(prompt) for t in (target, "21.73", "37.56", "Vertraulicher Sofa"))
        # The local read occurs after classification; the returned value must be fresh.
        hass.states.async_set(target, "25.19", {"device_class": "temperature", "unit_of_measurement": "°C"})
        return proposal("read", ["e1"])

    rt.provider.health_supported = False  # This fixture implements chat only.
    rt.provider.request = local
    sess = Session()
    raw = "Was meldet der Messfühler neben dem Sofa?"
    items = await candidates(rt, actor)
    result = await semantic_read(rt, actor, rt.messages("de"), sess, raw, items)
    assert "25,19" in result.text
    assert params[0]["candidates"] == [
        {"ref": "e1", "name": "Sofa", "area": "Salon", "kind": "temperature"}
    ]
    assert sess.kind == "read" and sess.ids[0][0] == target
    assert (
        await semantic_read(rt, actor, rt.messages("de"), Session(), "Schalte das Sofa aus", items) is None
    )
    assert len(params) == 1

    async def revoke(*args):
        plan = await admin.prepare(rt, user.id, "selected", "revoke", [target])
        await admin.apply(rt, user.id, plan["token"])
        return proposal("read", ["e1"])

    rt.provider.health_supported = False  # This fixture implements chat only.
    rt.provider.request = revoke
    with pytest.raises(Rejected, match="denied"):
        await semantic_read(rt, actor, rt.messages("de"), Session(), raw, items)
    rt.paid.answer.assert_not_awaited()


async def test_shortlist_excludes_private_revoked_and_unsupported_sources(monkeypatch):
    from types import SimpleNamespace

    from custom_components.friday_local import semantic
    from custom_components.friday_local.model import Grant, Item

    items = [
        Item("sensor.admitted", "id", "Fläche", aliases=("Sofa",), area="Salon", kind="temperature"),
        Item("sensor.private", "id", "Sofa", restricted=True),
        Item("sensor.disabled", "id", "Sofa", excluded=True),
        Item("light.revoked", "id", "Sofa", area="Salon"),
        Item("light.other_room", "id", "Sofa", area="Hof"),
        Item("sensor.no_room", "id", "Sofa", kind="temperature"),
        Item("sensor.battery", "id", "Sofa", area="Salon", kind="battery"),
        Item("weather.fixture", "id", "Sofa", area="Salon"),
    ]
    rt = SimpleNamespace(db=SimpleNamespace(grants={item.entity_id: Grant("id", 1) for item in items}))
    monkeypatch.setattr(
        semantic, "permitted", lambda rt, actor, item, level: item.entity_id != "light.revoked"
    )
    assert await semantic.shortlist(rt, None, items, "wie warm ist es im salon neben dem sofa") == [
        (8, items[0], "temperature")
    ]
    assert not await semantic.shortlist(rt, None, items, "welcher wert")


async def test_ambiguity_limit_mixed_types_and_model_disagreement(installed, monkeypatch):
    from custom_components.friday_local import semantic
    from custom_components.friday_local.model import Grant, Item

    _, entry, user = installed
    rt = entry.runtime_data
    actor = await identify(rt, Context(user_id=user.id), None, None)
    rt.settings.update(local_url="http://127.0.0.1", local_model="fixture")
    msg = rt.messages("de")
    monkeypatch.setattr(semantic, "permitted", lambda *_: True)
    monkeypatch.setattr(semantic, "require", lambda *_: None)
    items = [Item(f"light.item{n}", str(n), f"Sofa {n}", area="Salon" if n % 2 else "") for n in range(7)]
    items.append(Item("sensor.fixture", "id", "Sofa", kind="temperature", area="Salon"))
    rt.db.grants = {i.entity_id: Grant(i.identity, 1) for i in items}
    rt.provider.select_read = AsyncMock()
    ask = "Was meldet das Sofa?"
    sess = Session()
    for pool in (items[:2], items[:7], [items[0], items[-1]]):
        sess.reset()
        result = await semantic_read(rt, actor, msg, sess, ask, pool)
        assert result.ask
        if len(pool) == 2 and pool[1] == items[1]:
            assert sess.pending["ids"] == tuple((i.entity_id, i.identity) for i in pool)
            assert "Salon" in result.text
        else:
            assert not sess.pending
    rt.provider.select_read.assert_not_awaited()
    assert await semantic_read(rt, actor, msg, sess, "Wie alt ist das Haus?", items[:1]) is None
    # One independent lexical winner. A valid but lower-ranked reference must still clarify.
    specific = "Was meldet das Sofa 1?"
    for rejected in (None, "e1", Rejected("schema")):
        rt.provider.select_read = (
            AsyncMock(side_effect=rejected)
            if isinstance(rejected, Rejected)
            else AsyncMock(return_value=rejected)
        )
        assert (await semantic_read(rt, actor, msg, sess, specific, items[:2])).ask
        rt.provider.select_read.assert_awaited_once()
    rt.provider.select_read = AsyncMock(side_effect=Rejected("offline"))
    with pytest.raises(Rejected, match="offline"):
        await semantic_read(rt, actor, msg, sess, specific, items[:2])
