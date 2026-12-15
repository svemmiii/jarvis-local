"""R23-02/03/08. A self-contained light read must never complete an old action."""

from time import monotonic

import pytest
from test_household import create, grant
from test_v022_unit_dialog import session
from test_v023_dialog import lights, lit
from test_v023_meaning import ON, selection, server

from custom_components.friday_local import live_questions
from custom_components.friday_local.intents import clean

READS = [
    ("Wie viel Kelvin hat das Fensterlicht?", "3860 Kelvin"),
    ("Welche Helligkeit hat das Fensterlicht?", "80 %"),
    ("Wie hell leuchtet das Fensterlicht?", "80 %"),
    ("Ist das Fensterlicht an?", "eingeschaltet"),
    ("Brennt das Fensterlicht noch?", "eingeschaltet"),
]


async def opened(installed, kind):
    rt, eid, calls, ask = await lit(installed)
    target = rt.catalog.items[eid]
    pending = dict(type="select", action="", ids=((eid, target.identity),), pct=None, role="")
    if kind == "write":
        pending.update(action="off", catalog=rt.catalog.selection_version)
    if kind == "feature":
        pending = dict(type="feature", items=[target], op="brightness", value=15)
    pending["expires"] = monotonic() + 30
    session(installed).pending = pending
    return rt, eid, calls, ask


@pytest.mark.parametrize("kind", ["read", "write", "feature"])
@pytest.mark.parametrize(("line", "expected"), READS)
async def test_new_question_ends_selection(installed, kind, line, expected):
    rt, eid, calls, ask = await opened(installed, kind)
    request = server(rt, selection(ON))
    reply = await ask(line)
    assert expected in reply and "Fensterlicht" in reply, reply
    assert not session(installed).pending
    assert not request.called, request.call_args
    await ask("Ja")
    assert not request.called, request.call_args
    await ask("Die erste")
    assert rt.hass.states.is_state(eid, "on")
    assert not calls and not rt.planner.tasks and not rt.db.jobs
    assert not request.called and not rt.paid.calls, request.call_args


@pytest.mark.parametrize(
    "line",
    [
        "Wie vieel Kelvin hat das Fensterlicht der zeit?",
        "Friday, welche Farbtemperatur hat das Fensterlicht der zeit?",
        "Wie viel Kelvin hat das Fensterlicht der zeit?",
        "Wie viel Kelvin hat das Fensterlicht zur zeit?",
        "Welche Farbtemperatur hat das Fensterlicht mom entan?",
    ],
)
async def test_live_cct_with_split_word(installed, line):
    rt, eid, calls, ask = await lit(installed)
    request = server(rt, selection(ON))
    assert "3860 Kelvin" in await ask(line, "fresh")
    assert not session(installed, "fresh").pending
    h = rt.hass
    attrs = dict(h.states.get(eid).attributes, color_temp_kelvin=3220)
    h.states.async_set(eid, "on", attrs)
    answer = await ask("Wie viel Kelvin hat das Fensterlicht?", "fresh")
    assert "3220 Kelvin" in answer and "3860" not in answer, answer
    assert not calls and not request.called and not rt.paid.calls


@pytest.mark.parametrize(
    ("line", "expected"),
    [
        ("Leuchtrt das Fensterlicht derzeit no ch?", "eingeschaltet"),
        ("Brennt das Fensterlicht no ch?", "eingeschaltet"),
        ("Welche Helligkeit hat das Fensterlicht der zeit?", "80 %"),
        ("Wie hell ist das Fensterlicht der zeit?", "80 %"),
    ],
)
async def test_other_read_repairs(installed, line, expected):
    rt, _, calls, ask = await lit(installed)
    out = await ask(line, "new")
    assert "Fensterlicht" in out and expected in out, out
    assert not calls and not rt.provider.calls and not rt.paid.calls


@pytest.mark.parametrize("mode", ["hs", "xy", "rgb", "unknown", None, "off", "missing", "unavailable"])
async def test_replacement_does_not_infer_kelvin(installed, mode):
    rt, eid, calls, ask = await opened(installed, "read")
    h = rt.hass
    attrs = dict(h.states.get(eid).attributes)
    if mode == "missing":
        del attrs["color_temp_kelvin"]
    elif mode not in {"off", "unavailable"}:
        attrs["color_mode"] = mode
    h.states.async_set(eid, mode if mode in {"off", "unavailable"} else "on", attrs)
    out = await ask(READS[0][0])
    assert "3860" not in out and "Welches Ziel" not in out and not session(installed).pending, out
    await ask("Ja")
    assert not calls and not rt.provider.calls and not rt.paid.calls


@pytest.mark.parametrize("mode", ["revoked", "blocked_twin", "moved", "gone", "unready"])
async def test_no_stale_read(installed, mode):
    rt, eid, calls, ask = await opened(installed, "write")
    if mode == "revoked":
        await grant(rt, installed[2].id, [eid], "block")
    elif mode == "blocked_twin":
        create(rt.hass, "light", "second", "Fensterlicht", "Werkstatt")
        await rt.catalog.rebuild()
    elif mode == "moved":
        from homeassistant.helpers import entity_registry as er

        er.async_get(rt.hass).async_update_entity(eid, name="Andere Lampe")
        await rt.catalog.rebuild()
    elif mode == "gone":
        rt.hass.states.async_remove(eid)
    else:
        rt.catalog._full = True
    out = await ask("Wie viel Kelvin hat das Fensterlicht?")
    assert "3860" not in out, out
    await ask("Ja")
    assert not calls and not rt.planner.tasks and not rt.db.jobs


@pytest.mark.parametrize(
    "question",
    [
        "Ist die Lampe Bett 1 an?",
        "Wie hell ist die Lampe Bett 1?",
        "Welche Farbtemperatur hat die Lampe Bett 1?",
    ],
)
async def test_real_numbered_selection(installed, question):
    rt, ids, _, calls, ask = await lights(installed)
    await ask("Schalte die Lampe im Salon ein")
    assert session(installed).pending["type"] == "select"
    out = await ask(question)
    assert "Lampe Bett 1" in out and "Lampe Bett 2" not in out and not session(installed).pending, out
    await ask("Ja")
    await ask("Die erste")
    assert not calls and not rt.db.jobs and not rt.planner.tasks
    assert all(rt.hass.states.is_state(eid, "off") for eid in ids)


@pytest.mark.parametrize(
    "text",
    [
        "Wie viel Kelvin hat das Fensterlicht nicht?",
        "Wie viel Kelvin hat das Fensterlicht der zeit und schalt es aus?",
        "Wie viel Kelvin hat das Fensterlicht in einer Stunde?",
        "Wie viel Kelvin hat das Fen sterlicht der zeit?",
        "Wie viel Kel vin hat das Fensterlicht der zeit?",
        "Wie viel Kelvin hat das Fensterlicht no ch?",
    ],
)
async def test_no_unsafe_join(installed, text):
    rt, _, _, _ = await lit(installed)
    assert live_questions.lamp_properties(text, clean(text), rt.catalog, focused=False) is None


@pytest.mark.parametrize(
    "line", ["Die erste", "Den zweiten", "Das dritte bitte", "Nummer zwei", "Nr. 2", "Option 3"]
)
async def test_no_model_invented_selection(installed, line):
    rt, eid, calls, ask = await lit(installed)
    request = server(rt, selection(ON))
    assert "keine Auswahl" in await ask(line, "fresh")
    await ask("Ja", "fresh")
    assert not calls and not request.called and not rt.paid.calls
    assert not session(installed, "fresh").pending and rt.hass.states.is_state(eid, "on")
