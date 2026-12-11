"""Loopback HTTP, bounded queues, response schemas and one-time paid consent."""

import asyncio
import json
from unittest.mock import AsyncMock

import aiohttp
import pytest
from aiohttp import web

from custom_components.friday_local.const import DEFAULTS, MAX_RESPONSE_BYTES
from custom_components.friday_local.model import Rejected
from custom_components.friday_local.provider import (
    Provider,
    decode_answer,
    local_base,
    prompt,
    quote,
)


def completion(text="Ein Test.", intent="answer"):
    return {"choices": [{"message": {"content": json.dumps({"intent": intent, "text": text})}}]}


@pytest.mark.parametrize(
    "base",
    [
        "https://example.com/v1",
        "http://192.0.2.1/v1",
        "http://127.0.0.1/v2",
        "http://name@127.0.0.1/v1",
        "http://127.0.0.1/v 1",
        "http://127.0.0.1/v1?token=redacted",
        "https://[::1]:0/v1",
    ],
)
def test_local_destination_boundary(base):
    with pytest.raises(Rejected, match="url"):
        local_base(base)


@pytest.mark.parametrize(
    "base,expected",
    [
        ("http://127.0.0.1:8080", "http://127.0.0.1:8080/v1"),
        ("https://[::1]/v1/", "https://[::1]/v1"),
        ("https://[fd00::1]:443", "https://[fd00::1]:443/v1"),
    ],
)
def test_local_endpoints(base, expected):
    assert local_base(base) == expected


@pytest.mark.parametrize(
    "response",
    [
        {},
        [],
        {"choices": []},
        completion(intent="control"),
        completion(text=" "),
        completion(text="x" * 3001),
        {"choices": [{"message": {"content": "{}", "tool_calls": [{"id": "outside-contract"}]}}]},
        {"choices": [{"message": {"content": '{"intent":"answer","text":"ok","extra":3}'}}]},
        {"choices": [{"message": {"content": "not JSON"}}]},
    ],
)
def test_only_spoken_schema_is_accepted(response):
    with pytest.raises(Rejected, match="schema"):
        decode_answer(response)


def test_current_question_only_and_bounded():
    settings = {**DEFAULTS, "paid_token": "not-for-model", "owner": "private-owner"}
    msgs = prompt("Wie hoch ist der Mount Everest?", "de", settings)
    assert [row["role"] for row in msgs] == ["system", "user"]
    assert msgs[-1]["content"] == "Wie hoch ist der Mount Everest?"
    assert all(v not in str(msgs) for v in ("not-for-model", "private-owner"))
    with pytest.raises(Rejected, match="model_budget"):
        prompt("ä" * 1200, "de", settings)


@pytest.mark.parametrize("value", [0, -5, float("nan"), float("inf"), None])
def test_invalid_price_refused(value):
    with pytest.raises(Rejected, match="paid_disabled"):
        quote({"paid_input_price": 1, "paid_output_price": value, "paid_budget": 1})


@pytest.mark.asyncio
async def test_real_local_http_roundtrip(unused_tcp_port):
    received = []

    async def route(req):
        received.append(
            (
                req.method,
                req.path,
                req.headers.get("Authorization"),
                await req.json() if req.method == "POST" else None,
            )
        )
        if req.path.endswith("/models"):
            return web.json_response({"data": [{"id": "fixture-model"}]})
        return web.json_response(completion())

    app = web.Application()
    app.router.add_route("*", "/v1/{tail:.*}", route)
    runner = web.AppRunner(app)
    await runner.setup()
    try:
        await web.TCPSite(runner, "127.0.0.1", unused_tcp_port).start()
        url = f"http://127.0.0.1:{unused_tcp_port}"
        async with aiohttp.ClientSession() as session:
            provider = Provider(lambda: session)
            assert not received
            assert await provider.models(url, "fixture-key") == ["fixture-model"]
            settings = {
                **DEFAULTS,
                "local_url": url,
                "local_token": "fixture-key",
                "local_model": "fixture-model",
            }
            assert await provider.answer(settings, "Wie hoch ist der Mount Everest?", "de") == (
                "Ein Test.",
                False,
            )
            assert provider.calls == 1 and provider.status == "ready"
        assert [r[:3] for r in received] == [
            ("GET", "/v1/models", "Bearer fixture-key"),
            ("POST", "/v1/chat/completions", "Bearer fixture-key"),
        ]
        assert set(received[1][3]) == {"model", "messages", "max_tokens", "stream"}
    finally:
        await runner.cleanup()


