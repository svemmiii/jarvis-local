"""Integration boundaries with actual HA read permissions, history and service logging."""

from datetime import UTC, datetime, timedelta
from unittest.mock import patch

import pytest
from homeassistant.helpers import entity_registry as er
from homeassistant.util.dt import get_default_time_zone
from test_household import create, grant
from test_v014 import bind
from test_v020 import fixture_device
from test_v021_devices import dialogue
from test_v021_homes import converse
from test_v021_sources import edit, start

from custom_components.friday_local import encyclopedia


@pytest.mark.parametrize(("normal", "binary"), [(363, 13), (51, 7)])
async def test_exact_counts_independent_control_targets(installed, normal, binary):
    h, entry, user = installed
    rt = entry.runtime_data
    readings = [
        create(h, "sensor", f"station_{i}", f"Reading {i}", kind="power", unit="W", value="41")
        for i in range(normal)
    ]
    readings.extend(
        create(h, "binary_sensor", f"contact_{i}", f"Contact {i}", kind="window") for i in range(binary)
    )
    protected = create(h, "binary_sensor", "door", "Door", kind="opening")
    spare = create(h, "sensor", "unseen", "Unseen", kind="power", unit="W", value="35")
    lights = [create(h, "light", f"z_{i}", f"Leaf {i}") for i in range(2)]
    await rt.catalog.rebuild()
    await grant(rt, user.id, readings + [protected])
    assert rt.catalog.live(protected).restricted and protected not in rt.db.grants
    assert all(e in rt.db.grants for e in readings)
    await grant(rt, user.id, lights, "control")
    await grant(rt, user.id, [spare], "block")
    ask = dialogue(installed)
    line = await ask("Wie viele Sensoren kannst du lesen?")
    assert str(normal) in line and str(binary) in line, line
    line = await ask("Und inklusive der Binärsensoren?")
    assert str(normal + binary) in line, line
    line = await ask("Wie viele Geräte darfst du steuern?")
    assert "0" in line and "2" in line, line
    await grant(rt, user.id, [lights[0]], "block")
    line = await ask("Wie viele Entitäten darfst du steuern?")
    assert "1" in line and "2" not in line, line
    assert not rt.provider.calls


async def test_private_before_llm_and_no_wrong_substitution(installed, monkeypatch):
    h, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(
        everyday=True,
        adopt_existing=True,
        local_url="http://127.0.0.1",
        local_model="demo",
        research_enabled=True,
    )
    rt.provider.health_supported = False
    seen = []

    async def transport(*args, **kwargs):
        seen.append(1)
        raise AssertionError("private query left the device")

    rt.provider.request = transport
    monkeypatch.setattr(encyclopedia, "lookup", transport)
    _, b = await fixture_device(h, user.id, "Lumen", "Phone", "93")
    await rt.catalog.rebuild()
    for lang, first, examples in [
        (
            "de",
            "Welchen Ladestand hat mein Telefon?",
            [
                "Lädt das Handy von Paula?",
                "Welchen Akkustand hat sein Handy?",
                "Wie voll ist ihr Telefon?",
                "Recherchiere das Tablet von Jonas",
                "Wie voll sind mein Handy und mein Tablet?",
            ],
        ),
        (
            "en",
            "How much charge is remaining on my cell phone?",
            [
                "What is Kyle's tablet battery level?",
                "Can you check their phone battery?",
                "Is our tablet plugged in?",
                "What is my phone's location?",
                "Is her mobile charging?",
            ],
        ),
    ]:
        cid = "privacy" + lang
        assert "93" in await converse(h, entry, user, lang, first, cid)
        for q in examples:
            line = await converse(h, entry, user, lang, q, cid)
            assert "Lumen" not in line and "93" not in line and not seen, (q, line)
    h.states.async_set(b[0], "unknown", {"device_class": "battery", "unit_of_measurement": "%"})
    assert "nicht verfügbar" in await dialogue(installed)("Wie voll ist mein Telefon?")
    assert not seen


@pytest.mark.parametrize(
    ("domain", "name", "on", "off"),
    [("light", "Faro", "on", "off"), ("media_player", "Sonata", "playing", "standby")],
)
@pytest.mark.parametrize("installed", ["recorder"], indirect=True)
async def test_activity_from_observed_transitions(installed, domain, name, on, off):
    h, entry, user = installed
    rt = entry.runtime_data
    db = await start(h)
    rt.settings.update(diagnostic_trace=True)
    calls = []
    bind(h, domain, "turn_on turn_off", calls)
    with patch.object(er, "utcnow", return_value=datetime.now(UTC) - timedelta(days=38)):
        eid = (
            er.async_get(h)
            .async_get_or_create(
                domain,
                "fixture",
                "function",
                original_name=name,
                original_device_class="speaker" if domain == "media_player" else None,
            )
            .entity_id
        )
    today = datetime.now(get_default_time_zone()).replace(hour=9, minute=0, second=0, microsecond=0)
    for n in range(30, 0, -1):
        ts = (today - timedelta(days=n)).timestamp()
        for delta, val in [(-120, off), (0, on), (1800, off)]:
            h.states.async_set(eid, val, timestamp=ts + delta)
    await db.async_block_till_done()
    await rt.catalog.rebuild()
    await grant(rt, user.id, [eid], "read_only")
    ask = dialogue(installed)
    assert "Zustimmung" in await ask(f"Wie oft läuft {name} normalerweise werktags?")
    assert not rt.traces[-1][1].get("recorder_called")
    await edit(
        rt, user, "analysis", dict(policy=["devices"], personal=["devices"], excluded=[], keep_legacy=False)
    )
    for what, expect in [
        ("Wie lange läuft", "30 min"),
        ("Wie oft läuft", "1 Mal"),
        ("Wann startet", "09:00"),
    ]:
        line = await ask(f"{what} {name} gewöhnlich werktags?")
        assert expect in line, line
        await ask("Nein")
    line = await ask(f"Wie lange war {name} gestern eingeschaltet?")
    assert "1800 s" in line and rt.traces[-1][1].get("recorder_called"), line
    assert not calls and not rt.provider.calls


