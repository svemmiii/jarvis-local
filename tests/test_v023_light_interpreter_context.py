"""Simulated replies, real prompt generation, conversation, authorization and light dispatch."""

import json
from time import monotonic

import pytest
from homeassistant.helpers import entity_registry as er
from test_household import create, grant
from test_runtime import message
from test_v022_unit_dialog import session
from test_v023_dialog import lit
from test_v023_german_interpreter import LEVEL, ORDER
from test_v023_meaning import ON, selection, server

CONTEXT = dict(LEVEL, target_refs=["previous"])
STEP = dict(ON, operation="step", metric="brightness", relative_direction="down")
ABSOLUTE = [
    ("Dann gib ihr bitte eine Helligkeit von 57 Prozent", 57),
    ("Regle ihre Leuchtkraft auf 38 Prozent", 38),
    ("Bring sie bitte auf eine Leuchtkraft von 32 Prozent", 32),
    ("Und lass sie jetzt mit 27 Prozent Helligkeit leuchten", 27),
    ("Ich wünsche mir bei ihr eine Lichtstärke von 71 Prozent", 71),
    ("Jetzt möchte ich ihre Helligkeit auf 68 % haben", 68),
    ("Gib ihr eine Helligkeit von genau 40 Prozent", 40),
    ("Setz bei ihr bitte die Helligkeit auf 61 Prozent", 61),
]
SMALL = [
    ("Ich hätte sie gerne einen Tick dunkler", "previous", "down"),
    ("Ich möchte die gerne ein klein wenig heller", "previous", "up"),
    ("Etwas dunkler hätte ich das Fensterlicht gerne", "e1", "down"),
    ("Ich wünsche mir das Fensterlicht ein bisschen heller", "e1", "up"),
    ("Ein kleines bisschen dunkler möchte ich sie haben", "previous", "down"),
    ("Beim Fensterlicht hätte ich gerne etwas mehr Licht", "e1", "up"),
    ("Ich hätte bei ihr gerne etwas weniger Helligkeit", "previous", "down"),
    ("Ich wünsche mir ein bisschen mehr Licht beim Fensterlicht", "e1", "up"),
    ("Ich möchte beim Fensterlicht etwas weniger Leuchtkraft", "e1", "down"),
    ("Einen Tick heller hätte ich es gern", "previous", "up"),
]


@pytest.mark.parametrize("line,amount", ABSOLUTE)
async def test_contextual_percent(installed, line, amount):
    rt, eid, log, ask = await lit(installed)
    request = server(rt, selection(CONTEXT))
    preview = await ask(line)
    assert (
        request.await_count == 1 and not log and "Fensterlicht" in preview and f"{amount} %" in preview
    ), preview
    payload = request.await_args.args[3]
    data = json.loads(payload["messages"][-1]["content"])
    assert data["targets"] == {"previous": ["light"]} and data["parameters"] == {"p1": "brightness_percent"}
    assert data["utterance"] == line and "previous" in payload["messages"][0]["content"]
    assert all(v not in str(payload) for v in (eid, "Fensterlicht", "Salon", installed[2].id))
    trace = rt.traces[-1][1]
    assert (
        trace["reference_source"] == "previous" and trace["interpreter_valid"] and trace["model_calls"] == 1
    )
    assert (
        trace["semantic_status"] == "clarification"
        and "Fensterlicht" not in str(trace)
        and line not in str(trace)
    )
    await ask("Ja")
    assert len(log) == 1 and log[0][1] == eid and log[0][-1]["brightness_pct"] == amount
    assert not rt.paid.answer.called and request.await_count == 1


