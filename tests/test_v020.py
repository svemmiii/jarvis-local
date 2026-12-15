"""v0.2.0 acceptance with synthetic households, authenticated Assist and real HA registries."""

import asyncio
from datetime import datetime, timedelta
from time import time
from types import MappingProxyType

import pytest
from homeassistant.auth.const import GROUP_ID_USER
from homeassistant.components.homeassistant.exposed_entities import async_expose_entity
from homeassistant.config_entries import SOURCE_IGNORE, ConfigEntry
from homeassistant.core import Context
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.recorder import get_instance
from homeassistant.util.dt import get_default_time_zone
from test_household import create, grant, say
from test_v014 import lamp

from custom_components.friday_local import admin, console, people, policy, relations
from custom_components.friday_local.access import identify, permitted
from custom_components.friday_local.model import Grant, Rejected
from custom_components.friday_local.retrospect import aggregate


async def test_existing_adoption_and_reversible_exceptions(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data
    ids = [create(hass, "light", f"unit_{n}", f"Fixture {n}") for n in range(413)]
    for eid in ids:
        async_expose_entity(hass, "conversation", eid, True)
    await rt.catalog.rebuild()
    rt.settings.update(everyday=True, adopt_existing=False, legacy_before=time() + 1)
    actor = await identify(rt, Context(user_id=owner.id), None, None)
    grants = {e: Grant(rt.catalog.items[e].identity, 1) for e in ids[:411]}
    grants[ids[411]] = Grant(rt.catalog.items[ids[411]].identity, 2, purpose="lighting")
    async with rt.db.lock:
        await rt.db.commit(grants=grants)
    await grant(rt, owner.id, [ids[1]], "read_only")
    await grant(rt, owner.id, [ids[2]], "block")
    policy.rebuild(rt)
    assert sum(permitted(rt, actor, rt.catalog.items[e], 2) for e in ids) == 1
    preview = await console.prepare(rt, owner, {"everyday": True, "adopt_existing": True})
    assert preview["controls"] == 410 and preview["denied"] == 2
    assert not permitted(rt, actor, rt.catalog.items[ids[0]], 2)
    await console.apply(rt, owner, preview["token"])
    assert permitted(rt, actor, rt.catalog.items[ids[0]], 2)
    assert not permitted(rt, actor, rt.catalog.items[ids[1]], 2)
    assert not permitted(rt, actor, rt.catalog.items[ids[2]], 1)
    assert permitted(rt, actor, rt.catalog.items[ids[-1]], 2)
    async_expose_entity(hass, "conversation", ids[0], False)
    assert not permitted(rt, actor, rt.catalog.items[ids[0]], 2)
    with pytest.raises(Rejected):
        await admin.prepare(rt, owner.id, "selected", "inherit", ids[:2])
    plan = await admin.prepare(rt, owner.id, "selected", "inherit", [ids[1]])
    assert not permitted(rt, actor, rt.catalog.items[ids[1]], 2)
    await admin.apply(rt, owner.id, plan["token"])
    assert permitted(rt, actor, rt.catalog.items[ids[1]], 2)
    assert not (await admin.prepare(rt, owner.id, "selected", "inherit", [ids[1]]))["changed"]


async def fixture_device(hass, uid, name, model, value):
    registration = ConfigEntry(
        domain="mobile_app",
        source=SOURCE_IGNORE,
        data={"user_id": uid, "webhook_id": "registration-" + name, "device_name": name, "model": model},
        discovery_keys=MappingProxyType({}),
        version=1,
        minor_version=1,
        subentries_data=(),
        title=name,
        unique_id=name,
        options={},
    )
    await hass.config_entries.async_add(registration)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=registration.entry_id, identifiers={("mobile_app", name)}, model=model, name=name
    )
    rows = []
    for domain, kind, role, unit, state in (
        ("sensor", "battery", "battery", "%", value),
        ("binary_sensor", "battery_charging", "charging", None, "on"),
        ("device_tracker", None, "tracker", None, "home"),
    ):
        row = er.async_get(hass).async_get_or_create(
            domain,
            "mobile_app",
            name.lower() + "_" + role,
            original_name=role,
            original_device_class=kind,
            unit_of_measurement=unit,
            device_id=device.id,
            config_entry=registration,
        )
        hass.states.async_set(row.entity_id, state, {"device_class": kind, "unit_of_measurement": unit})
        rows.append(row.entity_id)
    return device, rows


