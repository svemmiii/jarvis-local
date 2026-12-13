"""X20. Adversarial model outputs never grant capabilities or perform writes."""

import json
from unittest.mock import AsyncMock

import pytest
from test_history import payload
from test_v014 import lamp
from test_v022_personal import household

from custom_components.friday_local import encyclopedia, interpreter
from custom_components.friday_local.model import Rejected


def selection(body, **extras):
    return {
        "choices": [{"message": {"content": body if isinstance(body, str) else json.dumps(body), **extras}}]
    }


def valid(intent="memory", operation="list"):
    return {"choice": "c1", "intent": intent, "operation": operation, "negated": False}


@pytest.mark.parametrize(
    "body",
    [
        dict(valid(), intent="control"),
        dict(valid(), operation="delete"),
        dict(valid(), service="light.turn_on"),
        dict(valid(), choice="e1"),
        dict(valid(), negated=0),
        dict(valid(), choice=[]),
        dict(valid(), negated=True),
        dict(valid(), url="https://invalid.invalid"),
        dict(valid(), target_refs=["e1"]),
        '{"choice":"c2","choice":"c1","intent":"memory","operation":"list","negated":false}',
        "[]",
        None,
        {"intent": "memory"},
        "{" * 4100,
    ],
)
def test_closed_intents(body):
    with pytest.raises(Rejected, match="schema"):
        interpreter.decode(selection(body), {"c1": interpreter.Option(interpreter.Goal.MEMORY, "list")})


async def test_common_read_executor_and_no_tool_calls(installed, monkeypatch):
    rt, eid, log, ask = await lamp(installed)
    rt.settings.update(
        local_url="http://127.0.0.1", local_model="demo", diagnostic_trace=True, research_enabled=True
    )
    rt.provider.health_supported = False
    rt.provider.request = AsyncMock(
        side_effect=[
            selection(valid()),
            selection(valid(), tool_calls=[{}]),
            selection(dict(valid(), operation="delete")),
        ]
    )
    monkeypatch.setattr(encyclopedia, "lookup", AsyncMock(side_effect=AssertionError))
    await ask("Merk dir dass ich kurze Antworten möchte")
    await ask("Ja")
    q = "Welche Vorlieben hatte ich dir mal genannt?"
    assert "Kurze Antworten" in await ask(q)
    assert rt.provider.request.await_count == 1
    request = rt.provider.request.await_args.args[3]
    assert "tools" not in request and eid not in str(request) and "Kurze Antworten" not in str(request)
    for _ in range(2):
        text = await ask(q)
        assert "Notizen" in text and "Kurze Antworten" not in text, text
        await ask("Nein")
    assert len(rt.journal.data["facts"]) == 1 and not log
    assert not encyclopedia.lookup.called and rt.paid.calls == 0


async def test_local_clarification_and_auth(installed):
    rt, actor, phone, p, tablet, t, ask = await household(installed)
    line = await ask("Welche Vorlieben hatte ich dir mal genannt?")
    assert "Notizen" in line, line
    assert "nichts" in await ask("Ja")
    assert "Tablet" in await ask("Welche Angaben kennst du zu meinem Mobilgerät?")
    assert "Basalt" in await ask("Tablet")
    assert "Quarz" not in await ask("Nein")
    assert not rt.provider.calls


async def test_two_calls_limit_with_real_model_protocol(installed):
    rt, eid, log, ask = await lamp(installed)
    rt.settings.update(local_url="http://127.0.0.1", local_model="demo", diagnostic_trace=True)
    rt.provider.health_supported = False
    rt.provider.request = AsyncMock(
        side_effect=[
            payload("Nebel ist ein bodennaher Wolkenschleier."),
            selection(valid("knowledge_followup", "explain")),
            payload("Wassertröpfchen streuen Licht."),
        ]
    )
    await ask("Was ist Nebel?")
    answer = await ask("Weitere Details zu dem zuletzt genannten Phänomen")
    assert "Wassertröpfchen" in answer, answer
    t = rt.traces[-1][1]
    assert t["model_calls"] == 2 and t["input_reserved"] <= 4096 and t["output_reserved"] <= 512
    assert not log and rt.paid.calls == 0


async def test_fuzzy_on_requires_consent_and_no_negative_proposal(installed):
    rt, eid, log, ask = await lamp(installed)
    for token in ("nict", "nciht", "nich", "niht", "nichht", "ned", "nacht", "heute Nacht nciht"):
        await ask(f"Schalte Fensterlicht {token} ein")
        await ask("ja")
        assert not log
    reply = await ask("Schalte Fensterliht ein")
    assert "wirklich" in reply and "Fensterlicht" in reply and not log, reply
    await ask("nein")
    await ask("ja")
    assert not log
    await ask("Schalte Fensterliht ein")
    await ask("Ja")
    await ask("Ja")
    assert [r[:2] for r in log] == [("turn_on", eid)] and not rt.provider.calls