@pytest.mark.parametrize("line,ref,direction", SMALL)
async def test_wish_preview(installed, line, ref, direction):
    rt, eid, log, ask = await lit(installed)
    request = server(rt, selection(dict(STEP, target_refs=[ref], relative_direction=direction)))
    preview = await ask(line)
    expected = 75 if direction == "down" else 85
    assert (
        request.await_count == 1 and not log and "Fensterlicht" in preview and f"{expected} %" in preview
    ), preview
    data = json.loads(request.await_args.args[3]["messages"][-1]["content"])
    assert data["allowed"] == {"control": ["step"], "clarify": ["ask"]}
    assert data["utterance"] == line and list(data["targets"]) == [ref] and "parameters" not in data
    assert "80" not in str(data) and "204" not in str(data) and eid not in str(data)
    diag = rt.traces[-1][1]
    assert diag["interpreter_valid"] and diag["interpreter_operation"] == "step"
    assert diag["model_roles"] == ["interpreter"] and diag["output_reserved"] == 128
    await ask("Ja")
    await ask("ja")
    assert len(log) == 1 and log[0][1] == eid and log[0][-1]["brightness_pct"] == expected
    assert not rt.paid.answer.called and request.await_count == 1


@pytest.mark.parametrize(
    "line,value",
    [
        ("Nein, lieber 42 Prozent", 42),
        ("Doch besser auf 18 %", 18),
        ("Nimm stattdessen 33 Prozent", 33),
        ("Lieber 64 Prozent bitte", 64),
        ("Korrektur, auf 41 Prozent", 41),
        ("Ändere das bitte auf 68 Prozent", 68),
        ("Ich meinte 53 Prozent", 53),
        ("Dann doch lieber 75 %", 75),
        ("Stattdessen bitte 20 Prozent", 20),
        ("Nein, nimm lieber 56 Prozent", 56),
    ],
)
async def test_edit_before_consent(installed, line, value):
    rt, eid, log, ask = await lit(installed)
    request = server(rt, selection(LEVEL))
    await ask(ORDER)
    first = session(installed).pending
    out = await ask(line)
    assert not log and "Fensterlicht" in out and f"{value} %" in out and "?" in out, out
    now = session(installed).pending
    assert now is not first and now["expires"] <= first["expires"] and now["ids"] == first["ids"]
    assert now["percent"] == value and first["percent"] == 37 and rt.traces[-1][1]["model_calls"] == 0
    await ask("ja", "elsewhere")
    assert not log
    await ask("Ja")
    assert (
        len(log) == 1
        and log[0][1] == eid
        and log[0][-1]["brightness_pct"] == value
        and request.await_count == 1
    )


@pytest.mark.parametrize(
    "line",
    [
        "Ja, aber 55 Prozent",
        "Nicht 32 Prozent",
        "Nein, auf keinen Fall 55 Prozent",
        "Nö, lass das lieber",
        "Lieber 53 oder 54 Prozent",
        "Lieber 3,5 Prozent",
        "Lieber -37 Prozent",
        "Doch 0 Prozent",
        "Lieber 101 Prozent",
        "Lieber ３７ Prozent",
        "Ich meinte 5 Prozent mehr",
        "Lieber um 15 Prozent",
        "„Lieber 60 Prozent“",
        "Lieber 33 Prozent?",
        "Lieber 50 Prozent und aus",
        "Lieber morgen 24 Prozent",
        "Lieber 40 Prozent wenn ich heimkomme",
        "Nimm statt der Lampe die andere",
        "Nein, mach nichts",
        "Vielleicht lieber 12 Prozent",
        "Korrektur 40 Kelvin",
        "Lieber etwa 50 Prozent",
    ],
)
async def test_not_an_edit_or_consent(installed, line):
    rt, eid, log, ask = await lit(installed)
    request = server(rt, selection(LEVEL))
    await ask(ORDER)
    out = await ask(line)
    assert session(installed).pending.get("type") != "proposed_control", out
    await ask("Ja")
    assert not log and not rt.planner.tasks and request.await_count == 1


