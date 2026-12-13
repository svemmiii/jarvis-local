"""X22. Validate the optimizations without relaxing an identity or resource limit."""

import asyncio
import json
from time import time
from unittest.mock import patch

import pytest
from homeassistant.helpers import entity_registry as er
from test_household import create, grant, say

from custom_components.friday_local import catalog, policy, presence, trace_data, understanding


def test_indexed_classifier_preserves_full_scores():
    u = understanding
    texts = {line for values in u.EXAMPLES.values() for line in values}
    texts |= {"wie hoch ist der mount everest", "guten morgem", "dein raetsel danke", "tell a joke"}
    texts |= {s[1:] + "s" for s in list(texts)}
    texts |= {"wie " + s for s in list(texts)}
    checked = 0
    for line in sorted(texts):
        if len(line) <= 3 or u.OBJECTS.search(line) or any(c.isdigit() for c in line):
            continue
        vector, length = u.vector(line)
        scores = {}
        for intent, example, size in u.TRAINED:
            prod = sum(n * vector.get(k, 0) for k, n in example.items())
            scores[intent] = max(scores.get(intent, 0), prod / (size * length))
        first, second = sorted(scores, key=scores.get, reverse=True)[:2]
        expected = (
            first
            if u.ANCHOR[first].search(line)
            and scores[first] >= 0.53
            and scores[first] - scores[second] >= 0.09
            else ""
        )
        row = {}
        handle = trace_data.current.set(row)
        try:
            assert u.social(line) == expected
            assert row["classifier_confidence"] == round(scores[first], 2)
        finally:
            trace_data.current.reset(handle)
        checked += 1
    assert checked > 150


async def test_person_rebind_and_duplicate_source(installed):
    h, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(presence_enabled=True)
    attrs = {"source_type": "gps", "gps_timestamp": time() - 30}
    first, second = [
        create(h, "device_tracker", "source" + str(i), "Position", value="not_home", attrs=attrs)
        for i in range(2)
    ]

    def person_data(src):
        return {"source": src, "device_trackers": [first, second], "user_id": user.id}

    person = create(
        h, "person", "occupant", "Bewohner", platform="person", attrs=person_data(first), value="not_home"
    )
    await rt.catalog.rebuild()
    for eid in (person, first, second):
        await grant(rt, user.id, [eid])
    for eid in (person, first):
        await grant(rt, user.id, [eid], "role", role="gps")
    p = rt.presence
    assert p.state == "away" and p.delegates == {person: first}
    with (
        patch.object(p, "bind", wraps=p.bind) as bind,
        patch.object(presence, "measurement", wraps=presence.measurement) as measured,
    ):
        for i in range(8):
            h.states.async_set(person, "not_home", dict(person_data(first), seq=i))
        assert not bind.called and measured.call_count == 8
        h.states.async_set(person, "not_home", person_data(second))
        assert bind.call_count == 1 and p.delegates == {person: second}
        h.states.async_set(person, "not_home", dict(person_data(second), user_id="foreign"))
        assert person not in p.delegates and second not in p.ids
    await grant(rt, user.id, [first], "revoke")
    h.states.async_set(person, "not_home", person_data(second))
    assert p.state == "away"
    with patch.object(rt.scheduler, "arrive") as arrival:
        h.states.async_set(second, "home", dict(attrs, gps_timestamp=time() - 5))
        assert p.state == "present" and arrival.call_count == 1
        h.states.async_set(person, "home", person_data(second))
        assert arrival.call_count == 1
    await grant(rt, user.id, [second], "revoke")
    assert not p.delegates and p.state == "unknown" and second not in p.ids


async def test_trace_lengths_on_rollover_expiry_and_clear(installed):
    h, entry, user = installed
    rt = entry.runtime_data
    rt.settings["diagnostic_trace"] = True
    with patch.object(trace_data, "latency_summary", wraps=trace_data.latency_summary) as summarize:
        for i in range(rt.traces.maxlen + 2):
            await say(h, entry, user.id, "Was ist 6 plus 4?", "calc")
            assert rt.trace_bytes == sum(rt.trace_sizes)
            assert len(rt.traces) == len(rt.trace_sizes)
        assert not summarize.called
        assert rt.trace_dropped == 2
        rt.traces[0] = (0, rt.traces[0][1])
        rt.report()
        assert summarize.call_count == 1 and rt.trace_dropped == 2
    assert rt.trace_bytes == sum(len(json.dumps(d, indent=2).encode()) + 512 for _, d in rt.traces)
    while len(rt.traces) > 4:
        rt.drop_trace()
    assert len(rt.trace_sizes) == 4 and rt.trace_bytes == sum(rt.trace_sizes)
    rt.clear_traces()
    assert not rt.traces and not rt.trace_sizes and rt.trace_bytes == 0


async def test_live_hash_inputs_always_refetched(installed):
    h, entry, user = installed
    c = entry.runtime_data.catalog
    e = create(h, "light", "cache", "Nord")
    await c.rebuild()
    with patch.object(catalog, "sha256", wraps=catalog.sha256) as digest:
        before = c.live(e)
        assert c.live(e) == before and digest.call_count == 1
        er.async_get(h).async_update_entity(e, new_unique_id="changed")
        assert c.live(e).identity != before.identity and digest.call_count == 2
        er.async_get(h).async_update_entity(e, name="Alarm")
        assert c.live(e).restricted and digest.call_count == 3
    c.changed()
    assert c._identity.cache_info().currsize == 0


@pytest.mark.parametrize("change", ["grants", "rights", "closed"])
async def test_discard_policy_draft_when_changed(installed, change):
    h, entry, _ = installed
    rt = entry.runtime_data
    rt.settings.update(everyday=True, wide_read=True)
    for i in range(140):
        create(h, "sensor", f"supply_{i}", f"Meter {i}", kind="power", unit="W", value="0")
    await h.async_block_till_done()
    await rt.catalog.rebuild()
    previous = rt.automatic
    assert len(previous) == 140
    draft = asyncio.create_task(policy.prepare_catalog(rt, rt.catalog.items))
    await asyncio.sleep(0)
    assert not draft.done()
    if change == "grants":
        rt.db.grants = rt.db.grants.copy()
    elif change == "rights":
        rt.rights_revision += 1
    else:
        rt.closed = True
    try:
        assert await draft is None and rt.automatic is previous
    finally:
        rt.closed = False
    assert await policy.prepare_catalog(rt, rt.catalog.items) == previous


async def test_atomic_index_change_during_policy_build(installed):
    h, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(everyday=True, wide_read=True)
    ids = [
        create(h, "sensor", f"watt_{i}", f"Meter {i}", kind="power", unit="W", value="0")
        for i in range(138)
    ]
    await h.async_block_till_done()
    await rt.catalog.rebuild()
    old_items, old_rights = rt.catalog.items, rt.automatic
    er.async_get(h).async_update_entity(ids[1], name="Neuer Name")
    await h.async_block_till_done()

    async def interrupted(items):
        result = await policy.prepare_catalog(rt, items)
        assert rt.catalog.items is old_items and rt.automatic is old_rights
        if ids[0] in result:
            er.async_get(h).async_update_entity(ids[0], name="Alarm")
            await h.async_block_till_done()
        return result

    rt.catalog.prepare = interrupted
    await rt.catalog.rebuild()
    assert rt.catalog.items[ids[0]].restricted and ids[0] not in rt.automatic
    assert rt.catalog.items[ids[1]].name == "Neuer Name"