@pytest.mark.parametrize(
    "status,expected",
    [(401, "auth"), (429, "busy"), (500, "provider_error"), (302, "provider_error"), (999, "schema")],
)
@pytest.mark.asyncio
async def test_http_errors_and_size_cap(unused_tcp_port, status, expected):
    hits = []

    async def route(req):
        hits.append(req.path)
        if status == 999:
            return web.Response(body=b"x" * (MAX_RESPONSE_BYTES + 1))
        return web.Response(status=status, headers={"Location": "/unexpected"} if status == 302 else {})

    app = web.Application()
    app.router.add_route("*", "/{tail:.*}", route)
    runner = web.AppRunner(app)
    await runner.setup()
    try:
        await web.TCPSite(runner, "127.0.0.1", unused_tcp_port).start()
        async with aiohttp.ClientSession() as session:
            p = Provider(session)
            with pytest.raises(Rejected, match=expected):
                await p.models(f"http://127.0.0.1:{unused_tcp_port}", "")
        assert hits == ["/v1/models"]
    finally:
        await runner.cleanup()


@pytest.mark.asyncio
async def test_queue_bound_and_cancel():
    event = asyncio.Event()
    entered = asyncio.Event()
    settings = {**DEFAULTS, "local_url": "http://127.0.0.1", "local_model": "fixture", "auto_model": False}
    p = Provider(None)

    async def request(*args):
        entered.set()
        await event.wait()
        return completion()

    p.request = request
    leader = asyncio.create_task(p.answer(settings, "Example?", "en"))
    await entered.wait()
    waiting = [asyncio.create_task(p.answer(settings, "Example?", "en")) for _ in range(4)]
    try:
        await asyncio.sleep(0)
        assert p.waiting == 4 and p.running == 1
        with pytest.raises(Rejected, match="busy"):
            await p.answer(settings, "Example?", "en")
        leader.cancel()
        for task in waiting:
            task.cancel()
    finally:
        event.set()
        await asyncio.gather(leader, *waiting, return_exceptions=True)
    assert p.waiting == p.running == 0
    assert await p.answer(settings, "Example?", "en") == ("Ein Test.", False)


@pytest.mark.asyncio
async def test_breaker_counts_consecutive_transient_errors():
    settings = {**DEFAULTS, "local_url": "http://127.0.0.1", "local_model": "fixture", "auto_model": False}
    p = Provider(None)
    p.request = AsyncMock(side_effect=Rejected("offline"))
    for _ in range(3):
        with pytest.raises(Rejected, match="offline"):
            await p.answer(settings, "Example?", "en")
    with pytest.raises(Rejected, match="busy"):
        await p.answer(settings, "Example?", "en")
    assert p.request.await_count == 3
    p.blocked_until = 0
    p.request = AsyncMock(return_value=completion(intent="clarify"))
    assert await p.answer(settings, "Example?", "en") == ("Ein Test.", True)
    assert p.failures == 0