async def test_multiple_read_only_choices_have_a_single_expiry(installed):
    from custom_components.friday_local.context import Session

    rt, actor, *_ = await household(installed)
    msg, sess = rt.messages("de"), Session()
    q = "meine vorlieben und muster"
    result = await interpreter.interpret(rt, actor, msg, sess, q, q, "")
    assert result.ask and "1." in result.text and "2." in result.text
    pending = sess.pending
    assert [o.intent for o in pending["choices"]] == ["memory", "habits"]

    async def answer(raw):
        return await interpreter.resume(rt, actor, msg, sess, pending, raw, raw.strip("?"))

    assert await answer("2?") is None
    assert await answer("ja") is None
    assert (await answer("4")).ask and sess.pending is pending
    assert (await answer("2")).text == msg.say("habits_empty")
    assert (await answer("no")).text == msg.say("cancelled")
    pending["expires"] = 0
    assert (await answer("1")).text == msg.say("no_pending")
    assert not rt.provider.calls and not rt.journal.data["facts"]


async def test_slots_never_confirm_an_action_or_an_external_search(installed, monkeypatch):
    from custom_components.friday_local.context import Session

    rt, actor, *_ = await household(installed)
    msg, sess = rt.messages("de"), Session()
    lookup = AsyncMock(side_effect=AssertionError)
    monkeypatch.setattr(encyclopedia, "lookup", lookup)

    async def start(q):
        return await interpreter.interpret(rt, actor, msg, sess, q, q, "")

    async def answer(raw):
        return await interpreter.resume(rt, actor, msg, sess, sess.pending, raw, raw.strip("?"))

    assert (await start("was ist geplant")).ask
    assert (await answer("yes")).text == msg.say("plans_empty")
    assert (await start("geplante schaltungen abbrechen")).ask
    assert await answer("morgen") is None
    assert (await answer("plaene")).text == msg.say("plans_empty")
    assert not rt.planner.tasks
    assert (await start("meine mobilgeraete")).ask
    assert (await answer("etwas")).ask
    with pytest.raises(Rejected, match="mobile_private"):
        await answer("sein handy")
    assert await answer("wie ist die temperatur") is None
    assert (await start("raumklima gestern")).ask
    assert sess.pending["option"].period == "gestern"
    assert (await answer("temperatur heute")).ask
    assert (await answer("luftdruck")).ask
    with pytest.raises(Rejected, match="research_disabled"):
        await start("im netz")
    rt.settings.update(research_enabled=True)
    assert (await start("im netz")).ask
    assert (await answer("mein handy")).text == msg.say("research_private")
    assert (await answer("venus?")).text == msg.say("research_private")
    assert (await answer("venus")).ask
    assert sess.pending["type"] == "public_research" and sess.pending["term"] == "venus"
    assert not lookup.called and not rt.provider.calls


async def test_creative_revision_is_bounded_and_requires_recent_context(installed, monkeypatch):
    from custom_components.friday_local.context import Session

    rt, actor, *_ = await household(installed)
    msg, sess = rt.messages("de"), Session()
    q = "die szene umschreiben"
    assert not interpreter.choices(q, "general")
    (story,) = interpreter.choices(q, "creative")
    assert (await interpreter.interpret(rt, actor, msg, sess, q, q, "creative")).text == msg.say(
        "story_edit_offline"
    )
    with pytest.raises(Rejected, match="general_topic"):
        await interpreter.execute(rt, actor, msg, sess, story, q, q, "")
    rt.settings.update(local_url="http://127.0.0.1", local_model="demo")
    provider = AsyncMock(return_value=("Am See wehte ein Wind.", False))
    monkeypatch.setattr(interpreter, "local_general_answer", provider)
    rt.provider.health_supported = False
    rt.provider.request = AsyncMock(
        side_effect=[
            selection({"choice": "", "intent": "clarify", "operation": "ask", "negated": False}),
            selection(valid("creative_revision", "revise")),
        ]
    )
    assert (await interpreter.interpret(rt, actor, msg, sess, q + " @", q, "creative")).text == msg.say(
        "general_topic"
    )
    assert (await interpreter.interpret(rt, actor, msg, sess, q, q, "creative")).text == msg.say(
        "story_edit_offline"
    )
    assert not provider.called
    assert "Am See" in (await interpreter.interpret(rt, actor, msg, sess, q, q, "creative")).text
    assert provider.await_args.kwargs["continuation"] and sess.kind == "creative"
    assert not rt.db.jobs
