"""An interpreter can reference a literal parameter. Only a new turn may authorize it."""

import asyncio
import json

import pytest
from test_household import grant
from test_runtime import message
from test_v014 import lamp
from test_v022_unit_dialog import session
from test_v023_meaning import ON, selection, server

FORMS = [
    ["Bring das Fensterlicht auf eine Leuchtkraft von 37 Prozent", 37],
    ["Regle beim Fensterlicht die Helligkeit auf 41 Prozent", 41],
    ["Für das Fensterlicht wünsche ich mir eine Helligkeit von 58 %", 58],
    ["Passe bitte die Lichtstärke vom Fensterlicht auf 29 Prozent an", 29],
    ["Gib dem Fensterlicht eine Helligkeit von 63 Prozent", 63],
    ["Lass das Fensterlicht mit 54 Prozent Helligkeit leuchten", 54],
    ["Beim Fensterlicht setz die Helligkeit auf 48 Prozent", 48],
    ["Ich möchte am Fensterlicht eine Leuchtkraft von 36 Prozent", 36],
    ["Bring das Fensterlicht mal auf 72 % Helligkeit", 72],
    ["Beim Fensterlicht bitte die Leuchtkraft auf 38 Prozent setzen", 38],
]
ORDER = FORMS[0][0]
LEVEL = dict(ON, operation="level", metric="brightness", value_ref="p1")


@pytest.mark.parametrize("line,amount", FORMS)
async def test_literal_amount_needs_new_consent(installed, line, amount):
    rt, eid, log, ask = await lamp(installed)
    request = server(rt, selection(LEVEL))
    preview = await ask(line)
    assert not log and "Fensterlicht" in preview and str(amount) in preview and "?" in preview, preview
    assert request.await_count == 1 and not rt.paid.answer.called
    post = request.await_args.args[3]
    data = json.loads(post["messages"][-1]["content"])
    assert data["utterance"] == line and data["targets"] == {"e1": ["light", "fensterlicht"]}
    assert data["allowed"] == {"control": ["level"], "clarify": ["ask"]}
    assert data["parameters"] == {"p1": "brightness_percent"} and "tools" not in post
    assert post["max_tokens"] == 128 and eid not in str(post)
    diag = rt.traces[-1][1]
    assert diag["interpreter_valid"] and diag["model_roles"] == ["interpreter"]
    assert diag["semantic_status"] == "clarification" and diag["input_reserved"] <= 2048
    assert diag["parameter_check"] == "literal_percent" and diag["candidate_count"] == 1
    assert not any(v in str(diag) for v in (eid, line, "Fensterlicht", installed[2].id))
    await ask("Ja", "another")
    assert not log
    result = await ask("Ja")
    assert len(log) == 1 and log[0][:2] == ("turn_on", eid) and log[0][3]["brightness_pct"] == amount, (
        result
    )
    assert str(amount) in result and rt.traces[-1][1]["model_calls"] == 0
    await ask("Ja")
    assert len(log) == 1 and not rt.planner.tasks


@pytest.mark.parametrize(
    "change",
    [
        {"value": 74},
        {"value_ref": "p2"},
        {"value_ref": 1},
        {"value_ref": None},
        {"metric": "kelvin"},
        {"relative_direction": "down"},
        {"unit": "percent"},
        {"target_refs": ["previous"]},
        {"target_refs": ["e1", "e1"]},
        {"negation_scope": "request"},
        {"target_description": "Fensterlicht"},
        {"operation": "off"},
    ],
)
async def test_untrusted_amount_fields(installed, change):
    rt, _, log, ask = await lamp(installed)
    request = server(rt, selection(dict(LEVEL, **change)))
    await ask(ORDER)
    diag = rt.traces[-1][1]
    assert request.await_count == 1 and not diag["interpreter_valid"]
    assert diag["interpreter_error"] == "schema" and not session(installed).pending
    await ask("ja")
    assert not log and not rt.planner.tasks


@pytest.mark.parametrize(
    "value",
    [
        "-3",
        "120",
        "0",
        "4,7",
        "50.5",
        "3 bis 9",
        "25 oder 37",
        "37 % und 45",
        "37 Prozent mehr als 55",
        "３７",
        "37 2",
        "dreißig",
    ],
)
async def test_no_invented_or_ambiguous_numbers(installed, value):
    rt, _, log, ask = await lamp(installed)
    request = server(rt, selection(LEVEL))
    await ask(ORDER.replace("37", value))
    assert not any("brightness_percent" in str(call) for call in request.await_args_list)
    assert session(installed).pending.get("type") != "proposed_control"
    await ask("ja")
    assert not log and not rt.planner.tasks and not rt.paid.answer.called


