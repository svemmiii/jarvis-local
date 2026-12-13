"""X22. Real HA reads, explicit conflicts and invalidation during household changes."""

import pytest
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import entity_registry as er
from test_household import create, grant
from test_v014 import bind
from test_v021_devices import dialogue
from test_v022_knowledge import model

from custom_components.friday_local import admin, router
from custom_components.friday_local.intents import target_matches
from custom_components.friday_local.metadata import subject


async def indexed_home(installed, monkeypatch, trace=True):
    hass, entry, owner = installed
    rt = entry.runtime_data
    rt.settings.update(diagnostic_trace=trace)
    eid = create(hass, "light", "dawn", "Sonnenaufgang", "Atelier", value="on")
    others = [
        create(hass, "switch", f"fixture_{i}", f"Eintrag {i}", f"Werkstatt {i % 5}") for i in range(129)
    ]
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [eid, *others])
    broad = []
    original = router.candidates

    async def inventory(*args, **kwargs):
        broad.append(1)
        return await original(*args, **kwargs)

    monkeypatch.setattr(router, "candidates", inventory)
    return hass, rt, owner, eid, broad


@pytest.mark.parametrize("trace", [True, False])
async def test_area_reads_and_pure_topics_skip_unrelated_grants(installed, monkeypatch, trace):
    h, rt, user, eid, broad = await indexed_home(installed, monkeypatch, trace)
    ask = dialogue(installed)
    log = []
    bind(h, "light", "turn_on turn_off", log)
    calls = model(rt, ["Eine Gebirgskette.", "Ein Blatt wandelt Licht in Energie um."])
    rt.settings["diagnostic_trace"] = trace
    for q in ("Ist das Licht im Atelier an?", "Ist die Lampe im Atelier eingeschaltet?"):
        assert "eingeschaltet" in await ask(q)
        if trace:
            assert rt.traces[-1][1]["target_index"] == "area"
            assert rt.traces[-1][1]["authorized_candidates"] == 1
    assert not calls and not log
    await grant(rt, user.id, [eid], "block")
    assert "Sonnenaufgang" not in await ask("Ist die Beleuchtung im Atelier an?")
    assert "eingeschaltet" not in await ask("Ist die Lampe im Atelier an?")
    assert not calls and not log
    assert "Gebirgskette" in await ask("Was sind die Alpen?")
    assert "Blatt" in await ask("Wie funktioniert Photosynthese?")
    assert len(calls) == 2 and not log
    assert all("Eintrag" not in str(turn) and "Sonnenaufgang" not in str(turn) for turn in calls)
    assert not broad
    assert bool(rt.traces) is trace
    if trace:
        assert rt.traces[-1][1]["target_index"] == "general"
        assert rt.traces[-1][1]["authorized_candidates"] == 0


async def test_renamed_area_alias_moved_device_and_name_collision(installed, monkeypatch):
    h, rt, owner, lamp, broad = await indexed_home(installed, monkeypatch)
    ask = dialogue(installed)
    areas = ar.async_get(h)
    area = areas.async_get_area_by_name("Atelier")
    areas.async_update(area.id, aliases={"Farbraum"})
    await h.async_block_till_done()
    await rt.catalog.rebuild(incremental=True)
    assert "eingeschaltet" in await ask("Ist die Lampe im Farbraum an?")
    areas.async_update(area.id, name="Dachstudio", aliases={"Zeichenraum"})
    await h.async_block_till_done()
    await rt.catalog.rebuild(incremental=True)
    assert not broad
    assert "Sonnenaufgang" not in await ask("Ist das Licht im Farbraum an?")
    assert "eingeschaltet" in await ask("Ist das Licht im Zeichenraum an?")
    assert "eingeschaltet" in await ask("Ist das Licht im Dachstudio an?")
    dest = areas.async_get_or_create("Galerie")
    er.async_get(h).async_update_entity(lamp, area_id=dest.id)
    await h.async_block_till_done()
    await rt.catalog.rebuild(incremental=True)
    assert "Sonnenaufgang" not in await ask("Ist das Licht im Dachstudio an?")
    assert "eingeschaltet" in await ask("Ist das Licht in der Galerie an?")
    conflict = create(h, "light", "other", "Licht in der Galerie", "Archiv", value="off")
    await h.async_block_till_done()
    await rt.catalog.rebuild(incremental=True)
    await grant(rt, owner.id, [conflict], "block")
    assert "Sonnenaufgang" not in await ask("Ist das Licht in der Galerie an?")
    assert rt.last_error == "no_target"
    await grant(rt, owner.id, [conflict])
    assert "ausgeschaltet" in await ask("Ist das Licht in der Galerie an?")
    er.async_get(h).async_remove(conflict)
    await h.async_block_till_done()
    await rt.catalog.rebuild(incremental=True)
    assert "eingeschaltet" in await ask("Ist das Licht in der Galerie an?")
    assert not rt.provider.calls


async def test_area_index_matches_complete_resolution(installed, monkeypatch):
    h, rt, user, eid, broad = await indexed_home(installed, monkeypatch)
    ids = []
    for i, area in enumerate(("Atelier", "Ost", "Atelier Ost", "Licht", "At", "In the garden", "Garden")):
        ids.append(
            create(h, "light", f"ambiguous_{i}", "Licht im Nord" if area == "Ost" else f"Spot {i}", area)
        )
    switch = create(h, "switch", "spot_relay", "Kunst", "Atelier")
    await rt.catalog.rebuild()
    await grant(rt, user.id, ids)
    plan = await admin.prepare(rt, user.id, "selected", "control", [switch], purpose="lighting")
    await admin.apply(rt, user.id, plan["token"])
    await h.async_block_till_done()
    await rt.catalog.rebuild(incremental=True)
    for term in (
        "licht im atelier",
        "licht im atelier ost",
        "licht im nord ost",
        "light in the garden",
        "lamp in the garden",
    ):
        keys = rt.catalog.area_candidates(term)
        assert keys, term
        subset = [rt.catalog.items[k] for k in keys]
        expected, _ = await target_matches(term, list(rt.catalog.items.values()), rt.db.grants)
        actual, _ = await target_matches(term, subset, rt.db.grants)
        assert expected and set(expected) == set(actual), term
        if term == "licht im atelier":
            assert {switch, eid} <= {i.entity_id for i in actual}
    answer = await dialogue(installed)("Ist das Licht im Atelier an?")
    assert "Sonnenaufgang" in answer and "Kunst" in answer, answer
    assert not broad


@pytest.mark.parametrize(
    "text",
    ["wie funktioniert photosynthese", "wie entsteht phosphoreszenz", "phase drei", "phone", "physik"],
)
def test_science_and_phones_are_not_acidity_measurements(text):
    assert subject(text) != "ph"


@pytest.mark.parametrize("text", ["wie ist der ph wert", "phwert im becken", "ph level", "ph des wassers"])
def test_explicit_acidity_still_recognized(text):
    assert subject(text) == "ph"
