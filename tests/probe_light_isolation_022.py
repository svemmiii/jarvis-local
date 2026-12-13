"""X02, X05, X07, X10. Parallel conversations with deliberately crossed answers.

All targets and expected actions are defined by the fixture. The assertions use
the HA service log and live state, independent of FRIDAY's intent or reply text.
"""

import asyncio
import json
from collections import Counter

import pytest
from test_household import create, grant, say
from test_v014 import bind

HOMES = (
    ("Kiesel", "Kiesellicht", ("Kaminzimmer", "Leseraum", "Anbau", "Werkraum")),
    ("Bambus", "Bambusbogen", ("Fliederzimmer", "Wohnküche", "Atelier", "Bad")),
    ("Saturn", "Saturnring", ("Musikraum", "Klavierzimmer", "Foyer", "Vorraum")),
    ("Lilie", "Lilienblüte", ("Südflügel", "Nordflügel", "Gästestube", "Dachraum")),
)


@pytest.mark.parametrize("index", range(len(HOMES)))
@pytest.mark.parametrize("reverse", [False, True])
async def test_two_independent_questions(installed, index, reverse):
    hass, entry, owner = installed
    rt = entry.runtime_data
    first, second, areas = HOMES[index]
    lamps = [
        create(hass, "light", f"sconce_{n}", name, room, attrs={"supported_color_modes": ["brightness"]})
        for n, (name, room) in enumerate(zip((first, first, second, second), areas, strict=True))
    ]
    blocked = create(hass, "light", "hidden", second + " Plus", areas[3])
    await rt.catalog.rebuild()
    await grant(rt, owner.id, lamps, "control")
    await grant(rt, owner.id, [blocked], "block")
    calls = []
    bind(hass, "light", "turn_on turn_off", calls)
    turns = 0

    async def both(left, right):
        nonlocal turns
        turns += 2
        requests = [
            say(hass, entry, owner.id, left, "west"),
            say(hass, entry, owner.id, right, "east"),
        ]
        if reverse:
            requests.reverse()
        replies = await asyncio.gather(*requests)
        return list(reversed(replies)) if reverse else replies

    prompts = await both(f"Schalte {first} ein", f"Schalte {second} ein")
    for pos, (text, _) in enumerate(prompts):
        assert all(area in text for area in areas[2 * pos : 2 * pos + 2]), text
        assert second + " Plus" not in text
    assert not calls
    # Real lights, but each answer belongs to the OTHER conversation.
    await both(f"Nimm die im {areas[2]}", f"Nimm die im {areas[1]}")
    assert not calls
    await both(f"Ich meine die im {areas[1]}", f"Nimm die im {areas[2]}")
    expected = Counter([("turn_on", lamps[1]), ("turn_on", lamps[2])])
    assert Counter(row[:2] for row in calls) == expected
    await both("Mach sie mir 33 Prozent hell", "Stell sie jetzt auf 76 Prozent ein")
    assert len(calls) == 4
    assert {(c[1], c[3].get("brightness_pct")) for c in calls[2:]} == {(lamps[1], 33), (lamps[2], 76)}
    assert all(hass.states.is_state(e, "off") for e in [lamps[0], lamps[3], blocked])
    await both("Mach sie für mich wieder aus", "Mach sie für mich wieder aus")
    assert len(calls) == 6 and {c[:2] for c in calls[4:]} == {
        ("turn_off", lamps[1]),
        ("turn_off", lamps[2]),
    }
    await both(f"Nimm die im {areas[1]}", f"Nimm die im {areas[2]}")
    assert len(calls) == 6 and all(hass.states.is_state(e, "off") for e in [*lamps, blocked])
    assert not rt.db.jobs and not rt.planner.tasks and not rt.provider.calls
    print("PAIR18", json.dumps(dict(home=index, reverse=reverse, turns=turns, calls=len(calls), blocked=0)))
