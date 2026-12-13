"""Additional development trials. Separate from frozen language scores and routine CI."""

import json
from time import time
from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.auth.const import GROUP_ID_USER
from homeassistant.helpers import entity_registry as er
from test_household import create, grant
from test_v014 import bind
from test_v021_homes import converse

from custom_components.friday_local import encyclopedia, plans

# Diverse fixture metadata, without depending on the real device integrations.
FIXTURES = [
    ("de", "Laterne", "Nusslicht", "Werkraum", "mqtt", True, 26),
    ("de", "Bordlampe", "Kiesel", "Kajüte", "shelly", False, 37),
    ("de", "Sternlicht", "Fensterspot", "Wintergarten", "matter", True, 54),
    ("de", "Holzleiste", "Lesespots", "Musikraum", "knx", True, 63),
    ("de", "Staffelei", "Farbpunkt", "Zeichensaal", "zha", False, 78),
    ("de", "Spirale", "Wendel", "Treppenhaus", "esphome", True, 81),
    ("en", "Orchid", "Wall lamp", "Drawing Room", "zwave_js", True, 48),
    ("en", "Saffron", "Tower", "Pantry", "deconz", False, 57),
]


@pytest.mark.parametrize("index", range(len(FIXTURES)))
async def test_device_journey(installed, index, monkeypatch):
    h, entry, user = installed
    rt = entry.runtime_data
    lang, name, alias, area, platform, color, percent = FIXTURES[index]
    cid = f"verify-{index}"
    rt.settings.update(
        language=lang,
        everyday=True,
        jobs=True,
        research_enabled=True,
        local_url="http://127.0.0.1" if index % 2 == 0 else "",
        local_model="fixture",
        diagnostic_trace=True,
    )
    rt.provider.request = AsyncMock(side_effect=AssertionError("unexpected inference"))
    lookup = AsyncMock(side_effect=AssertionError("unexpected network"))
    monkeypatch.setattr(encyclopedia, "lookup", lookup)
    peer = await h.auth.async_create_user("Guest", group_ids=[GROUP_ID_USER])
    attrs = {"supported_color_modes": ["color_temp"] if color else ["brightness"], "brightness": 130}
    if color:
        attrs.update(min_color_temp_kelvin=2200, max_color_temp_kelvin=5200, color_temp_kelvin=3600)
    lamp = create(h, "light", f"trial_{index}_lamp", name, area, attrs=attrs, platform=platform)
    er.async_get(h).async_update_entity(lamp, aliases={alias})
    denied = create(h, "light", f"trial_{index}_aux", name + " Plus", area, attrs=attrs, platform=platform)
    await rt.catalog.rebuild()
    await grant(rt, user.id, [lamp], "control")
    await grant(rt, user.id, [denied], "block")
    log = []
    bind(h, "light", "turn_on turn_off toggle", log)
    spoken = []

    async def ask(de, en, as_user=user):
        q = de if lang == "de" else en
        line = await converse(h, entry, as_user, lang, q, cid)
        spoken.append(q)
        await h.async_block_till_done()
        return line

    answer = await ask(f"Schalte {alias} ein", f"Turn on {alias}")
    assert len(log) == 1 and log[-1][:2] == ("turn_on", lamp), answer
    answer = await ask(f"Mach sie auf {percent} Prozent", f"Set it to {percent} percent")
    assert len(log) == 2 and log[-1][3] == {"entity_id": lamp, "brightness_pct": percent}, answer
    answer = await ask("Noch ein wenig wärmer", "A little warmer")
    if color:
        assert len(log) == 3 and log[-1][3] == {"entity_id": lamp, "color_temp_kelvin": 3450}, answer
    else:
        assert len(log) == 2, answer
    before = list(log)
    await ask(f"Schalte {name} Plus aus", f"Turn off {name} Plus")
    await ask(f"Schalte {name} ni cht aus", f"Do not switch {name} off")
    await ask(f"Schalte {name} aus?", f"Turn off {name}?")
    assert before == log
    answer = await ask(f"Schalte {lamp} aus", f"Turn off {lamp}")
    assert len(log) == len(before) + 1 and log[-1][:2] == ("turn_off", lamp), answer
    before = list(log)
    start = time()
    minute = index + 2
    answer = await ask(
        f"Schalte {name} in {minute} Minuten wieder ein", f"Turn on {name} in {minute} minutes"
    )
    assert len(rt.planner.tasks) == 1 and log == before, answer
    ((key, plan),) = rt.planner.tasks.items()
    assert plan["owner"] == user.id and plan["entity"] == lamp and plan["action"] == "on"
    assert start + 60 * minute <= plan["due"] <= time() + 60 * minute
    await ask("Storniere den Plan", "Cancel the plan", peer)
    assert key in rt.planner.tasks and log == before
    await ask("Brich den geplanten Schaltauftrag nicht ab", "Do not cancel that plan")
    assert key in rt.planner.tasks and log == before
    await ask("Storniere den Schaltauftrag", "Cancel the scheduled action")
    assert not rt.planner.tasks and rt.journal.data["receipts"][key]["status"] == "cancelled"
    with patch.object(plans, "time", return_value=plan["due"] + 0.1):
        await rt.planner.execute(key)
        await rt.planner.restore()
        await h.async_block_till_done()
    await grant(rt, user.id, [lamp], "block")
    await ask(f"Schalte {alias} an", f"Turn on {alias}")
    assert log == before and not rt.db.jobs and not rt.planner.tasks
    assert h.states.is_state(lamp, "off") and h.states.is_state(denied, "off")
    rt.provider.request.assert_not_awaited()
    lookup.assert_not_awaited()
    print(
        "JOURNEY07 "
        + json.dumps(
            dict(
                index=index,
                language=lang,
                platform=platform,
                color=color,
                percent=percent,
                turns=len(spoken),
                dispatch=len(log),
                model=rt.provider.request.await_count,
                web=lookup.await_count,
                status="passed",
            )
        )
    )
