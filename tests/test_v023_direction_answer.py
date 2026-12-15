"""A23-03, A23-06. An unresolved light command is never a confirmable proposal."""

import asyncio
from unittest.mock import patch

import pytest
from homeassistant.helpers import entity_registry as er
from test_household import create, grant
from test_v014 import lamp
from test_v022_unit_dialog import session
from test_v023_dialog import lit

QUESTION = "Machste das Fensterlicht doch mal aus?"
SHAPES = [
    QUESTION,
    "Geh mal hin und mach das Fensterlicht jetzt aus",
    "Könntest du das Fensterlicht amachen?",
    "Kannst du das Fensterlicht jetzt auusmachen?",
    "Kannst du das Fensterlicht bitte asschalten?",
    "Machste das Fensterlicht für mich an?",
    "Schaltest du das Fensterlicht mal eben aus?",
]


@pytest.mark.parametrize("line", SHAPES)
@pytest.mark.parametrize("answer,action", [("Einschalten", "on"), ("Ausschalten", "off")])
async def test_new_direction_alone_decides(installed, line, answer, action):
    rt, eid, calls, ask = await (lit(installed) if action == "off" else lamp(installed))
    prompt = await ask(line)
    assert "Fensterlicht" in prompt and "nichts geschaltet" in prompt and "an oder aus" in prompt, prompt
    dialog = session(installed)
    assert not calls and not dialog.pending and not dialog.action and not dialog.ids
    response = await ask(answer)
    assert [row[:2] for row in calls] == [("turn_" + action, eid)], response
    assert rt.hass.states.is_state(eid, action)
    await ask("Ja")
    assert len(calls) == 1 and not rt.provider.calls and not rt.paid.calls
    assert not rt.db.jobs and not rt.planner.tasks


@pytest.mark.parametrize(
    "reply", ["Schalte es aus", "Mach sie bitte aus!", "Bitte ausschalten.", "Ausschalten bitte"]
)
async def test_full_explicit_reply(installed, reply):
    rt, eid, calls, ask = await lit(installed)
    await ask(QUESTION)
    out = await ask(reply)
    assert [r[:2] for r in calls] == [("turn_off", eid)], out
    assert not rt.provider.calls and not rt.paid.calls


@pytest.mark.parametrize(
    "reply",
    [
        "Ja",
        "Jup",
        "Nein",
        "Okay",
        "Ja bitte",
        "Mach das",
        "nicht ausschalten",
        "Ausschalten?",
        "Ausschalten, aber nur später",
        "an oder aus",
        "Bitte auslachen",
        "Ausschalten und einschalten",
        "„Ausschalten“",
        "Mach sie nicht aus",
        "Ausschalten in drei Minuten",
        "Schalte es nciht aus",
        "Was ist 17 plus 13?",
        "Danke",
        "Stopp",
    ],
)
async def test_no_assent_or_second_turn(installed, reply):
    rt, _, calls, ask = await lit(installed)
    await ask(QUESTION)
    out = await ask(reply)
    await ask("Ausschalten")
    await ask("Ja")
    assert not calls and not rt.planner.tasks and not rt.db.jobs, (reply, out)


@pytest.mark.parametrize(
    "change",
    [
        "expired",
        "other",
        "rights",
        "blocked",
        "replaced",
        "queue",
        "language",
        "duplicate",
        "unavailable",
        "group",
        "future",
    ],
)
async def test_revalidate_question(installed, change):
    rt, eid, calls, ask = await lit(installed)
    await ask(QUESTION)
    dialog = session(installed)
    when, ref = dialog.refs["direction_target"]
    if change in {"expired", "queue"}:
        dialog.refs["direction_target"] = (when - 31 if change == "expired" else when + 1, ref)
    elif change == "rights":
        await grant(rt, installed[2].id, [eid], "read_only")
        assert rt.db.grants[eid].level == 1
    elif change == "blocked":
        rt.settings.update(disabled_actions={eid: ["off"]})
    elif change == "replaced":
        identity = rt.catalog.items[eid].identity
        er.async_get(rt.hass).async_update_entity(eid, new_unique_id="replacement")
        await rt.catalog.rebuild()
        assert rt.catalog.live(eid).identity != identity
    elif change == "duplicate":
        create(rt.hass, "light", "other", "Fensterlicht", "Keller")
        await rt.catalog.rebuild()
    elif change == "language":
        dialog.language = "en"
    elif change == "unavailable":
        rt.hass.states.async_set(eid, "unavailable")
    elif change == "group":
        rt.hass.states.async_set(
            eid, "on", dict(rt.hass.states.get(eid).attributes, entity_id=["light.other"])
        )
    elif change == "future":
        await ask("Schalte das Fensterlicht in acht Minuten aus", "another")
        assert rt.planner.tasks
    out = await ask("Ausschalten", "elsewhere" if change == "other" else "chat14")
    assert not calls and not rt.db.jobs, out
    if change == "future":
        assert rt.planner.tasks and not rt.journal.data["receipts"]


