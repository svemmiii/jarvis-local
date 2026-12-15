"""R23-04 and R23-05. Actual registry, policy preview, changes and local Assist requests."""

from unittest.mock import patch

import pytest
from homeassistant.auth.const import GROUP_ID_USER
from homeassistant.components.homeassistant.exposed_entities import async_expose_entity
from homeassistant.core import Context
from homeassistant.helpers import entity_registry as er
from test_household import create, grant, say
from test_v014 import bind

from custom_components.friday_local import admin, console, policy
from custom_components.friday_local.access import identify, permitted
from custom_components.friday_local.model import Grant, Rejected
from custom_components.friday_local.panel_tools import list_rows


async def opt(rt, owner, enabled=True):
    preview = await console.prepare(rt, owner, {"household_read": enabled})
    await console.apply(rt, owner, preview["token"])
    return preview


async def test_independent_read_preview(installed):
    h, entry, owner = installed
    rt = entry.runtime_data
    log = []
    bind(h, "light", "turn_on turn_off", log)
    lamp = create(h, "light", "violett", "Stehlampe")
    door = create(h, "binary_sensor", "schiebetuer", "Schiebetür", "Wohnzimmer", "door", value="on")
    helper = create(h, "binary_sensor", "fenster_allg", "Fenster allg.", kind="window", platform="group")
    temp = create(
        h, "sensor", "probe", "Wärmemesser", "Studio", "temperature", "°C", "19.7", platform="template"
    )
    switch = create(h, "switch", "tisch", "Tisch", kind="outlet", platform="template")
    fan = create(h, "fan", "breeze", "Brise")
    for k in (lamp, door, helper, temp, switch, fan):
        async_expose_entity(h, "conversation", k, False)
    await rt.catalog.rebuild()
    actor = await identify(rt, Context(user_id=owner.id), None, None)
    preview = await console.prepare(rt, owner, {"household_read": True})
    ids = {lamp, door, helper, temp, switch, fan}
    assert ids <= {k for k, old, new, _ in preview["items"] if not old and new == 1}
    assert preview["controls"] == 0 and not rt.automatic
    assert not permitted(rt, actor, rt.catalog.live(door), 1)
    await console.apply(rt, owner, preview["token"])
    with pytest.raises(Rejected, match="conflict"):
        await console.apply(rt, owner, preview["token"])
    assert not rt.settings["everyday"] and not rt.db.grants
    for key in ids:
        item = rt.catalog.live(key)
        assert not item.exposed and permitted(rt, actor, item, 1, fresh=True)
        assert not permitted(rt, actor, item, 2, fresh=True)
    await say(h, entry, owner.id, "Schalte die Stehlampe ein")
    assert not log and not rt.provider.calls
    await h.config_entries.async_reload(entry.entry_id)
    rt = entry.runtime_data
    assert rt.settings["household_read"] and ids <= rt.automatic.keys()
    late = create(h, "binary_sensor", "new_door", "Schiebetür Nord", kind="opening")
    await h.async_block_till_done()
    await rt.catalog.rebuild(incremental=True)
    assert late in rt.automatic
    await opt(rt, owner, False)
    assert not rt.automatic and not rt.db.grants


async def test_no_silent_expansion_or_legacy_upgrade(installed):
    h, entry, owner = installed
    rt = entry.runtime_data
    lamp = create(h, "light", "violett", "Stehlampe")
    door = create(h, "binary_sensor", "schiebetuer", "Schiebetür", kind="door")
    async_expose_entity(h, "conversation", lamp, True)
    h.config_entries.async_update_entry(
        entry, data={k: v for k, v in entry.data.items() if k != "policy_version"}
    )
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [door])
    preview = await console.prepare(rt, owner, {"everyday": True, "wide_read": True})
    await console.apply(rt, owner, preview["token"])
    assert lamp not in rt.automatic and door not in rt.automatic
    old = rt.settings["legacy_before"]
    assert old > 0
    await opt(rt, owner)
    assert rt.settings["legacy_before"] == old and policy.effective(rt, rt.catalog.live(lamp)).level == 1
    assert rt.db.grants[door].level == 1
    await opt(rt, owner, False)
    assert lamp not in rt.automatic and rt.db.grants[door].level == 1