async def test_own_devices_and_conflicts(installed):
    hass, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(everyday=True, adopt_existing=True)
    other = await hass.auth.async_create_user("Other member", group_ids=[GROUP_ID_USER])
    a, aa = await fixture_device(hass, user.id, "Atlas", "Phone", "56")
    b, bb = await fixture_device(hass, user.id, "Birke", "QZ-52", "81")
    c, cc = await fixture_device(hass, other.id, "Coral", "Phone", "13")
    hass.states.async_set(
        "person.member_a", "home", {"user_id": user.id, "device_trackers": [aa[-1], bb[-1]]}
    )
    await rt.catalog.rebuild()
    ctx = Context(user_id=user.id)
    actor = await identify(rt, ctx, None, None)
    other_actor = await identify(rt, Context(user_id=other.id), None, None)
    assert permitted(rt, actor, rt.catalog.items[aa[0]], 1)
    assert not permitted(rt, other_actor, rt.catalog.items[aa[0]], 1)
    assert {d["name"] for d in people.cards(rt, actor)} == {"Atlas", "Birke"}
    for device, kind in ((a, "phone"), (b, "tablet")):
        row = next(d for d in people.cards(rt, actor) if d["device"] == device.id)
        assert row["person"] and set(row["roles"]) == {"charging", "battery"}
        data = {"identity": row["identity"], "kind": kind, "primary": True, "notify": kind == "phone"}
        await console.execute(
            rt,
            user,
            ctx,
            {"op": "personal_device", "key": device.id, "changes": data, "revision": console.version(rt)},
        )
        with pytest.raises(Rejected):
            await people.choose(rt, other_actor, device.id, data, console.version(rt))

    async def ask(q):
        return (await say(hass, entry, user.id, q, "private-local"))[0]

    assert "56" in await ask("Wie voll ist mein Handy?")
    assert "81" in await ask("Und mein Tablet?")
    assert "wird geladen" in await ask("Lädt es gerade?")
    assert not policy.own_notify(rt, user.id)
    hass.services.async_register("notify", "mobile_app_atlas", lambda _: None)
    assert policy.own_notify(rt, user.id) == "mobile_app_atlas"
    hass.states.async_set(
        "person.member_b", "home", {"user_id": other.id, "device_trackers": [aa[-1], cc[-1]]}
    )
    assert not permitted(rt, actor, rt.catalog.items[aa[0]], 1) and not policy.own_notify(rt, user.id)
    assert not rt.provider.calls


async def test_capability_dialog_and_counts(installed):
    rt, eid, log, ask = await lamp(installed)
    h, entry, user = installed
    s = create(h, "sensor", "probe", "Probe", kind="humidity", unit="%", value="45")
    b = create(h, "binary_sensor", "opener", "Opener", kind="window", value="off")
    await rt.catalog.rebuild()
    await grant(rt, user.id, [s, b])
    for q, expected in (
        ("Wie viele Sensoren kennst du?", "1 Sensor"),
        ("Und mit Binärsensoren?", "2 Sensoren"),
        ("Wie viele Geräte kannst du steuern?", "1 Entität ohne Gerätezuordnung"),
        ("Wie viele Entitäten kannst du steuern?", "1 Entität steuern"),
    ):
        assert expected in await ask(q)
    await ask("Schalte Fensterlicht an")
    h.states.async_set(
        eid,
        "on",
        {
            **h.states.get(eid).attributes,
            "brightness": 100,
            "color_mode": "color_temp",
            "color_temp_kelvin": 3500,
        },
    )
    for q, field, want in (
        ("Mach sie heller", "brightness_pct", 49),
        ("Mach sie kälter", "color_temp_kelvin", 3830),
        ("Dimm das Fensterlicht auf 100 %", "brightness_pct", 100),
        ("Mach sie auf hundert Prozent", "brightness_pct", 100),
        ("Stelle das Fensterlicht auf 30 % und wärmer", "color_temp_kelvin", 3500),
    ):
        count = len(log)
        line = await ask(q)
        assert len(log) == count + 1 and log[-1][3][field] == want, (q, line, log[-1])
    assert log[-1][3]["brightness_pct"] == 30
    count = len(log)
    for q in (
        "Mach sie nicht dunkler",
        "Was wäre, wenn du sie ausschaltest?",
        "Dimm sie auf minus 9 Prozent",
        "Schalte Fensterlicht 7",
    ):
        await ask(q)
    assert len(log) == count and not rt.provider.calls