@pytest.mark.parametrize(
    "line",
    [
        "Könntest du das Fensterlicht auslachen?",
        "Könntest du das Fernsterlicht auusmachen?",
        "Wenn es regnet machste das Fensterlicht aus?",
        "Machste das Fensterlicht nicht aus?",
        "„Machste das Fensterlicht mal aus?“",
        "Sag mal, machste das Fensterlicht mal aus?",
        "Schalte das Küchenlicht ein und mach das Fensterlicht aus",
        "Geh morgen hin und mach das Fensterlicht aus",
        "Könntest du das Fensterlicht oder die Stehleuchte amachen?",
    ],
)
async def test_bad_frame_does_not_establish_a_device(installed, line):
    rt, _, calls, ask = await lit(installed)
    response = await ask(line)
    assert "direction_target" not in session(installed).refs, response
    await ask("Ausschalten")
    await ask("Ja")
    assert not calls and not rt.planner.tasks and not rt.db.jobs


async def test_no_disclosure(installed):
    rt, eid, calls, ask = await lit(installed)
    await grant(rt, installed[2].id, [eid], "block")
    response = await ask(QUESTION)
    assert "Fensterlicht" not in response and "direction_target" not in session(installed).refs
    await ask("Ausschalten")
    assert not calls and not rt.provider.calls


async def test_new_command_cannot_override_a_plan(installed):
    rt, _, calls, ask = await lit(installed)
    await ask("Schalte das Fensterlicht in fünf Minuten aus")
    await ask(QUESTION)
    assert "direction_target" not in session(installed).refs
    await ask("Ausschalten")
    assert not calls and rt.planner.tasks and not rt.journal.data["receipts"]


@pytest.mark.parametrize("change", ["revoked", "invalidated", "catalog"])
async def test_race_at_service(installed, change):
    rt, eid, calls, ask = await lit(installed)
    await ask(QUESTION)
    entered = asyncio.Event()
    release = asyncio.Event()

    class Gate:
        async def __aenter__(self):
            entered.set()
            await release.wait()

        async def __aexit__(self, *args):
            pass

    with patch.object(rt, "hardware_slots", Gate()):
        result = asyncio.create_task(ask("Ausschalten"))
        try:
            async with asyncio.timeout(2):
                await entered.wait()
            if change == "revoked":
                await grant(rt, installed[2].id, [eid], "block")
            if change == "invalidated":
                session(installed).invalidated = True
            if change == "catalog":
                previous = rt.catalog.selection_version
                er.async_get(rt.hass).async_update_entity(eid, name="Leselicht")
                await rt.catalog.rebuild()
                assert rt.catalog.selection_version != previous
        finally:
            release.set()
            await result
    assert not calls and not rt.planner.tasks and not rt.paid.calls


async def test_real_no_change_keeps_rights(installed):
    rt, eid, calls, ask = await lit(installed)
    await ask(QUESTION)
    version = rt.catalog.selection_version
    revision = rt.rights_revision
    await grant(rt, installed[2].id, [eid], "read")
    await rt.catalog.rebuild()
    assert rt.db.grants[eid].level == 2 and rt.rights_revision == revision
    assert version == rt.catalog.selection_version
    out = await ask("Ausschalten")
    assert [row[:2] for row in calls] == [("turn_off", eid)], out


async def test_direction_is_also_a_device_name(installed):
    rt, _, calls, ask = await lit(installed)
    create(rt.hass, "light", "other", "Ausschalten", "Keller")
    await rt.catalog.rebuild()
    prompt = await ask(QUESTION)
    assert "Fensterlicht" in prompt
    await ask("Ausschalten")
    assert not calls and not rt.provider.calls and not rt.planner.tasks
