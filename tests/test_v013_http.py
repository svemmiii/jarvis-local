"""Real HA service / Assist and loopback HTTP. Long waits are intentional."""

import asyncio
import json
from time import monotonic

import pytest
from aiohttp import web
from homeassistant.core import Context
from homeassistant.helpers import entity_registry as er
from test_history import payload
from test_household import say
from test_v012 import serve


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "cold,delay,age",
    [
        (False, 13, 0),
        (False, 18, 0),
        (False, 25, 0),
        (False, 1, 1),
        (True, 1, 310),
        (True, 22.2, 0),
        (True, 23, 121),
        (True, 24, 301),
        (True, 24.5, 310),
        (True, 25, 601),
    ],
)
async def test_real_wait_budget(loopback_install, unused_tcp_port, cold, delay, age):
    hass, entry, user = loopback_install
    rt = entry.runtime_data
    rt.settings.update(
        cold=cold,
        warm_timeout=30,
        cold_timeout=45,
        diagnostic_trace=True,
        local_url=f"http://127.0.0.1:{unused_tcp_port}/v1",
        local_model="fixture",
    )
    if age:
        rt.provider.last_activity = monotonic() - age
        rt.provider.last_model = "fixture"
    entered = asyncio.Event()
    calls = []
    sleeping = cold and delay > 20

    async def status(request):
        return web.json_response(
            {"status": "idle" if sleeping else "ok", "is_idle_unloaded": sleeping, "model": "fixture"}
        )

    async def respond(request):
        calls.append(request.headers["X-Request-ID"])
        entered.set()
        if sleeping:
            await asyncio.sleep(14.2)
        await asyncio.sleep(delay - (14.2 if sleeping else 0))
        return web.json_response(payload("Erste Antwort.", {"prompt_tokens": 131, "completion_tokens": 12}))

    app = web.Application()
    app.router.add_get("/health", status)
    app.router.add_post("/v1/chat/completions", respond)
    runner = await serve(unused_tcp_port, app)
    try:
        question = "Wie hoch ist der Mount Everest?"

        async def ask():
            if age:
                return (await say(hass, entry, user.id, question))[0]
            aid = er.async_get(hass).async_get_entity_id("conversation", "friday_local", entry.entry_id)
            response = await hass.services.async_call(
                "conversation",
                "process",
                {"text": question, "agent_id": aid, "language": "de"},
                context=Context(user_id=user.id),
                blocking=True,
                return_response=True,
            )
            return response["response"]["speech"]["plain"]["speech"]

        task = asyncio.create_task(ask())
        await asyncio.wait_for(entered.wait(), 4)
        async with asyncio.timeout(1):
            assert "100" in (await say(hass, entry, user.id, "25 mal 4"))[0]
        assert await task == "Erste Antwort."
        d = rt.traces[-1][1]
        assert calls == [d["request_id"]] and d["model_calls"] == 1
        assert d["budget_s"] == (45 if sleeping else 30)
        assert delay < d["generation_budget_s"] <= d["budget_s"]
        assert d["http_status"] == 200 and d["prompt_tokens"] == 131 and d["completion_tokens"] == 12
        assert question not in json.dumps(d) and user.id not in json.dumps(d)
        print("HTTP-013", cold, age, delay, d["duration_ms"], d["generation_budget_s"])
    finally:
        await runner.cleanup()


@pytest.mark.parametrize("reason,count", [("Model is not loaded", 2), ("upstream timeout", 1)])
async def test_only_explicit_non_admission_gets_one_retry(loopback_install, unused_tcp_port, reason, count):
    hass, entry, user = loopback_install
    rt = entry.runtime_data
    rt.settings.update(
        cold=True,
        cold_timeout=45,
        diagnostic_trace=True,
        local_url=f"http://127.0.0.1:{unused_tcp_port}/v1",
        local_model="demo",
    )
    ids = []

    async def health(req):
        return web.json_response({"status": "ok", "model": "demo", "is_idle_unloaded": False})

    async def generate(req):
        ids.append(req.headers["X-Request-ID"])
        if len(ids) == 1:
            return web.json_response({"error": {"message": reason}}, status=503)
        return web.json_response(payload("Erst jetzt angenommen."))

    app = web.Application()
    app.router.add_get("/health", health)
    app.router.add_post("/v1/chat/completions", generate)
    runner = await serve(unused_tcp_port, app)
    try:
        answer, _ = await say(hass, entry, user.id, "Wie hoch ist der Mount Everest?")
        d = rt.traces[-1][1]
        assert len(ids) == count == d["model_calls"] and len(set(ids)) == 1
        if count == 2:
            assert (
                answer == "Erst jetzt angenommen."
                and d["rejected_status"] == 503
                and d["http_status"] == 200
            )
            assert 40 < d["generation_budget_s"] < 44.1 and d["budget_s"] == 45
        else:
            assert d["error"] == "provider_error" and d["http_status"] == 503
    finally:
        await runner.cleanup()


async def test_warm_expiry_and_occupied_slot(loopback_install, unused_tcp_port):
    hass, entry, user = loopback_install
    rt = entry.runtime_data
    rt.settings.update(
        cold=False,
        warm_timeout=15,
        auto_model=False,
        diagnostic_trace=True,
        local_url=f"http://127.0.0.1:{unused_tcp_port}/v1",
        local_model="model",
    )
    entered = asyncio.Event()
    release = asyncio.Event()

    async def reply(request):
        entered.set()
        await release.wait()
        return web.json_response(payload())

    app = web.Application()
    app.router.add_post("/v1/chat/completions", reply)
    runner = await serve(unused_tcp_port, app)
    try:
        task = asyncio.create_task(say(hass, entry, user.id, "Was ist Photosynthese?"))
        await asyncio.wait_for(entered.wait(), 3)
        await say(hass, entry, user.id, "Wie hoch ist der Mount Everest?")
        d = rt.traces[-1][1]
        assert (
            d["error"] == "busy"
            and d["timeout_kind"] == "queue"
            and d["model_calls"] == 0
            and d["phase_limit_s"] == 2
        )
        await task
        d = rt.traces[-1][1]
        assert (
            d["error"] == "timeout"
            and d["timeout_kind"] == "overall"
            and d["error_phase"] == "generation"
            and d["phase_limit_s"] == 15
        )
        assert 14900 < d["duration_ms"] < 16500 and rt.provider.calls == 1 and not rt.provider.running
        print("Warm deadline", d["duration_ms"])
    finally:
        release.set()
        await runner.cleanup()
