"""HA ChatLog provenance, privacy, token budgets and observed provider metrics."""

import json
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from homeassistant.components import conversation
from homeassistant.core import Context
from homeassistant.helpers import entity_registry as er

from custom_components.friday_local.const import DEFAULTS
from custom_components.friday_local.history import chat_turn, general_followup, local_general_answer
from custom_components.friday_local.model import Rejected
from custom_components.friday_local.provider import Provider, estimated_tokens, prompt


def payload(text="Eine Antwort.", usage=None):
    value = {"choices": [{"message": {"content": json.dumps({"intent": "answer", "text": text})}}]}
    if usage is not None:
        value["usage"] = usage
    return value


def test_prompt_budget_discards_whole_old_pairs_and_paid_receives_none():
    pairs = [(f"Frage {n} " + "x" * 80, f"Antwort {n} " + "y" * 80) for n in range(10)]
    msgs = prompt("Aktuelle Frage?", "de", DEFAULTS, history=pairs)
    recent = [m["content"] for m in msgs if m["role"] == "assistant"]
    assert recent and 0 < len(recent) <= 6 and recent[-1] == pairs[-1][1]
    assert estimated_tokens(msgs) <= 2048
    for i in range(1, len(msgs) - 1, 2):
        assert (msgs[i]["content"], msgs[i + 1]["content"]) in pairs
    assert len(prompt("Aktuelle Frage?", "de", DEFAULTS, history=pairs, paid=True)) == 2
    assert len(prompt("Was?", "de", DEFAULTS, history=[("x" * 7800, "y")])) == 2


@pytest.mark.asyncio
async def test_provenance_is_bound_to_owner_channel_instance_and_contiguous_pairs():
    class Log:
        conversation_id = "session"
        content = []

    p = Provider(None)
    p.request = AsyncMock(return_value=payload("Rund 8849 Meter."))
    rt = SimpleNamespace(
        provider=p, settings={**DEFAULTS, "local_url": "http://127.0.0.1", "local_model": "model"}
    )
    actor = SimpleNamespace(owner=True, shared=False, key="owner", channel="assist:text")
    msg = SimpleNamespace(lang="de")
    from custom_components.friday_local.context import Session

    sess = Session()
    q = "Wie hoch ist der Mount Everest?"
    agent = "conversation.test"
    user = conversation.UserContent(content=q)
    Log.content = [user]
    with chat_turn(Log, q, "entry", agent, "epoch") as turn:
        a, _ = await local_general_answer(rt, actor, msg, sess, q, previous_general=False)
        mark = turn.mark
    assert sess.kind == "general" and mark
    Log.content.append(conversation.AssistantContent(agent_id=agent, content=a, native=mark))
    follow = "Und in welchem Land liegt er?"
    Log.content.append(conversation.UserContent(content=follow))
    assert general_followup(follow)
    with chat_turn(Log, follow, "entry", agent, "epoch") as turn:
        assert turn.previous(turn.scope(actor, "de"))[0] == [(q, a)]
        assert turn.previous(turn.scope(actor, "en"))[0] == []
        for field in ("key", "channel"):
            other = SimpleNamespace(**(vars(actor) | {field: "another"}))
            assert turn.previous(turn.scope(other, "de"))[0] == []
    for entry, epoch in [("entry", "new-epoch"), ("other-entry", "epoch")]:
        with chat_turn(Log, follow, entry, agent, epoch) as turn:
            assert not turn.previous(turn.scope(actor, "de"))[0]
    Log.content[0] = conversation.UserContent(content="Privater Haushaltswert?")
    with chat_turn(Log, follow, "entry", agent, "epoch") as turn:
        assert not turn.previous(turn.scope(actor, "de"))[0]
    Log.content[0] = user
    Log.content[-1:-1] = [
        conversation.UserContent(content="CO₂ im Bad?"),
        conversation.AssistantContent(agent_id=agent, content="543 ppm"),
    ]
    with chat_turn(Log, follow, "entry", agent, "epoch") as turn:
        assert not turn.previous(turn.scope(actor, "de"))[0]


