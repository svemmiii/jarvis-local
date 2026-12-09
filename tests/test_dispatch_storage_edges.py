"""Failure boundaries for device service calls and verified persistent writes."""

import asyncio
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from homeassistant.core import Context
from homeassistant.helpers import entity_registry as er

from custom_components.jarvis_local import actions, admin, storage
from custom_components.jarvis_local.access import identify
from custom_components.jarvis_local.model import Rejected


@pytest.fixture
async def controls(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data
    registry = er.async_get(hass)
    ids = [registry.async_get_or_create("light", "fixture", str(i)).entity_id for i in range(2)]
    for eid in ids:
        hass.states.async_set(eid, "off")
    await rt.catalog.rebuild()
    plan = await admin.prepare(rt, owner.id, "selected", "control", ids)
    await admin.apply(rt, owner.id, plan["token"])
    actor = await identify(rt, Context(user_id=owner.id), None, None)
    return rt, actor, [rt.catalog.items[eid] for eid in ids]


async def test_invalid_or_composite_controls_never_dispatch(controls, monkeypatch):
    rt, actor, items = controls
    dispatch = AsyncMock()
    monkeypatch.setattr(type(rt.hass.services), "async_call", dispatch)
    for targets, action, pct, code in (
        ([], "on", None, "too_many"),
        ([items[0], items[0]], "on", None, "too_many"),
        (items, "invalid", None, "unsupported"),
        (items, "on", 0, "unsupported"),
        (items, "level", True, "unsupported"),
        (items, "level", 101, "unsupported"),
        (items, "level", 50, "unsupported"),
    ):
        with pytest.raises(Rejected, match=code):
            await actions.switch(rt, actor, targets, action, pct)
    for state, attrs in (("unknown", {}), ("off", {"entity_id": []})):
        rt.hass.states.async_set(items[-1].entity_id, state, attrs)
        with pytest.raises(Rejected, match="unavailable"):
            await actions.switch(rt, actor, items, "on", None)
    for modes in (None, "unknown", ["unknown-mode"], [["brightness"]]):
        rt.hass.states.async_set(items[0].entity_id, "off", {"supported_color_modes": modes})
        with pytest.raises(Rejected, match="unsupported"):
            await actions.switch(rt, actor, items[:1], "level", 50)
    dispatch.assert_not_called()


@pytest.mark.parametrize("count", [1, 2])
async def test_deadline_after_device_service_returns(controls, monkeypatch, count):
    rt, actor, items = controls
    loop = asyncio.get_running_loop()
    original_clock = loop.time
    offset = 0
    sent = []

    async def delayed(_domain, _service, data, **kwargs):
        # A driver consumed the whole deadline and returned without yielding.
        nonlocal offset
        sent.append(data["entity_id"])
        offset = 3

    monkeypatch.setattr(type(rt.hass.services), "async_call", staticmethod(delayed))
    with monkeypatch.context() as clock:
        clock.setattr(loop, "time", lambda: original_clock() + offset)
        ok, attempts, errors = await actions.switch(rt, actor, items[:count], "on", None)
    assert sent == [items[0].entity_id]
    assert (ok, attempts, errors) == (set(), set(sent), set())


async def test_cancellation_consumed_by_last_driver(controls, monkeypatch):
    rt, actor, items = controls
    entered = asyncio.Event()

    async def driver(*args, **kwargs):
        entered.set()
        try:
            await asyncio.Event().wait()
        except asyncio.CancelledError:
            pass

    monkeypatch.setattr(type(rt.hass.services), "async_call", staticmethod(driver))
    task = asyncio.create_task(actions.switch(rt, actor, items[:1], "on", None))
    await asyncio.wait_for(entered.wait(), 1)
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await asyncio.wait_for(task, 1)


async def test_disk_failures_and_quota_preserve_previous_revision(installed, monkeypatch, tmp_path):
    hass, _, _ = installed
    db = storage.Database(hass, "isolated_io_fixture")
    with pytest.raises(RuntimeError, match="unlocked"):
        await db.commit()
    async with db.lock:
        await db.commit(override={"state": "present", "since": 10, "until": 20})
        path = Path(db.store.path)
        original = path.read_bytes()
        old = db.revision
        with monkeypatch.context() as quota:
            quota.setattr(storage, "PAYLOAD_BYTES", 16)
            with pytest.raises(Rejected, match="capacity"):
                await db.commit(override={})
        # A storage backend can return without replacing the file after I/O failed.
        skipped_save = SimpleNamespace(path=path, async_save=AsyncMock())
        monkeypatch.setattr(db, "store", skipped_save)
        with pytest.raises(Rejected, match="disk"):
            await db.commit(grants={})
        assert db.revision == old and not db.writing_grants and db.override["since"] == 10
        assert path.read_bytes() == original
    damaged = tmp_path / "malformed-snapshot"
    assert storage.verify(damaged, old) == 0
    for data in (b'{"data":', b"{}", b"null"):
        damaged.write_bytes(data)
        assert storage.verify(damaged, old) == 0 and damaged.read_bytes() == data


async def test_cancelled_commit_finishes_durable_write_under_lock(installed, monkeypatch):
    hass, _, _ = installed
    db = storage.Database(hass, "isolated_cancel_fixture")
    save = db.store.async_save
    entered, finish = asyncio.Event(), asyncio.Event()

    async def slow_save(data):
        entered.set()
        await finish.wait()
        await save(data)

    monkeypatch.setattr(db, "store", SimpleNamespace(path=db.store.path, async_save=slow_save))
    override = {"state": "away", "since": 10, "until": 30}

    async def write():
        async with db.lock:
            await db.commit(grants={}, override=override)

    task = asyncio.create_task(write())
    await asyncio.wait_for(entered.wait(), 1)
    task.cancel()
    await asyncio.sleep(0)
    assert db.lock.locked() and db.writing_grants and not task.done()
    finish.set()
    with pytest.raises(asyncio.CancelledError):
        await asyncio.wait_for(task, 1)
    assert not db.lock.locked() and not db.writing_grants and db.override == override
    reopened = storage.Database(hass, "isolated_cancel_fixture")
    await reopened.load()
    assert reopened.revision == db.revision and reopened.override == override