@pytest.mark.asyncio
async def test_cancel_and_confirm_one_paid_question(installed):
    from homeassistant.components import conversation
    from homeassistant.core import Context
    from homeassistant.helpers import entity_registry as er

    hass, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(
        paid_model="priced-model",
        paid_token="fixture-token",
        paid_input_price=1,
        paid_output_price=2,
        paid_budget=0.1,
    )
    rt.paid.answer = AsyncMock(return_value=("Eine Antwort.", False))
    eid = er.async_get(hass).async_get_entity_id("conversation", "friday_local", entry.entry_id)

    async def say(line, cid=None):
        msg = await conversation.async_converse(hass, line, cid, Context(user_id=user.id), "de", eid)
        return msg.response.speech["plain"]["speech"], msg.conversation_id

    question = "Wie hoch ist der Mount Everest?"
    first, cid = await say(question)
    assert "priced-model" in first
    await say("Nein", cid)
    await say("Ja", cid)
    rt.paid.answer.assert_not_awaited()
    first, cid = await say(question)
    assert "priced-model" in first
    assert (await say("Ja", cid))[0] == "Eine Antwort."
    await say("Ja", cid)
    rt.paid.answer.assert_awaited_once_with(rt.settings, question, "de", paid=True)


@pytest.mark.asyncio
async def test_real_request_timeout_and_later_recovery(unused_tcp_port):
    waiting = asyncio.Event()
    entered = asyncio.Event()

    async def route(req):
        if req.path.endswith("/delay"):
            entered.set()
            await waiting.wait()
        return web.json_response({"data": []})

    app = web.Application()
    app.router.add_get("/v1/{tail:.*}", route)
    runner = web.AppRunner(app)
    await runner.setup()
    try:
        await web.TCPSite(runner, "127.0.0.1", unused_tcp_port).start()
        base = f"http://127.0.0.1:{unused_tcp_port}/v1"
        async with aiohttp.ClientSession() as session:
            p = Provider(session)
            with pytest.raises(Rejected, match="timeout"):
                await p.request(base, "/delay", "", timeout=0.15)
            assert entered.is_set()
            waiting.set()
            assert await p.models(base, "") == []
    finally:
        waiting.set()
        await runner.cleanup()


@pytest.mark.asyncio
async def test_slow_provider_leaves_local_action_available(installed):
    from homeassistant.components import conversation
    from homeassistant.core import Context
    from homeassistant.helpers import entity_registry as er

    from custom_components.friday_local import admin

    hass, entry, owner = installed
    rt = entry.runtime_data
    registry = er.async_get(hass)
    lamp = registry.async_get_or_create(
        "light",
        "fixture",
        "provider_fixture",
        suggested_object_id="provider_fixture",
        original_name="Testlampe",
    )
    agent = registry.async_get_entity_id("conversation", "friday_local", entry.entry_id)
    hass.states.async_set(lamp.entity_id, "off")
    await rt.catalog.rebuild()
    plan = await admin.prepare(rt, owner.id, "selected", "control", [lamp.entity_id])
    await admin.apply(rt, owner.id, plan["token"])

    async def turn_on(call):
        assert call.context.user_id == owner.id
        hass.states.async_set(call.data["entity_id"], "on", context=call.context)

    hass.services.async_register("light", "turn_on", turn_on)
    entered, finish = asyncio.Event(), asyncio.Event()

    async def delayed(*args):
        entered.set()
        await finish.wait()
        return completion()

    rt.settings.update(local_url="http://127.0.0.1", local_model="fixture")
    rt.provider.health_supported = False  # This fixture implements chat only.
    rt.provider.request = delayed

    async def say(text):
        return await conversation.async_converse(hass, text, None, Context(user_id=owner.id), "de", agent)

    pending = asyncio.create_task(say("Wie hoch ist der Mount Everest?"))
    try:
        async with asyncio.timeout(3):
            await entered.wait()
            result = await say("Schalte die Testlampe ein")
        assert "eingeschaltet" in result.response.speech["plain"]["speech"]
        assert not pending.done() and rt.provider.calls == 1
        assert hass.states.get(lamp.entity_id).state == "on"
    finally:
        finish.set()
        await pending