@pytest.mark.asyncio
async def test_assist_two_turns_to_local_model(installed):
    hass, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(local_url="http://127.0.0.1", local_model="model")
    calls = []

    async def server(base, path, token, body, timeout):
        calls.append(body["messages"])
        return payload(
            "Rund 8849 Meter." if len(calls) == 1 else "Auf der Grenze zwischen Nepal und China."
        )

    rt.provider.health_supported = False  # This fixture implements chat only.
    rt.provider.request = server
    eid = er.async_get(hass).async_get_entity_id("conversation", "friday_local", entry.entry_id)

    async def say(text, cid=None):
        return await conversation.async_converse(hass, text, cid, Context(user_id=user.id), "de", eid)

    first = "Wie hoch ist der Mount Everest?"
    follow = "Und in welchem Land liegt er?"
    result = await say(first)
    second = await say(follow, result.conversation_id)
    assert "Nepal" in second.response.speech["plain"]["speech"]
    assert [r["content"] for r in calls[1][1:]] == [first, "Rund 8849 Meter.", follow]
    await say("Danke", result.conversation_id)
    await say(follow, result.conversation_id)
    assert len(calls) == 2


@pytest.mark.asyncio
async def test_observed_cold_start_and_per_request_accounting():
    p = Provider(None)
    states = []
    requests = []
    p.on_status = lambda: states.append(p.status)
    p.on_call = lambda: requests.append("post")
    p.request = AsyncMock(
        side_effect=[
            {"status": "idle", "is_idle_unloaded": True},
            payload(usage={"prompt_tokens": 60, "completion_tokens": 12}),
            payload(usage={"prompt_tokens": 64, "completion_tokens": 10}),
        ]
    )
    settings = {
        **DEFAULTS,
        "local_model": "small",
        "complex_model": "reasoner",
        "auto_model": False,
        "local_url": "http://127.0.0.1",
        "cold": True,
    }
    assert p.request.await_count == 0
    await p.answer(settings, "Beschreibe dies im Detail.", "de", complexity=True)
    await p.answer(settings, "Noch etwas?", "de", complexity=True)
    assert p.request.await_count == 3
    assert [c.args[1] for c in p.request.await_args_list] == [
        "/health?metrics=true",
        "/chat/completions",
        "/chat/completions",
    ]
    assert p.request.await_args_list[1].args[3]["model"] == "reasoner"
    assert p.request.await_args_list[1].args[3]["max_tokens"] == 512
    assert 12 < p.request.await_args_list[2].args[-1] <= settings["cold_timeout"]
    assert states == ["idle_unloaded", "starting", "ready", "busy", "ready"]
    assert len(requests) == 2 and p.usage["reported_calls"] == 2
    assert p.usage["prompt_tokens"] == 124 and p.usage["completion_tokens"] == 22


@pytest.mark.asyncio
async def test_actual_paid_usage_missing_usage_and_action_schema():
    p = Provider(None)
    settings = {
        **DEFAULTS,
        "local_model": "tiny",
        "local_url": "http://127.0.0.1",
        "paid_model": "priced",
        "paid_token": "test",
        "paid_input_price": 2,
        "paid_output_price": 4,
        "paid_budget": 1,
    }
    p.request = AsyncMock(
        side_effect=[payload(usage={"prompt_tokens": 10, "completion_tokens": 4}), payload()]
    )
    await p.answer(settings, "Frage?", "de", paid=True, history=[("Nur lokal", "Lokal")], complexity=True)
    await p.answer(settings, "Andere Frage?", "de", paid=True)
    assert p.usage == {
        "prompt_tokens": 10,
        "completion_tokens": 4,
        "reported_calls": 1,
        "missing_calls": 1,
        "estimated_usd": 36 / 1_000_000,
    }
    first = p.request.await_args_list[0].args[3]
    assert len(first["messages"]) == 2 and first["max_tokens"] == 128
    p.request = AsyncMock(
        return_value={
            "choices": [{"message": {"content": json.dumps({"intent": "off", "target_refs": ["e1"]})}}]
        }
    )
    with pytest.raises(Rejected, match="schema"):
        await p.select_control(settings, lambda: [], {"e1"}, "on")
    assert await p.select_control(settings, lambda: [], {"e1"}, "off") == "e1"