@pytest.mark.parametrize(
    "event",
    [
        "other",
        "topic",
        "ambiguous",
        "revoked",
        "lost",
        "lost_right",
        "wrong_ref",
        "expired",
        "cancelled",
        "queued",
        "changed",
        "renamed",
        "display",
        "collision",
    ],
)
async def test_reference_lifecycle(installed, event):
    rt, eid, log, ask = await lit(installed)
    h, entry, user = installed
    request = server(rt, selection(LEVEL if event == "wrong_ref" else CONTEXT))
    if event == "topic":
        await ask("Was ist 17 plus 12?")
    if event == "ambiguous":
        session(installed).ids *= 2
    if event == "revoked":
        await grant(rt, user.id, [eid], "block")
    if event == "lost":
        session(installed).updated = 0
    if event == "collision":
        create(h, "light", "same", "Sie", "Süd")
        await rt.catalog.rebuild()
    if event == "display":
        rt.settings["disabled_actions"] = {eid: ["brightness"]}
    cid = "another" if event == "other" else "chat14"
    before = monotonic()
    out = await ask(ABSOLUTE[2][0], cid)
    if event in {"other", "topic", "ambiguous", "revoked", "lost", "display", "collision"}:
        assert not request.called and not log, out
    elif event == "wrong_ref":
        assert request.await_count == 1 and not session(installed).pending, out
    else:
        assert session(installed).pending.get("percent") == 32 and not log, out
        if event == "expired":
            session(installed).pending["expires"] = 0
        if event == "cancelled":
            await ask("nein")
        if event == "lost_right":
            await grant(rt, user.id, [eid], "read_only")
        if event == "changed":
            rt.settings["blocked_functions"] = ["brightness"]
        if event == "renamed":
            er.async_get(h).async_update_entity(eid, name="Neu")
        if event == "queued":
            await rt.handle(message(user, "Ja"), "chat14", received=before)
            assert not log
            return
    await ask("ja", cid)
    assert not log and not rt.planner.tasks


@pytest.mark.parametrize(
    "bad",
    [
        {"relative_direction": "up"},
        {"relative_direction": 0},
        {"metric": "volume"},
        {"target_refs": ["previous"]},
        {"operation": "on"},
        {"value": 75},
        {"step": 5},
        {"unit": "percent"},
        {"value_ref": "p1"},
        {"negation_scope": "target"},
    ],
)
async def test_wish_bad_response(installed, bad):
    rt, eid, log, ask = await lit(installed)
    request = server(rt, selection(dict(STEP, **bad)))
    await ask(SMALL[2][0])
    assert (
        request.await_count == 1
        and not session(installed).pending
        and not rt.traces[-1][1]["interpreter_valid"]
    )
    await ask("Ja")
    assert not log and not rt.paid.answer.called


@pytest.mark.parametrize(
    "event",
    [
        "changed",
        "slot",
        "timeout",
        "unclear",
        "model_denied",
        "consent_denied",
        "offline",
        "non_numeric",
        "dead",
        "floor",
        "ceiling",
        "no_cue",
    ],
)
async def test_wish_needs_a_current_safe_basis(installed, event):
    rt, eid, log, ask = await lit(installed)
    h, _, user = installed

    def state(value, status="on"):
        h.states.async_set(eid, status, dict(h.states.get(eid).attributes, brightness=value))

    if event != "offline":
        request = server(rt, selection(STEP))
        if event == "model_denied":

            async def block(*args):
                await grant(rt, user.id, [eid], "block")
                return selection(STEP)

            request.side_effect = block
    if event == "dead":
        state(204, "off")
    if event == "floor":
        state(1)
    if event == "ceiling":
        state(255)
    if event == "non_numeric":
        state(True)
    if event == "ceiling":
        request.side_effect = [selection(dict(STEP, relative_direction="up"))]
    text = SMALL[3][0] if event == "ceiling" else SMALL[2][0]
    if event == "no_cue":
        text = "Das Fensterlicht ist etwas heller"
    await ask(text)
    if event in {"dead", "non_numeric", "offline", "floor", "ceiling", "model_denied", "no_cue"}:
        assert not session(installed).pending
    else:
        assert session(installed).pending.get("percent") == 75
    if event == "changed":
        state(91)
    if event == "timeout":
        session(installed).pending["expires"] = 0
    if event == "unclear":
        await ask("Ja?")
    if event == "consent_denied":
        await grant(rt, user.id, [eid], "read_only")
    if event == "slot":
        calls = []

        class Gate:
            async def __aenter__(self):
                calls.append(True)
                state(219)

            async def __aexit__(self, *args):
                pass

        rt.hardware_slots = Gate()
    await ask("Ja")
    if event == "slot":
        assert calls
    assert not log and not rt.planner.tasks
    if event == "offline":
        assert not rt.paid.calls and not rt.provider.calls
    else:
        assert not rt.paid.answer.called


