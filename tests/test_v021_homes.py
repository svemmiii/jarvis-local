"""Eight isolated HA homes with different inventories, languages and fault patterns."""

import asyncio
import json
from datetime import UTC, datetime, timedelta
from unittest.mock import patch

import pytest
from homeassistant.auth.const import GROUP_ID_USER
from homeassistant.components import conversation
from homeassistant.components.media_player.const import MediaPlayerEntityFeature as Media
from homeassistant.core import Context
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.util.dt import get_default_time_zone
from test_household import create, grant
from test_v014 import bind
from test_v020 import fixture_device
from test_v021_sources import start

from custom_components.friday_local import admin, console, equipment, relations
from custom_components.friday_local.access import identify, permitted
from custom_components.friday_local.panel_tools import list_rows


async def converse(h, entry, owner, lang, raw, cid):
    eid = er.async_get(h).async_get_entity_id("conversation", "friday_local", entry.entry_id)
    response = await conversation.async_converse(h, raw, cid, Context(user_id=owner.id), lang, eid)
    return response.response.speech["plain"]["speech"]


HOMES = [
    ("single", 30, 1, "de", "mqtt", "recorder"),
    ("family", 300, 4, "en", "zha", "recorder"),
    ("protocols", 156, 3, "de", "matter", "recorder"),
    ("two_places", 120, 2, "en", "shelly", "recorder"),
    ("unnamed", 87, 2, "de", "esphome", "recorder"),
    ("offline_model", 65, 1, "en", "zwave_js", "recorder"),
    ("large", 3000, 3, "de", "knx", None),
    ("faults", 10000, 4, "en", "deconz", None),
]