@pytest.mark.asyncio
async def test_chatlog_holds_text_and_marks_at_most_six_complete_pairs():
    class Log:
        conversation_id = "session"
        content = []

    msg = SimpleNamespace(lang="en")
    actor = SimpleNamespace(owner=True, shared=False, key="tenant-a", channel="assist:text")
    p = Provider(None)
    p.request = AsyncMock(return_value=payload("A short answer."))
    rt = SimpleNamespace(
        provider=p, settings={**DEFAULTS, "local_url": "http://127.0.0.1", "local_model": "model"}
    )
    for n in range(10):
        q = "What about Everest " + str(n) + "?"
        Log.content.append(conversation.UserContent(content=q))
        with chat_turn(Log, q, "entry", "agent", "epoch") as turn:
            answer, _ = await local_general_answer(
                rt, actor, msg, SimpleNamespace(), q, previous_general=n > 0
            )
            mark = turn.mark
        Log.content.append(conversation.AssistantContent(agent_id="agent", content=answer, native=mark))
    transmitted = p.request.await_args.args[3]["messages"]
    assert len(transmitted) == 14
    assert transmitted[1]["content"] == "What about Everest 3?"
    assert transmitted[-1]["content"] == "What about Everest 9?"
    q = "My secret token is 00000."
    Log.content.append(conversation.UserContent(content=q))
    with chat_turn(Log, q, "entry", "agent", "epoch") as turn:
        await local_general_answer(rt, actor, msg, SimpleNamespace(), q, previous_general=True)
        assert turn.mark is None and len(p.request.await_args.args[3]["messages"]) == 2


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "data,expected",
    [
        ({"status": "stopped", "is_idle_unloaded": True}, "offline"),
        ({"status": "ok", "is_idle_unloaded": False, "metrics": {"is_inferring": True}}, "busy"),
    ],
)
async def test_stopped_or_external_busy_server_receives_no_generation(data, expected):
    p = Provider(None)
    p.request = AsyncMock(return_value=data)
    settings = {**DEFAULTS, "local_model": "fixture", "local_url": "http://127.0.0.1", "cold": True}
    with pytest.raises(Rejected, match=expected):
        await p.answer(settings, "Example?", "en")
    assert p.request.await_count == 1 and p.calls == 0 and p.last_observed_status == expected


def test_standalone_article_is_not_a_follow_up():
    assert not general_followup("Was ist das Periodensystem?")
    assert general_followup("Wo liegt er?")


def test_detached_or_mismatched_chatlog_has_no_authorized_history():
    log = SimpleNamespace(content=[], conversation_id="session")
    with chat_turn(log, "Different text", "entry", "agent", "epoch") as turn:
        assert turn.user is None and turn.previous(b"scope") == ([], "")
    q = "A question?"
    log.content.append(conversation.UserContent(content=q))
    with chat_turn(log, q, "entry", "agent", "epoch") as turn:
        log.content[0] = conversation.UserContent(content="Interleaved")
        assert turn.previous(b"scope") == ([], "")


@pytest.mark.asyncio
async def test_new_subject_starts_a_new_chain():
    log = SimpleNamespace(content=[], conversation_id="session")
    actor = SimpleNamespace(owner=True, shared=False, key="a", channel="assist:text")
    p = Provider(None)
    p.request = AsyncMock(return_value=payload())
    rt = SimpleNamespace(
        provider=p, settings={**DEFAULTS, "local_url": "http://127.0.0.1", "local_model": "model"}
    )
    for n, q in enumerate(("Explain Everest.", "Explain photosynthesis.")):
        log.content.append(conversation.UserContent(content=q))
        with chat_turn(log, q, "entry", "agent", "epoch") as turn:
            answer, _ = await local_general_answer(
                rt, actor, SimpleNamespace(lang="en"), SimpleNamespace(), q, previous_general=n == 1
            )
            mark = turn.mark
        log.content.append(conversation.AssistantContent(agent_id="agent", content=answer, native=mark))
    assert len(p.request.await_args.args[3]["messages"]) == 2


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "reply,res",
    [
        ({"status": "ok", "is_idle_unloaded": False}, "ready"),
        ({"status": "loading", "is_idle_unloaded": False}, "starting"),
        ({}, "unknown"),
        (Rejected("model_missing"), "unknown"),
        (Rejected("provider_error"), "unknown"),
        (Rejected("auth"), "auth"),
    ],
)
async def test_health_probe_checks_capabilities_before_setting_status(reply, res):
    provider = Provider(None)
    provider.request = (
        AsyncMock(side_effect=reply) if isinstance(reply, Exception) else AsyncMock(return_value=reply)
    )
    if res == "auth":
        with pytest.raises(Rejected, match="auth"):
            await provider.cold_state("http://127.0.0.1/v1", "test")
        return
    assert await provider.cold_state("http://127.0.0.1/v1", "test") == res
    if provider.health_supported is False:
        assert await provider.cold_state("http://127.0.0.1/v1", "test") == res
        assert provider.request.await_count == 1
    assert provider.calls == 0


