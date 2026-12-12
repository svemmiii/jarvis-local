"""HA registry, real Assist dispatch and privacy regressions for 0.2.1."""

import asyncio

from homeassistant.components.media_player.const import MediaPlayerEntityFeature as Media
from homeassistant.core import Context
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from test_household import create, grant, say
from test_v014 import bind, lamp
from test_v020 import fixture_device

from custom_components.friday_local import admin, console, people
from custom_components.friday_local.access import identify, permitted


def dialogue(installed, channel="test-devices"):
    hass, entry, owner = installed

    async def ask(text):
        return (await say(hass, entry, owner.id, text, channel))[0]

    return ask


async def test_switch_function_independent_of_label(installed):
    h, entry, owner = installed
    rt = entry.runtime_data
    log = []
    bind(h, "switch", "turn_on turn_off", log)
    vent = create(h, "switch", "unit_a", "Nimbus", "Atelier")
    lamp_id = create(h, "switch", "unit_b", "Cirrus", "Atelier")
    await rt.catalog.rebuild()
    for eid, purpose in ((vent, "comfort_fan"), (lamp_id, "lighting")):
        plan = await admin.prepare(rt, owner.id, "selected", "control", [eid], purpose=purpose)
        await admin.apply(rt, owner.id, plan["token"])
    ask = dialogue(installed)
    await ask("Schalte den Lüfter im Atelier ein")
    await ask("Schalte die Beleuchtung im Atelier ein")
    assert [r[:2] for r in log] == [("turn_on", vent), ("turn_on", lamp_id)]
    assert "eingeschaltet" in await ask("Ist das Licht im Atelier an?")
    await ask("Dimm das Licht im Atelier auf 21 Prozent")
    assert len(log) == 2
    for q in [
        "Wie lange war das Licht im Atelier gestern an?",
        "Wie lange lief der Lüfter im Atelier heute?",
    ]:
        assert "Verlaufsdatenbank" in await ask(q)
    assert not rt.provider.calls


async def test_already_and_one_retry(installed):
    rt, eid, log, ask = await lamp(installed)
    cmd = "Schalte das Fensterlicht aus"
    assert "bereits" in await ask(cmd) and not log
    await ask(cmd)
    assert [r[:2] for r in log] == [("turn_off", eid)]
    await ask(cmd)
    await ask("Schalte das Fensterlicht nicht aus")
    await ask(cmd)
    assert len(log) == 1 and not rt.provider.calls


async def test_mobile_typo_and_rebinding(installed):
    h, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(everyday=True, adopt_existing=True)
    device, ids = await fixture_device(h, user.id, "Maple", "UnknownCode", "73")
    await rt.catalog.rebuild()
    actor = await identify(rt, Context(user_id=user.id), None, None)
    row = people.cards(rt, actor)[0]
    ask = dialogue(installed)
    assert "Gerätetyp" in await ask("Wie vooll ist mein Tablett?")
    await people.choose(
        rt,
        actor,
        device.id,
        dict(identity=row["identity"], kind="tablet", primary=True, notify=False),
        console.version(rt),
    )
    assert "73" in await ask("Wie vooll ist mein Tablett?")
    await grant(rt, user.id, [ids[0]], "block")
    assert "freigegeben" in await ask("Wie voll ist mein Tablet?")
    assert not rt.provider.calls


async def test_companion_conflict_no_private_fields(installed):
    h, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(everyday=True, adopt_existing=True)
    device, ids = await fixture_device(h, user.id, "Oak", "Phone", "63")
    h.states.async_set("person.other", "home", {"user_id": "someone", "device_trackers": [ids[-1]]})
    await rt.catalog.rebuild()
    actor = await identify(rt, Context(user_id=user.id), None, None)
    assert not people.registrations(rt, user.id)
    data = await console.dashboard(rt, actor, user)
    assert data["device_issues"] and "webhook" not in str(data["device_issues"])
    assert not data["devices"] and not permitted(rt, actor, rt.catalog.items[ids[0]], 1)
    reply = await dialogue(installed)("Wie voll ist mein Handy?")
    assert "63" not in reply and "Zuordnung" in reply and not rt.provider.calls


async def test_two_tvs_policy_and_reask(installed):
    h, entry, owner = installed
    rt = entry.runtime_data
    log = []
    bind(h, "media_player", "volume_down volume_up", log)
    players = []
    for n, room in enumerate(("Studio", "Galerie")):
        device = dr.async_get(h).async_get_or_create(
            config_entry_id=entry.entry_id, identifiers={("abc", room)}
        )
        eid = create(
            h,
            "media_player",
            f"display_{n}",
            "Fernseher",
            room,
            kind="tv",
            value="playing",
            attrs={"supported_features": Media.VOLUME_STEP, "volume_level": 0.55},
        )
        remote = create(h, "remote", f"remote_{n}", "Fernseher", room, kind="tv", value="on")
        for key in [eid, remote]:
            er.async_get(h).async_update_entity(key, device_id=device.id)
        await rt.catalog.rebuild()
        for key, purpose in [(remote, "remote"), (eid, "media")]:
            p = await admin.prepare(rt, owner.id, "selected", "control", [key], purpose=purpose)
            await admin.apply(rt, owner.id, p["token"])
        players.append(eid)
    ask = dialogue(installed)
    command = "Mach dern Fernseher bitte leiser"
    for text in (command, "Fernseher"):
        line = await ask(text)
        assert "Studio" in line and "Galerie" in line and not log, line
    await ask("Galerie")
    assert [r[:2] for r in log] == [("volume_down", players[1])]
    await ask(command)
    await grant(rt, owner.id, [players[0]], "block")
    await ask("Studio")
    assert len(log) == 1 and not rt.provider.calls


async def test_registry_delta(installed, monkeypatch):
    h, entry, user = installed
    rt = entry.runtime_data
    ids = [create(h, "sensor", f"probe_{n}", f"Probe {n}") for n in range(120)]
    await rt.catalog.rebuild()
    await asyncio.sleep(0.35)
    seen = []
    live = rt.catalog.live

    def track(key):
        seen.append(key)
        return live(key)

    monkeypatch.setattr(rt.catalog, "live", track)
    er.async_get(h).async_update_entity(ids[7], name="Renamed")
    await asyncio.sleep(0.4)
    assert rt.catalog.items[ids[7]].name == "Renamed"
    assert len(seen) < 5
    assert ids[7] not in rt.catalog.exact_names.get("probe 7", ())