@pytest.mark.parametrize(
    "line",
    [
        "Ich hätte sie nicht gerne etwas dunkler",
        "Ich hätte sie nciht gerne etwas dunkler",
        "Mein Freund hätte sie gerne etwas dunkler",
        "Ich hätte meine Lampe gerne etwas heller",
        "Ich hätte beide gerne etwas dunkler",
        "Ich hätte sie gerne 20 Prozent dunkler",
        "Wie hätte ich sie gerne etwas heller?",
        "Erzähl wie ich es gern heller hätte",
        "Ich hätte das Fensterlicht gerne etwas dunkler und aus",
        "Mach sie noch etwas wärmer und heller",
        "Ich hätte sie gern heller wenn es dunkel wird",
        "Ich möchte sie lieber nicht heller",
        "Gib ihrem Tablet eine Helligkeit von 30 Prozent",
        "Ich würde sie erst morgen etwas dunkler machen",
        "Sie blendet mich",
        "Es ist hier zu dunkel",
        "Sie leuchtet etwas zu hell",
        "Sie soll etwas heller werden",
        "Ich wünsche mir sie gleichzeitig etwas dunkler und heller",
        "Ich möchte sie etwas dunkler als vorher",
    ],
)
async def test_no_intended_change(installed, line):
    rt, eid, log, ask = await lit(installed)
    server(rt, selection(dict(STEP, target_refs=["previous"])))
    await ask(line)
    assert session(installed).pending.get("type") != "proposed_control"
    await ask("Ja")
    assert not log and not rt.planner.tasks and not rt.paid.answer.called


@pytest.mark.parametrize("event", ["old_yes", "two_yes", "read_only", "later", "unclear", "switch_topic"])
async def test_corrected_consent_is_bound_to_new_question(installed, event):
    from asyncio import gather

    rt, eid, log, ask = await lit(installed)
    request = server(rt, selection(LEVEL))
    await ask(ORDER)
    first = session(installed).pending
    before = monotonic()
    await ask("Nein, lieber 47 Prozent")
    await ask("Ich meinte 65 Prozent")
    latest = session(installed).pending
    assert latest["expires"] <= first["expires"] and latest["percent"] == 65 and not log
    if event == "later":
        latest["expires"] = 0
    if event == "old_yes":
        await rt.handle(message(installed[2], "Ja"), "chat14", received=before)
        assert not log
    elif event == "two_yes":
        await gather(*(rt.handle(message(installed[2], "Ja"), "chat14") for _ in range(2)))
        assert len(log) == 1 and log[0][1] == eid and log[0][3]["brightness_pct"] == 65
    elif event == "read_only":
        await grant(rt, installed[2].id, [eid], "read_only")
    elif event == "unclear":
        await ask("Ja?")
    elif event == "switch_topic":
        assert "29" in await ask("Was ist 17 plus 12?")
    await ask("Ja")
    assert len(log) == int(event == "two_yes") and request.await_count == 1 and not rt.paid.answer.called