async def test_existing_411_with_two_controls_after_reload(installed):
    from time import time

    from homeassistant.components.homeassistant.exposed_entities import async_expose_entity
    from homeassistant.core import Context

    from custom_components.friday_local import console, policy
    from custom_components.friday_local.access import identify, permitted
    from custom_components.friday_local.model import Grant

    h, entry, user = installed
    rt = entry.runtime_data
    keys = [create(h, "light", f"leaf_{i}", f"Leaf {i}") for i in range(413)]
    for eid in keys:
        async_expose_entity(h, "conversation", eid, True)
    await rt.catalog.rebuild()
    rt.settings.update(everyday=True, adopt_existing=False, legacy_before=time() + 1)
    actor = await identify(rt, Context(user_id=user.id), None, None)
    grants = {
        eid: Grant(rt.catalog.live(eid).identity, 2 if n < 2 else 1, purpose="lighting" if n < 2 else "")
        for n, eid in enumerate(keys[:411])
    }
    async with rt.db.lock:
        await rt.db.commit(grants=grants)
    await grant(rt, user.id, [keys[410]], "read_only")
    await grant(rt, user.id, [keys[411]], "block")
    policy.rebuild(rt)

    def counts(runtime):
        return [
            sum(permitted(runtime, actor, runtime.catalog.live(e), level) for e in keys) for level in [1, 2]
        ]

    assert counts(rt) == [411, 2]
    preview = await console.prepare(rt, user, {"everyday": True, "adopt_existing": True})
    assert preview["controls"] == 409 and preview["denied"] == 2, preview
    assert counts(rt) == [411, 2]
    await console.apply(rt, user, preview["token"])
    assert counts(rt) == [412, 411]
    await h.config_entries.async_reload(entry.entry_id)
    current = entry.runtime_data
    assert current.settings["adopt_existing"] and counts(current) == [412, 411]
    assert not permitted(current, actor, current.catalog.live(keys[410]), 2)
    assert not permitted(current, actor, current.catalog.live(keys[411]), 1)


@pytest.mark.parametrize(("size", "platform"), [(2, "matter"), (4, "mqtt"), (6, "zha")])
async def test_power_groups_different_sizes(installed, size, platform):
    from homeassistant.core import Context

    from custom_components.friday_local import admin, console, relations
    from custom_components.friday_local.access import identify

    h, entry, user = installed
    rt = entry.runtime_data
    lamps = [create(h, "light", f"lamp_{n}", f"Opal {n}", "Atrium", platform=platform) for n in range(size)]
    supply = create(h, "switch", "rail", "Strompfad", platform="esphome")
    await rt.catalog.rebuild()
    await grant(rt, user.id, lamps, "control")
    plan = await admin.prepare(rt, user.id, "selected", "control", [supply], purpose="lighting")
    await admin.apply(rt, user.id, plan["token"])
    actor = await identify(rt, Context(user_id=user.id), None, None)

    async def commit(**params):
        preview = await relations.edit(rt, actor, "relation_preview", params, "", console.version(rt))
        await relations.edit(rt, actor, "relation_commit", {}, preview["token"], "")
        return preview["id"]

    group = await commit(type="group", name="Kristall", members=lamps)
    link = await commit(type="requires_power", name="Nordkreis", supply=supply, members=[group])
    calls = []
    bind(h, "light", "turn_on turn_off", calls)
    bind(h, "switch", "turn_on turn_off", calls)
    ask = dialogue(installed)
    await ask("Schalte Kristall ein")
    assert not calls
    await commit(type="authorize", id=link)
    line = await ask("Schalte Kristall ein")
    assert len(calls) == size + 1 and calls[0][:2] == ("turn_on", supply), line
    assert sorted(x[1] for x in calls[1:]) == sorted(lamps)
    await ask("Schalte Kristall aus")
    assert len(calls) == size * 2 + 1 and all(x[0] == "turn_off" and x[1] in lamps for x in calls[-size:])
    assert h.states.get(supply).state == "on" and not rt.provider.calls