async def test_revoke_replacement_and_live_permission(installed):
    h, entry, owner = installed
    rt = entry.runtime_data
    door = create(h, "binary_sensor", "schiebetuer", "Schiebetür", kind="door")
    reg = er.async_get(h)
    await rt.catalog.rebuild()
    actor = await identify(rt, Context(user_id=owner.id), None, None)
    item = rt.catalog.live(door)
    await opt(rt, owner)
    with patch.object(type(owner.permissions), "check_entity", return_value=False):
        assert not permitted(rt, actor, item, 1, fresh=True)
        rows = await list_rows(rt, admin.describe, actor)
        assert next(r for r in rows if r["id"] == door)["read_reason"] == "ha"
    reg.async_update_entity(door, hidden_by=er.RegistryEntryHider.USER)
    assert not permitted(rt, actor, item, 1, fresh=True)
    await rt.catalog.rebuild()
    assert door not in rt.automatic
    reg.async_update_entity(door, hidden_by=None)
    await rt.catalog.rebuild()
    assert permitted(rt, actor, rt.catalog.live(door), 1, fresh=True)
    await grant(rt, owner.id, [door], "revoke")
    await rt.catalog.rebuild()
    assert rt.db.grants[door].block_bulk and not permitted(rt, actor, item, 1)
    reg.async_update_entity(door, new_unique_id="replacement")
    await rt.catalog.rebuild()
    assert rt.catalog.live(door).identity != item.identity
    assert not permitted(rt, actor, rt.catalog.live(door), 1, fresh=True)
    rows = await list_rows(rt, admin.describe, actor)
    assert next(r for r in rows if r["id"] == door)["read_reason"] == "stale"


async def test_manual_single_contact_and_zero(installed):
    h, entry, owner = installed
    rt = entry.runtime_data
    door = create(h, "binary_sensor", "schiebetuer", "Schiebetür", kind="door")
    blank = create(h, "binary_sensor", "blank", "Kontakt ohne Klasse")
    await rt.catalog.rebuild()
    actor = await identify(rt, Context(user_id=owner.id), None, None)
    plan = await grant(rt, owner.id, [blank, door])
    assert plan["excluded"] == 2
    await grant(rt, owner.id, [blank], "read_only", role="window")
    assert permitted(rt, actor, rt.catalog.live(blank), 1)
    async with rt.db.lock:
        await rt.db.commit(grants={**rt.db.grants, door: Grant(rt.catalog.live(door).identity)})
    await opt(rt, owner)
    rows = await list_rows(rt, admin.describe, actor)
    assert next(r for r in rows if r["id"] == door)["read_reason"] == "legacy_zero"
    assert not permitted(rt, actor, rt.catalog.live(door), 1)
    await grant(rt, owner.id, [door], "read_only", role="window")
    assert rt.db.grants[door].role == "window" and permitted(rt, actor, rt.catalog.live(door), 1)
    assert not permitted(rt, actor, rt.catalog.live(door), 2)
    await grant(rt, owner.id, [], "revoke", scope="revoke_all")
    assert not any(permitted(rt, actor, rt.catalog.live(k), 1) for k in (door, blank))


