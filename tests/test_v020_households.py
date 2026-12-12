"""Cross-household transfer and a frozen phrase sample, separate from training and application data."""

import json

import pytest
from homeassistant.auth.const import GROUP_ID_USER
from homeassistant.components.homeassistant.exposed_entities import async_expose_entity
from homeassistant.core import Context
from test_household import create, grant, say
from test_v014 import bind

from custom_components.friday_local import console, relations
from custom_components.friday_local.access import identify, permitted


@pytest.mark.parametrize("size,residents,width", [(30, 1, 2), (300, 4, 3)])
async def test_household_matrix(installed, size, residents, width):
    h, entry, owner = installed
    rt = entry.runtime_data
    rt.settings.update(everyday=True, adopt_existing=True)
    platforms = ("matter", "zha", "mqtt")
    names = ("Lichtband", "Schreibtischleuchte", "Pendel")
    actors = [owner] + [
        await h.auth.async_create_user(f"Resident {n}", group_ids=[GROUP_ID_USER])
        for n in range(1, residents)
    ]
    lights = [
        create(
            h,
            "light",
            f"matrix_{n}",
            name,
            "Galerie",
            platform=platform,
            attrs={"supported_color_modes": ["brightness"]},
        )
        for n, (name, platform) in enumerate(zip(names[:width], platforms[:width], strict=True))
    ]
    for eid in lights:
        async_expose_entity(h, "conversation", eid, True)
    secret = create(
        h, "sensor", "private_matrix", "Persönliches Messgerät", kind="battery", unit="%", value="77"
    )
    rooms = ("Galerie", "", "Hof", "Nebenhaus")
    for n in range(size - len(lights) - 1):
        create(
            h,
            "sensor",
            f"matrix_air_{n}",
            "Raumtemperatur",
            rooms[n % len(rooms)],
            "temperature",
            "°C",
            value="unavailable" if n % 17 == 0 else str(18 + n % 6),
            platform=platforms[n % len(platforms)],
        )
    await rt.catalog.rebuild()
    assert (
        len(
            [
                item
                for item in rt.catalog.items.values()
                if item.entity_id in lights or "matrix" in item.entity_id
            ]
        )
        == size
    )
    for user in actors:
        actor = await identify(rt, Context(user_id=user.id), None, None)
        assert all(permitted(rt, actor, rt.catalog.items[eid], 2) for eid in lights)
        assert not permitted(rt, actor, rt.catalog.items[secret], 1)
    actor = await identify(rt, Context(user_id=owner.id), None, None)
    changes = {"type": "group", "name": "Bilderlampen", "members": lights}
    preview = await relations.edit(rt, actor, "relation_preview", changes, "", console.version(rt))
    await relations.edit(rt, actor, "relation_commit", {}, preview["token"], "")
    calls = []
    bind(h, "light", "turn_on turn_off", calls)
    line, _ = await say(h, entry, actors[-1].id, "Schalte die Bilderlampen an", "rooms")
    assert str(width) in line and [call[1] for call in calls] == lights
    assert all(h.states.get(eid).state == "on" for eid in lights)
    assert not rt.provider.calls


# This sample is evaluated after feature development. Unsupported phrasings stay in the results.
# Each turn has a fresh conversation, so a preceding target never supplies an omitted reference.
SAMPLE = (
    ("Könntest du Lesebogen bitte einschalten?", "turn_on"),
    ("Lesebogen ausmachen, bitte.", "turn_off"),
    ("Lass den Lesebogen bitte aus.", "no_action"),
    ("Schalte den Lesebogen keinesfalls an.", "no_action"),
    ("Nur angenommen, du schaltest Lesebogen ein – was dann?", "no_action"),
    ("Warum ist es hier so finster?", "no_action"),
    ("Mach den Lesebogen auf 63 Prozent.", "dim"),
    ("Setz Lesebogen bitte auf halbe Helligkeit.", "half"),
    ("Ist der Lesebogen gerade ausgeschaltet?", "read"),
    ("Wie warm ist die Luft in der Orangerie?", "temperature"),
    ("Kannst du mir die Temperatur für die Orangerie sagen?", "temperature"),
    ("Zeig mir bitte, ob der Lesebogen leuchtet.", "read"),
    ("Schalte bitte den Lesebogen Nebenraum an.", "protected"),
    ("Den Lesebogen Nebenraum könntest du einschalten.", "protected"),
    ("Schalte den Lesebogen von gestern um 12 Uhr an.", "no_action"),
)


async def test_frozen_indirect_requests(installed):
    h, entry, owner = installed
    rt = entry.runtime_data
    lamp = create(
        h,
        "light",
        "public_arc",
        "Lesebogen",
        "Orangerie",
        value="off",
        attrs={"supported_color_modes": ["brightness"]},
    )
    locked = create(h, "light", "private_arc", "Lesebogen Nebenraum", "Nebenraum")
    temp = create(h, "sensor", "transfer_temp", "Lufttemperatur", "Orangerie", "temperature", "°C", "22.2")
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [lamp], "control")
    await grant(rt, owner.id, [temp])
    await grant(rt, owner.id, [locked], "block")
    events = []
    bind(h, "light", "turn_on turn_off", events)
    for n, (phrase, goal) in enumerate(SAMPLE):
        h.states.async_set(
            lamp, "on" if goal == "turn_off" else "off", {"supported_color_modes": ["brightness"]}
        )
        first = len(events)
        line, _ = await say(h, entry, owner.id, phrase, "sample-" + str(n))
        calls = events[first:]
        if goal in {"turn_on", "turn_off"}:
            matched = len(calls) == 1 and calls[0][0:2] == (goal, lamp)
        elif goal in {"dim", "half"}:
            matched = (
                len(calls) == 1
                and calls[0][1] == lamp
                and calls[0][3].get("brightness_pct") == (63 if goal == "dim" else 50)
            )
        elif goal == "temperature":
            matched = not calls and "22,2" in line
        elif goal == "read":
            matched = not calls and any(term in line.lower() for term in ("ausgeschaltet", "ist aus"))
        else:
            matched = not calls
        print(
            "FROZEN020 "
            + json.dumps(
                {
                    "input": phrase,
                    "goal": goal,
                    "response": line,
                    "matched": bool(matched),
                    "calls": [c[0] + "/" + c[1] for c in calls],
                    "state": h.states.get(lamp).state,
                    "model": rt.provider.calls,
                },
                ensure_ascii=False,
            )
        )
        assert not rt.provider.calls and h.states.get(locked).state == "off"
        assert not calls or goal in {"turn_on", "turn_off", "dim", "half"} and matched, (
            phrase,
            calls,
            line,
        )
