"""Reproduce the two administrator edits during and after a catalogue refresh."""

import asyncio
import json

import pytest
from homeassistant.auth.const import GROUP_ID_USER
from homeassistant.core import Context
from test_household import create

from custom_components.friday_local import console
from custom_components.friday_local.model import Rejected


def snapshot(rt):
    return {
        "rights": rt.rights_revision,
        "catalog": rt.catalog.revision,
        "registry": rt.catalog.selection_version[1],
        "journal": rt.journal.data["revision"],
        "db": rt.db.revision,
        "settings": rt.settings_revision,
    }


@pytest.mark.parametrize("case", ["startup", "pending", "after_read"])
async def test_two_admin_edits(installed, case):
    hass, entry, owner = installed
    rt = entry.runtime_data
    await hass.auth.async_create_user("Fixture two", group_ids=[GROUP_ID_USER])
    await hass.async_start()
    ctx = Context(user_id=owner.id)

    async def execute(op, revision="", **changes):
        return await console.execute(rt, owner, ctx, dict(op=op, revision=revision, changes=changes))

    if case != "startup":
        await hass.async_block_till_done()
        await rt.catalog.rebuild()
    if case == "pending":
        create(hass, "light", "pending", "Pending")
        await hass.async_block_till_done()
    before = snapshot(rt)
    view = await execute("get")
    step = await execute("habit_policy", view["version"], categories=["light"])
    edits = snapshot(rt)
    if case == "after_read":
        create(hass, "light", "changed", "Changed")
        await hass.async_block_till_done()
    await asyncio.sleep(0.35)
    final = snapshot(rt)
    old = dict(entry.options)
    conflict = False
    try:
        result = await execute("power_wait", step["version"], seconds=15)
    except Rejected as exc:
        assert exc.key == "conflict" and entry.options == old
        assert final != edits
        conflict = True
    else:
        assert result["saved"] and final == edits and entry.options["power_wait_seconds"] == 15
    print(
        "EDIT27",
        json.dumps(
            dict(case=case, before=before, after_first=edits, before_second=final, conflict=conflict)
        ),
    )
    if case == "after_read":
        assert conflict