@pytest.mark.asyncio
async def test_provider_rejects_malformed_and_oversized_selector_without_dispatch():
    p = Provider(None)
    settings = {**DEFAULTS, "local_url": "http://127.0.0.1", "local_model": "model"}
    p.request = AsyncMock(return_value={})
    with pytest.raises(Rejected, match="schema"):
        await p.models(settings["local_url"], "")
    for doc in [
        {"choices": [{"message": {"content": "{}", "tool_calls": [{"id": "outside-contract"}]}}]},
        {"choices": [{"message": {"content": '{"data":123}'}}]},
    ]:
        p.request = AsyncMock(return_value=doc)
        with pytest.raises(Rejected, match="schema"):
            await p.select_control(settings, lambda: [], {"e1"}, "off")
    previous = p.calls
    with pytest.raises(Rejected, match="schema"):
        await p.select_control(settings, lambda: [], {"e1"}, "unsupported")
    with pytest.raises(Rejected, match="model_budget"):
        await p.select_read(settings, lambda: [{"role": "user", "content": "a" * 10000}], {"e1"})
    with pytest.raises(Rejected, match="model_missing"):
        await p.answer({**settings, "local_model": ""}, "Example?", "en")
    assert p.calls == previous
    p.request = AsyncMock(
        return_value={"choices": [{"message": {"content": '{"intent":"clarify","target_refs":[]}'}}]}
    )
    assert await p.select_control(settings, lambda: [], {"e1"}, "on") is None


@pytest.mark.asyncio
async def test_queued_requests_recheck_breaker_and_expiry(monkeypatch):
    import asyncio

    from custom_components.friday_local import provider as module

    p = Provider(None)
    p.request = AsyncMock(return_value=payload())
    settings = {**DEFAULTS, "local_url": "http://127.0.0.1", "local_model": "model"}
    settings["auto_model"] = False
    await p.slot.acquire()
    task = asyncio.create_task(p.answer(settings, "Example?", "en"))
    await asyncio.sleep(0)
    p.blocked_until = module.monotonic() + 1
    p.slot.release()
    with pytest.raises(Rejected, match="busy"):
        await task
    p.blocked_until = 0
    now = [10.0]
    monkeypatch.setattr(module, "monotonic", lambda: now[0])

    def expired_input():
        now[0] += 30
        return []

    with pytest.raises(Rejected, match="timeout"):
        await p.select_read(settings, expired_input, {"e1"})
    p.request.assert_not_awaited()


@pytest.mark.asyncio
async def test_wait_limit_keeps_call_counter_at_zero():
    p = Provider(None)
    await p.slot.acquire()
    try:
        with pytest.raises(Rejected, match="busy"):
            await p.answer(
                {**DEFAULTS, "local_url": "http://127.0.0.1", "local_model": "model"}, "Example?", "en"
            )
    finally:
        p.slot.release()
    assert p.calls == p.waiting == p.running == 0


@pytest.mark.asyncio
async def test_invalid_usage_and_network_reply_are_not_counted_as_billed_tokens(unused_tcp_port):
    import aiohttp
    from aiohttp import web

    p = Provider(None)
    p.request = AsyncMock(return_value=payload(usage={"prompt_tokens": True, "completion_tokens": -1}))
    await p.answer({**DEFAULTS, "local_url": "http://127.0.0.1", "local_model": "model"}, "Example?", "en")
    assert p.usage["reported_calls"] == 0 and p.usage["missing_calls"] == 1

    async def broken(req):
        return web.Response(text="{invalid")

    app = web.Application()
    app.router.add_get("/v1/models", broken)
    runner = web.AppRunner(app)
    await runner.setup()
    url = f"http://127.0.0.1:{unused_tcp_port}"
    async with aiohttp.ClientSession() as session:
        try:
            q = Provider(session)
            with pytest.raises(Rejected, match="offline"):
                await q.models(url, "")
            await web.TCPSite(runner, "127.0.0.1", unused_tcp_port).start()
            with pytest.raises(Rejected, match="schema"):
                await q.models(url, "")
        finally:
            await runner.cleanup()