@pytest.mark.parametrize(
    "text",
    [
        "Erkläre wie ich das Fensterlicht auf 37 Prozent Helligkeit bringe",
        "Wäre das Fensterlicht bei 37 Prozent Helligkeit zu hell?",
        "Bitte bring das Fensterlicht nicht auf eine Helligkeit von 37 Prozent",
        "Bring das Fensterlicht nciht auf eine Helligkeit von 37 Prozent",
        "Bring das Fensterlicht um 37 Prozent Helligkeit höher",
        "Bring das Fensterlicht auf höchstens 37 Prozent Helligkeit",
        "Bring das Fensterlicht morgen auf eine Leuchtkraft von 37 Prozent",
        "Bring das Fensterlicht auf eine Leuchtkraft von 37 Prozent und schalte es aus",
        "Bring das Fensterlicht auf eine Leuchtkraft von 37 Prozent Passwort geheim",
        "Mein Nachbar sagt „Bring das Fensterlicht auf eine Helligkeit von 37 Prozent“",
        "Bring das Fensterlicht auf eine Helligkeit von 37 Prozent, wenn es dunkel wird",
    ],
)
async def test_other_speech_acts_cannot_authorize_brightness(installed, text):
    rt, _, log, ask = await lamp(installed)
    request = server(rt, selection(LEVEL))
    await ask(text)
    assert session(installed).pending.get("type") != "proposed_control"
    await ask("ja")
    assert not log and not rt.planner.tasks and not rt.paid.answer.called
    assert not any("brightness_percent" in str(call) for call in request.await_args_list)


@pytest.mark.parametrize(
    "event",
    ["deny", "uncertain", "revoke", "ability", "timeout", "change", "expiry", "concurrent", "during"],
)
async def test_bound_light_never_trusts_old_permissions(installed, event):
    hass, entry, user = installed
    rt, eid, log, ask = await lamp(installed)
    request = server(rt, selection(LEVEL))
    if event == "during":

        async def change(*args):
            await grant(rt, user.id, [eid], "block")
            return selection(LEVEL)

        request.side_effect = change
    if event == "timeout":
        from custom_components.friday_local.model import Rejected

        request.side_effect = Rejected("timeout")
    result = await ask(ORDER)
    assert request.await_count == 1 and not log
    if event not in {"during", "timeout"}:
        assert "37" in result and session(installed).pending["type"] == "proposed_control", result
    if event == "expiry":
        session(installed).pending["expires"] = 0
    if event == "revoke":
        await grant(rt, user.id, [eid], "read_only")
    if event == "ability":
        hass.states.async_set(
            eid, "off", {**hass.states.get(eid).attributes, "supported_color_modes": ["onoff"]}
        )
    if event in {"deny", "uncertain", "change"}:
        await ask({"deny": "Nein", "uncertain": "Ja?", "change": "Wie spät ist es?"}[event])
    if event == "concurrent":
        approval = message(user, "Ja")
        await asyncio.gather(rt.handle(approval, "chat14"), rt.handle(approval, "chat14"))
    await ask("Ja")
    assert len(log) == int(event == "concurrent") and not rt.planner.tasks
    assert not rt.paid.answer.called


async def test_read_only_never_transmits_a_brightness_order(installed):
    rt, eid, log, ask = await lamp(installed)
    await grant(rt, installed[2].id, [eid], "read_only")
    request = server(rt, selection(LEVEL))
    await ask(ORDER)
    await ask("ja")
    assert not request.called and not rt.paid.answer.called and not log


async def test_offline_percent_help_has_no_yes_action(installed):
    rt, eid, log, ask = await lamp(installed)
    response = await ask(ORDER)
    assert "Prozentwert" in response and not session(installed).pending, response
    await ask("ja")
    assert not log and not rt.provider.calls


async def test_direct_command_keeps_fast_path(installed):
    rt, eid, log, ask = await lamp(installed)
    request = server(rt)
    response = await ask("Stell das Fensterlicht auf 45 Prozent")
    assert not request.called and len(log) == 1 and log[0][3]["brightness_pct"] == 45, response


@pytest.mark.parametrize("event", ["name", "collide", "blocked", "state", "changed"])
async def test_level_no_eligible_target(installed, event):
    from test_household import create

    rt, eid, log, ask = await lamp(installed)
    request = server(rt, selection(LEVEL))
    line = ORDER
    if event == "name":
        line = line.replace("Fensterlicht", "Fensterlicht 3")
    elif event == "collide":
        create(rt.hass, "light", "similar_east", "Fensterlicht", "Ost")
        await rt.catalog.rebuild()
    elif event == "blocked":
        rt.settings["blocked_functions"] = ["brightness"]
    elif event == "state":
        rt.hass.states.async_set(eid, "unavailable")
    else:
        line = line.replace("37 Prozent", "37,5 Prozent")
    await ask(line)
    assert session(installed).pending.get("type") != "proposed_control"
    await ask("Ja")
    assert not log and not request.called