async def test_plan_reference_and_until(installed):
    rt, eid, log, ask = await lamp(installed)
    assert "eingeschaltet" in await ask("Schalte Fensterlicht in einer Minute ein")
    await ask("Schalte es wieder aus")
    assert not rt.planner.tasks and len(log) == 0
    when = datetime.now(get_default_time_zone()) + timedelta(minutes=3)
    word = "morgen " if when.date() != datetime.now(get_default_time_zone()).date() else ""
    await ask("Schalte Fensterlicht bis " + word + when.strftime("%H:%M") + " ein")
    assert len(rt.planner.tasks) == 1 and len(log) == 1
    job = next(iter(rt.planner.tasks.values()))
    assert abs(job["due"] - when.replace(second=0, microsecond=0).timestamp()) < 0.02


def test_humidity_quality():
    r = aggregate(
        [(0, "-1", "%"), (10, "52", "%"), (20, "0", "%"), (30, "103", "%")],
        0,
        40,
        "min",
        "%",
        True,
        "humidity",
    )
    assert r.coverage == 0.5 and r.value == 0 and r.suspect


@pytest.mark.parametrize("installed", ["recorder"], indirect=True)
async def test_competing_recorder_sources_and_followup(installed):
    h, entry, user = installed
    rt = entry.runtime_data
    await h.async_start()
    await asyncio.wait_for(get_instance(h).async_recorder_ready.wait(), 10)
    sources = [
        create(
            h,
            "sensor",
            eid,
            name,
            "Studio",
            kind="carbon_dioxide",
            unit="ppm",
            value="500",
            platform=platform,
        )
        for eid, name, platform in (
            ("zone_air", "Raumluft CO2", "demo"),
            ("diff", "CO2 Differenz", "demo"),
            ("outside", "Wohnmobil CO2", "demo"),
            ("unclear_remote", "CO2 Spiegel", "remote_homeassistant"),
        )
    ]
    await rt.catalog.rebuild()
    await grant(rt, user.id, sources)
    h.states.async_set(sources[0], "820", {"device_class": "carbon_dioxide", "unit_of_measurement": "ppm"})
    await asyncio.wait_for(get_instance(h).async_block_till_done(), 5)
    await asyncio.sleep(0.03)
    line, cid = await say(h, entry, user.id, "Wie hoch war CO₂ heute maximal?", "history-2")
    assert "820" in line and "Raumluft" in line, line
    answer, _ = await say(h, entry, user.id, "Wann war das?", cid)
    assert "Zeitpunkt" in answer and "war" in answer, answer
    assert not rt.provider.calls


@pytest.mark.parametrize(
    "names",
    [
        ("Atelier", "Arbeitsfeld", "Wandlicht", "Hauptlicht"),
        ("Leseraum", "Nische", "Buecherlicht", "Tischlicht"),
        ("Vorrat", "Regalgruppe", "Bandlicht", "Deckenlicht"),
    ],
)
async def test_separate_group_and_supply_consent(installed, names):
    hass, entry, user = installed
    room, family, n1, n2 = names
    rt = entry.runtime_data
    lights = [
        create(hass, "light", f"fixture_{pos}", n, room, attrs={"supported_color_modes": ["brightness"]})
        for pos, n in enumerate((n1, n2))
    ]
    supply = create(hass, "switch", "supply_fixture", "Leuchtenkreis", room)
    await rt.catalog.rebuild()
    await grant(rt, user.id, lights, "control")
    proposal = await admin.prepare(rt, user.id, "selected", "control", [supply], purpose="lighting")
    await admin.apply(rt, user.id, proposal["token"])
    actor = await identify(rt, Context(user_id=user.id), None, None)

    async def confirm(changes):
        p = await relations.edit(rt, actor, "relation_preview", changes, "", console.version(rt))
        await relations.edit(rt, actor, "relation_commit", {}, p["token"], "")
        return p["id"]

    gid = await confirm({"type": "group", "name": family, "members": lights})
    pid = await confirm(
        {"type": "requires_power", "name": "Stromkreis Album", "members": [gid], "supply": supply}
    )
    calls = []
    from test_v014 import bind

    bind(hass, "light", "turn_on turn_off", calls)
    bind(hass, "switch", "turn_on turn_off", calls)

    async def ask(q):
        return (await say(hass, entry, user.id, q, "household"))[0]

    assert not calls and not relations.graph(rt)[pid]["auxiliary"]
    assert "Versorgung" in await ask("Schalte " + family + " an") and not calls
    await confirm({"type": "authorize", "id": pid})
    line = await ask("Schalte " + family + " an")
    assert len(calls) == 3 and calls[0][1] == supply and "2 Leuchten" in line, (calls, line)
    await ask("Schalte " + family + " aus")
    assert [row[1] for row in calls[-2:]] == lights and hass.states.get(supply).state == "on"
    await grant(rt, user.id, [lights[0]], "block")
    prior = len(calls)
    await ask("Schalte " + family + " an")
    assert len(calls) == prior and not rt.provider.calls
    with pytest.raises(Rejected, match="relation_invalid"):
        await confirm({"type": "remove", "id": gid})
    await confirm({"type": "remove", "id": pid})
    await confirm({"type": "remove", "id": gid})