@pytest.mark.parametrize("kind,size,residents,lang,platform,installed", HOMES, indirect=["installed"])
async def test_installations(kind, size, residents, lang, platform, installed):
    h, entry, owner = installed
    rt = entry.runtime_data
    recorder = await start(h) if size < 1000 else None
    rt.settings.update(language=lang, everyday=True, adopt_existing=True)
    family = [owner] + [
        await h.auth.async_create_user(f"Account {n}", group_ids=[GROUP_ID_USER])
        for n in range(1, residents)
    ]
    _, personal = await fixture_device(h, owner.id, "Larch", "Phone", "49")
    if residents > 1:
        _, peer = await fixture_device(h, family[-1].id, "Cedar", "Tablet", "84")
    reg = er.async_get(h)
    log = []
    for domain in ("light", "switch", "fan"):
        bind(h, domain, "turn_on turn_off", log)
    bind(h, "media_player", "volume_up volume_down", log)
    place = "Lounge" if kind != "unnamed" else ""
    lamps = [
        create(
            h, "light", f"lamp_{n}", "Halo" if kind == "unnamed" else f"Orbis {n}", place, platform=platform
        )
        for n in range(2 if size in (30, 87) else 4 if residents < 4 else 6)
    ]
    fan = create(h, "fan", "native_fan", "Vento", place, platform=platform)
    switches = [
        create(h, "switch", f"coil_{n}", label, place, platform=platform)
        for n, label in enumerate(["Lyra", "Aero"])
    ]
    media = create(
        h,
        "media_player",
        "audio",
        "Sonata",
        place,
        kind="speaker",
        value="playing",
        attrs={"supported_features": Media.VOLUME_STEP, "volume_level": 0.4},
        platform=platform,
    )
    for n, key in enumerate([*lamps, fan, *switches, media]):
        device = dr.async_get(h).async_get_or_create(
            config_entry_id=entry.entry_id,
            identifiers={(platform, "unit" + str(n))},
            manufacturer="Lab " + platform,
        )
        reg.async_update_entity(key, device_id=device.id)
    locked = create(h, "light", "private", "Studio West", place, platform=platform)
    with patch.object(er, "utcnow", return_value=datetime.now(UTC) - timedelta(days=4)):
        air = reg.async_get_or_create(
            "sensor",
            platform,
            "reading_air",
            original_name="Fjord",
            original_device_class="temperature",
            unit_of_measurement="°C",
        ).entity_id
    midnight = datetime.now(get_default_time_zone()).replace(hour=0, minute=0, second=0, microsecond=0)
    for hrs, v in [(26, "16"), (12, "26")]:
        h.states.async_set(
            air,
            v,
            dict(device_class="temperature", unit_of_measurement="°C"),
            timestamp=(midnight - timedelta(hours=hrs)).timestamp(),
        )
    if recorder:
        await recorder.async_block_till_done()
    await rt.catalog.rebuild()
    for i in range(size - len(rt.catalog.items)):
        if i % 150 == 0:
            await asyncio.sleep(0)
        site = "Nebenhaus" if i % 2 and kind == "two_places" else place
        value = ("unavailable" if i % 3 == 0 else "unknown") if kind == "faults" else str(i)
        create(
            h,
            "sensor",
            f"load_meter_{i}",
            f"Watt {i}" if kind != "unnamed" else "Meter",
            site,
            "power",
            "W",
            value,
            platform=("matter", "zha", "mqtt")[i % 3] if kind == "protocols" else platform,
        )
    await rt.catalog.rebuild()
    assert len(rt.catalog.items) == size and not rt.catalog.over_limit
    for keys, purpose in [
        (lamps, "lighting"),
        ([switches[0]], "lighting"),
        ([switches[1], fan], "comfort_fan"),
        ([media], "media"),
    ]:
        plan = await admin.prepare(rt, owner.id, "selected", "control", keys, purpose=purpose)
        await admin.apply(rt, owner.id, plan["token"])
    await grant(rt, owner.id, [locked], "block")
    await grant(rt, owner.id, [air], "read_only")
    owner_actor = await identify(rt, Context(user_id=owner.id), None, None)
    for person in family:
        actor = await identify(rt, Context(user_id=person.id), None, None)
        assert not permitted(rt, actor, rt.catalog.items[locked], 1)
        assert permitted(rt, actor, rt.catalog.items[personal[0]], 1) == (person == owner)
        if residents > 1:
            assert permitted(rt, actor, rt.catalog.items[peer[0]], 1) == (person == family[-1])
    changes = {"type": "group", "name": "Solana", "members": lamps}
    p = await relations.edit(rt, owner_actor, "relation_preview", changes, "", console.version(rt))
    await relations.edit(rt, owner_actor, "relation_commit", {}, p["token"], "")
    assert equipment.function(rt.catalog.items[switches[1]], rt.db.grants[switches[1]]) == "comfort_fan"
    for phrase, keys, action in [
        ("Schalte Solana ein" if lang == "de" else "Turn on Solana", lamps, "turn_on"),
        ("Schalte Lyra ein" if lang == "de" else "Turn Lyra on", [switches[0]], "turn_on"),
        ("Schalte Aero ein" if lang == "de" else "Turn on Aero", [switches[1]], "turn_on"),
        ("Schalte Vento ein" if lang == "de" else "Turn Vento on", [fan], "turn_on"),
        ("Mach Sonata leiser" if lang == "de" else "Turn Sonata down", [media], "volume_down"),
    ]:
        before = len(log)
        line = await converse(h, entry, owner, lang, phrase, "home" + str(before))
        assert [x[:2] for x in log[before:]] == [(action, k) for k in keys], (phrase, line, log[before:])
    before = len(log)
    await converse(
        h,
        entry,
        owner,
        lang,
        "Schalte Studio West ein" if lang == "de" else "Switch on Studio West",
        "denied",
    )
    assert len(log) == before
    if recorder:
        result = await rt.recorder.read(
            owner_actor,
            rt.catalog.items[air],
            [(midnight.timestamp() - 86400, midnight.timestamp())],
            "mean",
            None,
        )
        assert result[0].value == pytest.approx(21, abs=0.01)
    rows = await list_rows(rt, admin.describe, owner_actor)
    assert len(rows) == size and admin.rights_summary(rt, rows)["controllable_devices"] == len(lamps) + 4
    assert not rt.provider.calls
    print(
        "MATRIX021",
        json.dumps(
            dict(
                size=size,
                profile=kind,
                lang=lang,
                users=residents,
                platform=platform,
                services=len(log),
                recorder=bool(recorder),
            )
        ),
    )
