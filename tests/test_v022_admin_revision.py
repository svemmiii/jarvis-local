"""X01, X10, X21. An admin setting must not silently overwrite a newer choice."""

from copy import deepcopy

import pytest
from homeassistant.auth.const import GROUP_ID_USER
from homeassistant.core import Context

from custom_components.friday_local import console
from custom_components.friday_local.model import Rejected


def write(rt, user, op, revision, changes):
    return console.execute(
        rt, user, Context(user_id=user.id), dict(op=op, revision=revision, changes=changes)
    )


@pytest.mark.parametrize("op", ["power_wait", "habit_policy"])
async def test_two_views_cannot_overwrite_a_newer_setting(installed, op):
    _, entry, user = installed
    rt = entry.runtime_data
    ctx = Context(user_id=user.id)
    first, second = [await console.execute(rt, user, ctx, {"op": "get"}) for _ in range(2)]
    assert first["version"] == second["version"]
    selected, stale = (
        ({"seconds": 12}, {"seconds": 17})
        if op == "power_wait"
        else ({"categories": ["light"]}, {"categories": ["duration"]})
    )
    result = await write(rt, user, op, first["version"], selected)
    assert result["saved"]
    saved = dict(entry.options)
    with pytest.raises(Rejected, match="conflict"):
        await write(rt, user, op, second["version"], stale)
    assert entry.options == saved
    new = await console.execute(rt, user, ctx, {"op": "get"})
    assert new["version"] == result["version"] != second["version"]
    assert (await write(rt, user, op, new["version"], stale))["saved"]


@pytest.mark.parametrize("op", ["power_wait", "habit_policy"])
async def test_changed_catalog_is_a_stale_view(installed, op):
    _, entry, user = installed
    rt = entry.runtime_data
    old = console.version(rt)
    rt.catalog.changed()
    settings = deepcopy(rt.settings)
    options = dict(entry.options)
    changes = {"seconds": 27} if op == "power_wait" else {"categories": ["light"]}
    with pytest.raises(Rejected, match="conflict"):
        await write(rt, user, op, old, changes)
    assert rt.settings == settings and entry.options == options


@pytest.mark.parametrize(
    "op,changes",
    [
        ("power_wait", {"seconds": True}),
        ("power_wait", {"seconds": 4}),
        ("power_wait", {"seconds": 31}),
        ("habit_policy", {"categories": ["unknown"]}),
        ("habit_policy", {"categories": "light"}),
        ("habit_policy", {"categories": [{}]}),
    ],
)
async def test_invalid_changes_stay_denied(installed, op, changes):
    _, entry, user = installed
    rt = entry.runtime_data
    version = console.version(rt)
    options = dict(entry.options)
    with pytest.raises(Rejected, match="denied"):
        await write(rt, user, op, version, changes)
    assert entry.options == options and console.version(rt) == version


@pytest.mark.parametrize(
    "op,changes", [("power_wait", {"seconds": 11}), ("habit_policy", {"categories": ["light"]})]
)
@pytest.mark.parametrize("revision", ["old", "current"])
async def test_no_admin_no_version_disclosure(installed, op, changes, revision):
    h, entry, _ = installed
    user = await h.auth.async_create_user("Other", group_ids=[GROUP_ID_USER])
    rt = entry.runtime_data
    version = console.version(rt)
    options = dict(entry.options)
    with pytest.raises(Rejected, match="denied"):
        await write(rt, user, op, version if revision == "current" else revision, changes)
    assert entry.options == options and console.version(rt) == version


@pytest.mark.parametrize("duration", [5, 30])
async def test_existing_wait_boundaries(installed, duration):
    _, entry, user = installed
    rt = entry.runtime_data
    result = await write(rt, user, "power_wait", console.version(rt), {"seconds": duration})
    assert result["saved"]
    assert rt.settings["power_wait_seconds"] == entry.options["power_wait_seconds"] == duration
