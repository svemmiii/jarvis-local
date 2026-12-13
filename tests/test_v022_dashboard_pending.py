"""Existing catalogue work must not immediately invalidate a new administrative view."""

import asyncio

import pytest
from homeassistant.core import Context
from test_household import create, say
from test_v022_admin_revision import write

from custom_components.friday_local import console
from custom_components.friday_local.model import Rejected


def dashboard(rt, user):
    return console.execute(rt, user, Context(user_id=user.id), dict(op="get"))


async def test_two_views_share_a_pending_refresh(installed):
    hass, entry, user = installed
    rt = entry.runtime_data
    await rt.catalog.rebuild()
    eid = create(hass, "light", "new_desk", "Neue Leuchte")
    await hass.async_block_till_done()
    rt.catalog.changed()
    views = [asyncio.create_task(dashboard(rt, user)) for _ in range(2)]
    await asyncio.sleep(0)
    assert not any(task.done() for task in views)
    await rt.catalog.rebuild(incremental=True)
    first, second = await asyncio.gather(*views)
    assert eid in rt.catalog.items
    assert first["version"] == second["version"] == console.version(rt)
    edit = await write(rt, user, "habit_policy", first["version"], {"categories": ["light"]})
    assert (await write(rt, user, "power_wait", edit["version"], {"seconds": 17}))["saved"]
    rt.catalog.changed()
    with pytest.raises(Rejected, match="conflict"):
        await write(rt, user, "power_wait", second["version"], {"seconds": 11})
    assert entry.options["power_wait_seconds"] == 17


async def test_refresh_cancel_and_close_release_readers(installed):
    _, entry, user = installed
    rt = entry.runtime_data
    rt.catalog.changed()
    first = asyncio.create_task(rt.catalog.wait_for_snapshot())
    second = asyncio.create_task(dashboard(rt, user))
    await asyncio.sleep(0)
    first.cancel()
    with pytest.raises(asyncio.CancelledError):
        await first
    assert not second.done()
    rt.catalog.close()
    with pytest.raises(Rejected, match="offline"):
        await second


async def test_bounded_wait_and_unchanged_write_checks(installed):
    _, entry, user = installed
    rt = entry.runtime_data
    await rt.catalog.rebuild()
    rt.catalog._settled.clear()
    try:
        # Simulate a stalled publication without changing the configured deadline.
        async with asyncio.timeout(2):
            view = await dashboard(rt, user)
        assert not rt.catalog._settled.is_set()
        rt.catalog.changed()
        with pytest.raises(Rejected, match="conflict"):
            await write(rt, user, "power_wait", view["version"], {"seconds": 21})
    finally:
        rt.catalog._settled.set()


async def test_ordinary_turns_never_wait_for_admin_snapshot(installed, monkeypatch):
    hass, entry, user = installed
    rt = entry.runtime_data

    async def forbidden():
        pytest.fail("A conversation waited for the dashboard")

    monkeypatch.setattr(rt.catalog, "wait_for_snapshot", forbidden)
    rt.catalog.changed()
    assert (await say(hass, entry, user.id, "Hallo"))[0]