async def test_owner_scope_and_changed_preview(installed):
    h, entry, owner = installed
    rt = entry.runtime_data
    other = await h.auth.async_create_user("Jamie", group_ids=[GROUP_ID_USER])
    rt.settings["profile_readers"] = [other.id]
    actor = await identify(rt, Context(user_id=other.id), None, None)
    assert actor.personal
    lamp = create(h, "light", "lamp", "Bürolicht")
    await rt.catalog.rebuild()
    with pytest.raises(Rejected, match="denied"):
        await opt(rt, other)
    draft = await console.prepare(rt, owner, {"household_read": True})
    er.async_get(h).async_update_entity(lamp, name="Alarmlicht")
    await rt.catalog.rebuild()
    with pytest.raises(Rejected, match="conflict"):
        await console.apply(rt, owner, draft["token"])
    er.async_get(h).async_update_entity(lamp, name="Leselicht")
    await rt.catalog.rebuild()
    await opt(rt, owner)
    assert lamp in rt.automatic
    assert not permitted(rt, actor, rt.catalog.live(lamp), 1)


@pytest.mark.parametrize(
    ("domain", "kind", "name", "platform"),
    [
        ("binary_sensor", "door", "Garagentür", "fixture"),
        ("binary_sensor", "door", "Alarm Eingangstür", "fixture"),
        ("binary_sensor", "door", "Schloss Haustür", "fixture"),
        ("binary_sensor", "tamper", "Kontakt", "fixture"),
        ("light", "", "Terrassentür", "fixture"),
        ("light", "", "Display", "browser_mod"),
        ("sensor", "temperature", "Standort", "template"),
        ("sensor", "temperature", "API Token", "fixture"),
        ("sensor", "temperature", "Telefon", "mobile_app"),
        ("sensor", "temperature", "Remote", "command_line"),
        ("sensor", "", "Unbekannt", "template"),
        ("binary_sensor", "presence", "Präsenz", "fixture"),
        ("person", "", "Heim", "person"),
        ("device_tracker", "", "Zuhause", "fixture"),
        ("lock", "", "Tor", "fixture"),
        ("script", "", "Routine", "script"),
        ("switch", "", "Pumpe", "fixture"),
    ],
)
async def test_no_household_grant(installed, domain, kind, name, platform):
    h, entry, owner = installed
    rt = entry.runtime_data
    key = create(
        h,
        domain,
        "example",
        name,
        kind=kind or None,
        unit="°C" if kind == "temperature" else None,
        platform=platform,
    )
    await rt.catalog.rebuild()
    await opt(rt, owner)
    assert key not in rt.automatic
    actor = await identify(rt, Context(user_id=owner.id), None, None)
    rows = await list_rows(rt, admin.describe, actor)
    assert next(r for r in rows if r["id"] == key)["read_reason"]


@pytest.mark.parametrize(
    ("line", "included", "excluded"),
    [
        ("Ist aktuell irgendein Licht an bei mir zuhause?", "Violett", "Nebel"),
        ("Welche Lichter sind in der Küche an?", "Violett", "Wanddisplay"),
        ("Wie viele Lichter sind zu Hause an?", "Ein Gerät", "Wanddisplay"),
        ("Welche Lampen sind aus?", "Nebel", "Violett"),
        ("Lichter", "Violett", "Nebel"),
        ("Sind im Studio noch Lüfter an?", "Brise", "Violett"),
        ("Welche Steckdosen sind an?", "Kaffee", "Aquamarin"),
        ("Wie viele Schalter sind an?", "2 Geräte", "Violett"),
        ("Welche Türen sind offen?", "Eingangstür", "Küchenfenster"),
        ("Welche Fenster sind offen?", "Küchenfenster", "Eingangstür"),
        ("Ist die Schiebetür im Wohnzimmer offen?", "Schiebetür", "Eingangstür"),
        ("Welche Fenster sind geschlossen?", "Dachfenster", "Küchenfenster"),
    ],
)
async def test_group_answer_through_assist(installed, line, included, excluded):
    h, entry, owner = installed
    rt = entry.runtime_data
    log = []
    for domain in ("light", "switch", "fan"):
        bind(h, domain, "turn_on turn_off", log)
    create(h, "light", "a", "Violett", "Küche", value="on")
    create(h, "light", "b", "Nebel", "Studio")
    create(h, "light", "c", "Wanddisplay", "Küche", value="on", platform="browser_mod")
    create(h, "light", "d", "Zweitort", "Wohnmobil", value="on", platform="remote_homeassistant")
    create(h, "fan", "breeze", "Brise", "Studio", value="on")
    create(h, "switch", "s1", "Kaffee", "Küche", "outlet", value="on")
    create(h, "switch", "s2", "Aquamarin", "Küche", "switch", value="on")
    for idx, (title, room, kind, state) in enumerate(
        (
            ("Küchenfenster", "Küche", "window", "on"),
            ("Dachfenster", "Studio", "window", "off"),
            ("Eingangstür", "Diele", "door", "on"),
            ("Schiebetür", "Wohnzimmer", "door", "on"),
        )
    ):
        create(h, "binary_sensor", f"contact_{idx}", title, room, kind, value=state)
    await rt.catalog.rebuild()
    await opt(rt, owner)
    result = (await say(h, entry, owner.id, line))[0]
    assert included in result and excluded not in result and "Zweitort" not in result, result
    assert not log and not rt.provider.calls