@pytest.mark.asyncio
async def test_resource_preflight_refusal_occurs_before_network_queue_or_generation():
    p = Provider(None)
    p.before_generate = AsyncMock(side_effect=Rejected("busy"))
    p.request = AsyncMock()
    with pytest.raises(Rejected, match="busy"):
        await p.answer(
            {**DEFAULTS, "local_url": "http://127.0.0.1", "local_model": "model", "cold": True},
            "Example?",
            "en",
        )
    p.request.assert_not_awaited()
    assert p.calls == p.running == p.waiting == 0


async def test_bound_voice_public_context_isolated_from_other_profiles_and_channels(installed):
    from homeassistant.helpers import device_registry as dr

    hass, entry, owner = installed
    rt = entry.runtime_data
    registry = er.async_get(hass)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id, identifiers={("fixture", "voice")}, name="Shared room"
    )
    sat = registry.async_get_or_create("assist_satellite", "fixture", "profile", device_id=device.id)
    guest = await hass.auth.async_create_user("Voice")
    foreign = await hass.auth.async_create_user("Elsewhere")
    rt.settings.update(
        satellite=sat.entity_id,
        satellite_identity=rt.catalog.live(sat.entity_id).identity,
        satellite_device_id=device.id,
        guest_user=guest.id,
        local_url="http://127.0.0.1",
        local_model="fixture",
    )
    agent = registry.async_get_entity_id("conversation", "friday_local", entry.entry_id)
    answer = "Der Mount Everest ist rund 8.848,86 Meter hoch."
    p = rt.provider
    p.request = AsyncMock(return_value=payload(answer))
    first = "Wie hoch ist der Mount Everest?"
    follow = "Und in welchem Land liegt er?"

    async def say(text, cid=None, uid=None, speaker=sat.entity_id, dev=device.id):
        return await conversation.async_converse(
            hass, text, cid, Context(user_id=uid), "de", agent, dev, speaker
        )

    cid = (await say(first)).conversation_id
    p.request.return_value = payload("Auf der Grenze zwischen Nepal und China.")
    result = await say(follow, cid)
    assert "Nepal" in result.response.speech["plain"]["speech"]
    assert [m["content"] for m in p.request.await_args.args[3]["messages"][1:]] == [first, answer, follow]

    for uid, speaker, dev in (
        (foreign.id, sat.entity_id, device.id),
        (owner.id, None, None),
        (guest.id, "assist_satellite.other", device.id),
    ):
        cid = (await say(first)).conversation_id
        count = p.calls
        await say(follow, cid, uid, speaker, dev)
        assert p.calls == count

    cid = (await say(first)).conversation_id
    count = p.calls
    await say(follow)  # Same hardware, different HA conversation.
    assert p.calls == count
    rt.settings["guest_user"] = foreign.id
    await say(follow, cid)  # Same hardware, new delegated profile.
    assert p.calls == count
    cid = (await say(first)).conversation_id
    count = p.calls
    await say("Und in welchem Land liegt er laut Personalakte?", cid)
    assert p.calls == count

    # An unreviewed subject or a private-looking answer cannot seed a follow-up.
    for question, reply in (("Beschreibe Person Erika.", answer), (first, "Erika wohnt in Hamburg.")):
        p.request.return_value = payload(reply)
        cid = (await say(question)).conversation_id
        count = p.calls
        await say(follow, cid)
        assert p.calls == count


@pytest.mark.parametrize(
    "text,allowed",
    [
        ("It is approximately 8849 meters above sea level.", True),
        ("Nepal and China.", True),
        ("Erika wohnt in Berlin.", False),
        ("12345678 Meter hoch.", False),
        ("8849 Meter und 123 Meter", False),
        ("8849", False),
        ("8849 Everest", False),
        ("8849 m 😀", False),
        ("...", False),
    ],
)
def test_shared_answer_requires_public_vocabulary_and_bounded_quantities(text, allowed):
    from custom_components.friday_local.history import shared_answer

    assert shared_answer(text) is allowed