def test_group_depth_and_cycles():
    def row(*members):
        return {"type": "group", "members": list(members)}

    table = {"a": row({"group": "b"}), "b": row({"group": "a"})}
    with pytest.raises(Rejected):
        relations.leaves(table, [{"group": "a"}])
    table["b"] = row({"group": "c"})
    table["c"] = row({"group": "d"})
    table["d"] = row({"entity": "light.fixture", "identity": "internal"})
    with pytest.raises(Rejected):
        relations.leaves(table, [{"group": "a"}])
    assert relations.leaves(table, [{"group": "b"}]) == [
        {"entity": "light.fixture", "identity": "internal"}
    ]


async def test_device_choice_and_suppressed_sources(installed):
    hass, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(everyday=True, adopt_existing=True)
    a, aa = await fixture_device(hass, user.id, "Nord", "Phone", "44")
    _, bb = await fixture_device(hass, user.id, "Sued", "Phone", "27")
    await rt.catalog.rebuild()
    actor = await identify(rt, Context(user_id=user.id), None, None)

    async def ask(q):
        return (await say(hass, entry, user.id, q, "device-choice"))[0]

    line = await ask("Wie voll ist mein Handy?")
    assert "Nord" in line and "Sued" in line
    assert "27" in await ask("Sued")
    priv = next(x for x in people.cards(rt, actor) if x["device"] == a.id)
    pref = {"identity": priv["identity"], "kind": "phone", "primary": True, "notify": True}
    with pytest.raises(Rejected):
        await people.choose(rt, actor, a.id, {**pref, "kind": "untrusted"}, console.version(rt))
    with pytest.raises(Rejected):
        await people.choose(rt, actor, a.id, pref, "expired")
    await people.choose(rt, actor, a.id, pref, console.version(rt))
    assert "44" in await ask("Wie voll ist mein Handy?")
    hass.states.async_set(aa[0], "110", {"device_class": "battery", "unit_of_measurement": "%"})
    assert "110" not in await ask("Wie voll ist mein Handy?")
    hass.states.async_set(aa[1], "off", {"device_class": "battery_charging"})
    assert "nicht geladen" in await ask("Lädt mein Handy?")
    hass.states.async_set(aa[1], "unavailable")
    assert "nicht verfügbar" in await ask("Lädt mein Handy?")
    assert not rt.provider.calls


async def test_spoken_power_relation_and_exact_off(installed):
    h, entry, user = installed
    rt = entry.runtime_data
    members = [create(h, "light", f"lab_{n}", f"Arbeitsleuchte {n}", value="on") for n in (1, 2)]
    supply = create(h, "switch", "main_feed", "Lesekreis", value="on")
    await rt.catalog.rebuild()
    await grant(rt, user.id, members, "control")
    proposal = await admin.prepare(rt, user.id, "selected", "control", [supply], purpose="lighting")
    await admin.apply(rt, user.id, proposal["token"])
    calls = []
    from test_v014 import bind

    bind(h, "switch", "turn_off turn_on", calls)

    async def ask(q):
        return (await say(h, entry, user.id, q, "relation-voice"))[0]

    line = await ask(
        "Merke dir, dass Arbeitsleuchte 1 bis 2 nur funktioniert, wenn Lesekreis eingeschaltet ist"
    )
    assert (
        "Arbeitsleuchte 1" in line and "Arbeitsleuchte 2" in line and not relations.graph(rt) and not calls
    ), line
    assert "gespeichert" in await ask("Ja")
    assert len(relations.graph(rt)) == 1 and not next(iter(relations.graph(rt).values()))["auxiliary"]
    await h.config_entries.async_reload(entry.entry_id)
    rt = entry.runtime_data
    assert len(relations.graph(rt)) == 1
    line = await ask("Schalte Lesekreis aus")
    assert "gemeinsame Versorgung" in line and not calls, line
    await ask("Nein")
    assert not calls
    await ask("Schalte Lesekreis aus")
    await ask("Ja")
    assert len(calls) == 1 and calls[0][1] == supply and h.states.get(supply).state == "off"
