"""Complete room instructions, non-actionable alternatives and live state after a change."""

from unittest.mock import patch

import pytest
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import entity_registry as er
from test_household import create, grant, say
from test_v022_interpreter import selection
from test_v022_unit_dialog import session
from test_v023_framed_light import setup
from test_v023_meaning import ON, server

from custom_components.friday_local import admin, live_questions, router

ROOM = "Mach bitte im Arbeitszimmer das Licht an."


@pytest.mark.parametrize("domain", ["light", "switch"])
@pytest.mark.parametrize(
    "order, question",
    [
        (ROOM, "Ist es denn jetzt eingeschaltet?"),
        ("Schalte im Arbeitszimmer das Licht ein!", "Ist das Licht gerade noch an?"),
        ("Bitte knips in dem Arbeitszimmer Licht an.", "Ist sie denn schon wieder ausgeschaltet?"),
    ],
)
async def test_live_room(installed, domain, order, question):
    rt, eid, calls, ask = await setup(installed, domain=domain)
    request = server(rt, selection(ON))
    assert "eingeschaltet" in await ask(order)
    rt.hass.states.async_set(eid, "off", dict(rt.hass.states.get(eid).attributes))
    assert "ausgeschaltet" in await ask(question)
    assert [row[:2] for row in calls] == [("turn_on", eid)]
    assert not request.called and not rt.paid.calls and not rt.planner.tasks


@pytest.mark.parametrize(
    "variant",
    ["second", "blocked", "group", "alias", "literal", "role", "read_only", "reload", "race"],
)
async def test_no_room_guess(installed, variant):
    h, _, owner = installed
    rt, eid, calls, ask = await setup(installed, purpose="decoration" if variant == "role" else "lighting")
    request = server(rt, selection(ON))
    if variant in {"second", "blocked", "reload"}:
        other = create(h, "light", "wall", "Wand", "Arbeitszimmer")
        if variant != "reload":
            await rt.catalog.rebuild()
        if variant == "blocked":
            await grant(rt, owner.id, [other], "block")
        if variant == "reload":
            rt.catalog.changed()
    elif variant == "group":
        h.states.async_set(eid, "off", {"entity_id": ["light.one", "light.two"]})
    elif variant == "alias":
        areas = ar.async_get(h)
        areas.async_update(areas.async_get_or_create("Werkstatt").id, aliases={"Arbeitszimmer"})
        await rt.catalog.rebuild()
    elif variant == "literal":
        create(h, "light", "named", "Arbeitszimmer", "Keller")
        await rt.catalog.rebuild()
    elif variant == "read_only":
        await grant(rt, owner.id, [eid], "read_only")
    original = router.search_items

    async def iterate(items):
        async for item in original(items):
            yield item
        if variant == "race":
            rt.catalog.changed()

    with patch.object(router, "search_items", iterate):
        reply = await ask(ROOM)
    answer = await ask("Ja")
    assert not calls and h.states.is_state(eid, "off"), (reply, answer)
    assert not request.called and not rt.paid.calls and not rt.planner.tasks


@pytest.mark.parametrize(
    "line",
    [
        "Mach bitte im Arbeitszimer das Licht an.",
        "Mach bitte im Arbeitszimmer das Licht nicht an.",
        "Mach im Arbeitszimmer das Licht an oder aus.",
        "Mach im Arbeitszimmer das Licht morgen an.",
        "Mach bitte im Arbeitszimmer das Licht an?",
        "„Mach bitte im Arbeitszimmer das Licht an.“",
        "Mach bitte im Arbeitszimmer und im Bad das Licht an.",
        "Mach bitte im Arbeitszimmer das Licht an, wenn ich gehe.",
    ],
)
async def test_no_repaired_or_conditional_order(installed, line):
    rt, eid, calls, ask = await setup(installed)
    before = await ask(line)
    reply = await ask("Ja")
    assert not calls and rt.hass.states.is_state(eid, "off"), (before, reply)
    assert not rt.db.jobs and not rt.planner.tasks


@pytest.mark.parametrize("direction", ["an oder lieber aus", "aus oder doch ein", "ein oder aus"])
async def test_direction_is_not_a_preview(installed, direction):
    rt, eid, calls, ask = await setup(installed)
    reply = await ask(f"Soll das Leselicht {direction}?")
    assert "an oder aus" in reply, reply
    assert not session(installed, "framed").pending
    await ask("Ja")
    assert not calls and rt.hass.states.is_state(eid, "off")


@pytest.mark.parametrize("order", ["Mach es wieder aus.", "Schalte sie jetzt aus.", "Und es ausschalten"])
async def test_rights_change_explained_once(installed, order):
    rt, eid, calls, ask = await setup(installed)
    assert "eingeschaltet" in await ask(ROOM)
    await grant(rt, installed[2].id, [eid], "revoke")
    result = await ask(order)
    assert "Freigaben" in result and "Leselicht" not in result, result
    dialog = session(installed, "framed")
    assert not dialog.pending and not dialog.ids and not dialog.recall("control")
    assert "Freigaben" not in await ask(order)
    await ask("Ja")
    assert len(calls) == 1 and rt.hass.states.is_state(eid, "on")