async def test_contacts_partial_and_configured_exterior(installed):
    h, entry, owner = installed
    rt = entry.runtime_data
    door = create(h, "binary_sensor", "slider", "Schiebetür", "Wohnzimmer", "door", value="on")
    create(h, "binary_sensor", "entry", "Haustür", "Flur", "door", value="on")
    create(h, "binary_sensor", "west", "Westfenster", "Küche", "window", value="on")
    create(h, "binary_sensor", "east", "Ostfenster", "Küche", "window", value="unavailable")
    create(h, "binary_sensor", "group", "Fenster allg.", kind="window", value="on", platform="group")
    await rt.catalog.rebuild()
    await opt(rt, owner)

    async def ask(text):
        return (await say(h, entry, owner.id, text))[0]

    q = "Welche Fenster sind offen?"
    line = await ask(q)
    assert "Westfenster" in line and "Schiebetür" not in line and "Mindestens" in line, line
    await grant(rt, owner.id, [door], "read_only", role="window")
    line = await ask(q)
    assert (
        "Schiebetür" in line and "Westfenster" in line and "Haustür" not in line and "allg" not in line
    ), line
    count = await ask("Wie viele Fenster sind offen?")
    assert "Mindestens 2" in count and "3" not in count, count
    await grant(rt, owner.id, [door], "revoke")
    assert "Schiebetür" not in await ask(q)
    assert not rt.provider.calls


async def test_scoped_contact_read_does_not_confirm_operation(installed):
    h, entry, owner = installed
    rt = entry.runtime_data
    lamp = create(h, "light", "lamp", "Flurlicht", "Flur", "", value="on")
    await rt.catalog.rebuild()
    await opt(rt, owner)
    log = []
    bind(h, "light", "turn_on turn_off", log)
    for line in (
        "Ist noch irgendein Licht an?",
        "Welche Lichter sind an?",
        "Ja",
        "Schalte alle Lichter aus",
    ):
        await say(h, entry, owner.id, line, "same")
    assert not log and h.states.get(lamp).state == "on"


async def test_universal_requires_complete_coverage(installed):
    h, entry, owner = installed
    rt = entry.runtime_data
    create(h, "binary_sensor", "left", "Fenster links", "Büro", "window", value="off")
    right = create(h, "binary_sensor", "right", "Fenster rechts", "Büro", "window", value="on")
    await rt.catalog.rebuild()
    await opt(rt, owner)

    async def ask():
        return (await say(h, entry, owner.id, "Sind alle Fenster im Büro geschlossen?"))[0]

    line = await ask()
    assert "Nein" in line and "Fenster rechts" in line and "offen" in line, line
    for value in ("unknown", "unavailable"):
        h.states.async_set(right, value)
        assert "nicht bestätigen" in await ask()
    h.states.async_set(right, "off")
    assert "Ja." in await ask()
    await grant(rt, owner.id, [right], "revoke")
    assert "nicht bestätigen" in await ask()
    assert not rt.provider.calls