@pytest.mark.parametrize(
    "word,room,typo,kind,unit,values",
    [
        ("das CO₂", "Wohnzimmer", "Wohnzimer", "carbon_dioxide", "ppm", ("743", "861")),
        ("der CO2-Wert", "Atelier", "Atleier", "carbon_dioxide", "ppm", ("699", "765")),
        ("die Luftfeuchtigkeit", "Gästezimmer", "Gästezimer", "humidity", "%", ("58", "62")),
        ("die Temperatur", "Arbeitsraum", "Arbetisraum", "temperature", "°C", ("19", "23")),
    ],
)
@pytest.mark.parametrize(
    "follow", ["Und wie ist der Wert inzwischen?", "Und wie ist denn der Messwert mittlerweile?"]
)
async def test_only_fresh_readings(installed, word, room, typo, kind, unit, values, follow):
    h, entry, owner = installed
    rt = entry.runtime_data
    eid = create(h, "sensor", "reading", "Raumklima", room, kind, unit, values[0])
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [eid], "read_only")
    request = server(rt, selection(ON))

    async def ask(text, cid="chat14"):
        return (await say(h, entry, owner.id, text, cid))[0]

    question = f"Wie hoch ist {word} im {typo}?"
    result = await ask(question)
    assert values[0] in result and room in result, result
    h.states.async_set(eid, values[1], dict(h.states.get(eid).attributes))
    assert values[1] not in await ask(follow, "elsewhere")
    assert values[1] in await ask(follow)
    await grant(rt, owner.id, [eid], "block")
    for line in (follow, question):
        text = await ask(line)
        assert not any(v in text for v in (*values, "Raumklima"))
    assert not request.called and not rt.paid.calls and not rt.db.jobs and not rt.planner.tasks


@pytest.mark.parametrize("conflict", ["tie", "digit", "substitution", "label", "alias"])
async def test_no_risky_room_edits(installed, conflict):
    h, entry, owner = installed
    rt = entry.runtime_data
    name = "Wohnzimer"
    room = "Wohnzimmer"
    if conflict == "digit":
        room = "Wohnzimer2"
    if conflict == "substitution":
        room = "Wohnzimen"
    if conflict == "tie":
        create(h, "sensor", "other", "Raumluft", "Wohnziemr", "carbon_dioxide", "ppm", "934")
    if conflict == "label":
        create(h, "light", "other", name, "Keller")
    if conflict == "alias":
        areas = ar.async_get(h)
        areas.async_update(areas.async_get_or_create("Bad").id, aliases={"Wohnzimmer"})
    eid = create(h, "sensor", "test", "Raumklima", room, "carbon_dioxide", "ppm", "701")
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [eid], "read_only")
    result = (await say(h, entry, owner.id, f"Wie hoch ist das CO2 im {name}?", "chat14"))[0]
    assert not any(v in result for v in ("701", "934", "Raumklima")), result
    assert not rt.provider.calls and not rt.paid.calls


def test_literal_room_precedes_another_spelling():
    rooms = {"Wohnzimmer": (), "Büro": ("Wohnzimer",)}
    assert live_questions._metric_room("wie hoch ist das co2 im wohnzimer", rooms, {}) is None


@pytest.mark.parametrize("change", ["new_lamp", "revoke", "new_alias", "move", "other_user"])
async def test_real_registry_changes_before_selection(installed, change):
    h, _, owner = installed
    rt, eid, calls, ask = await setup(installed)
    areas = ar.async_get(h)
    registry = er.async_get(h)
    await h.async_block_till_done()
    await rt.catalog.rebuild()
    assert rt.catalog.selection_ready
    if change == "new_lamp":
        create(h, "light", "second", "Nebenlicht", "Arbeitszimmer")
    elif change == "move":
        new = areas.async_get_or_create("Werkstatt")
        registry.async_update_entity(eid, area_id=new.id)
    elif change == "revoke":
        await grant(rt, owner.id, [eid], "block")
    elif change == "new_alias":
        other = create(h, "light", "second", "Nebenlicht", "Keller")
        registry.async_update_entity(other, aliases={"Arbeitszimmer"})
    else:
        await say(h, installed[1], "unknown-user", ROOM, "framed")
        assert not calls and h.states.is_state(eid, "off")
        return
    await h.async_block_till_done()
    result = await ask(ROOM)
    await ask("Ja")
    assert not calls and h.states.is_state(eid, "off"), result


@pytest.mark.parametrize("room", ["Werkstatt", "Alten Werkstatt", "Bücherei"])
async def test_exact_area_alias(installed, room):
    rt, eid, calls, ask = await setup(installed)
    areas = ar.async_get(rt.hass)
    entry = areas.async_get_or_create("Arbeitszimmer")
    areas.async_update(entry.id, aliases={room})
    await rt.hass.async_block_till_done()
    await rt.catalog.rebuild()
    await grant(rt, installed[2].id, [eid], "revoke")
    plan = await admin.prepare(rt, installed[2].id, "selected", "control", [eid], purpose="lighting")
    await admin.apply(rt, installed[2].id, plan["token"])
    result = await ask(f"Schalte in der {room} das Licht ein.")
    assert [row[:2] for row in calls] == [("turn_on", eid)], result
