"""Inspect actual role messages, not model accuracy or physical tablet behaviour."""

import asyncio
import json
from unittest.mock import AsyncMock

from aiohttp import web
from homeassistant.auth.const import GROUP_ID_USER
from test_history import payload
from test_household import say
from test_v012 import serve

from custom_components.friday_local.model import Rejected


async def test_story_chain_and_open_question(loopback_install, unused_tcp_port):
    hass, entry, user = loopback_install
    rt = entry.runtime_data
    url = f"http://127.0.0.1:{unused_tcp_port}/v1"
    who = await hass.auth.async_create_user("Different", group_ids=[GROUP_ID_USER])
    rt.settings.update(
        diagnostic_trace=True,
        profile_readers=[who.id],
        profile_name="PrivateName",
        honorific="PrivateTitle",
    )
    calls = []

    async def api(req):
        body = await req.json()
        messages = body["messages"]
        assert "Private" not in str(body)
        calls.append(messages)
        if "zweithöchste" in messages[-1]["content"]:
            return web.json_response(
                {
                    "choices": [
                        {
                            "message": {
                                "content": json.dumps({"intent": "clarify", "text": "Welche Rangliste?"})
                            }
                        }
                    ]
                }
            )
        return web.json_response(
            payload("Fiktive Antwort " + str(len(calls)), {"prompt_tokens": 121, "completion_tokens": 18})
        )

    app = web.Application()
    app.router.add_post("/v1/chat/completions", api)
    runner = await serve(unused_tcp_port, app)
    try:
        story, cid = await say(hass, entry, user.id, "Erzähl mir eine kurze Geschichte")
        assert "Hafen" in story
        second, cid = await say(hass, entry, user.id, "Erzähl sie weiter", cid)
        assert "Pfote" in second, second
        rt.settings.update(local_url=url, local_model="demo")
        line, cid = await say(hass, entry, user.id, "Und dann?", cid)
        assert "Fiktive" in line, line
        assert [x["content"] for x in calls[-1] if x["role"] == "assistant"] == [story, second]
        line, cid = await say(hass, entry, user.id, "Wie geht die Geschichte weiter?", cid)
        assert "Fiktive" in line and len(calls[-1]) == 8
        await say(hass, entry, who.id, "Mach weiter", cid)
        assert len(calls) == 2
        for i, q in enumerate(("Erzähl mir einen Witz", "Erzähl mir noch einen", "Noch einen")):
            line, cid = await say(hass, entry, user.id, q, cid)
            assert "Fiktive" in line and len(calls[-1]) == 2 + 2 * i, (q, line)
        assert "Geschichte" in (await say(hass, entry, user.id, "Erzähl sie weiter", cid))[0]
        for q in [
            "Wie hoch ist der Mount Everest?",
            "In welchem Land liegt er?",
            "Wie hoch ist der zweithöchste Berg?",
            "Wie viel niedriger ist dieser?",
            "Erklär das genauer",
        ]:
            before = len(calls)
            line, cid = await say(hass, entry, user.id, q, cid)
            if q == "Wie viel niedriger ist dieser?":
                assert "belegte Höhe" in line and len(calls) == before
            else:
                assert "Fiktive" in line or "Rangliste" in line, (q, line)
            assert "Everest" in str(calls[-1]) and "Witz" not in str(calls[-1])
        assert "not a fact" in calls[-1][0]["content"]
        assert "Rangliste" in str(calls[-1]) and "belegte Höhe" in str(calls[-1])
        line, cid = await say(hass, entry, user.id, "Warum ist der Himmel blau?", cid)
        assert "Fiktive" in line and len(calls[-1]) == 2 and "Everest" not in str(calls[-1])
    finally:
        await runner.cleanup()


async def test_story_break_and_repeat(installed):
    hass, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(local_url="http://127.0.0.1", local_model="fixture", diagnostic_trace=True)
    rt.provider.health_supported = False  # This fixture implements chat only.
    rt.provider.request = AsyncMock(
        side_effect=[
            payload("Ein anderer Text."),
            Rejected("timeout"),
            Rejected("timeout"),
            payload("Witz A"),
            payload("Witz A"),
        ]
    )
    line, cid = await say(hass, entry, user.id, "Schreib eine Geschichte")
    assert line == "Ein anderer Text."
    line, cid = await say(hass, entry, user.id, "Mach weiter", cid)
    assert "fortsetzen" in line and rt.traces[-1][1]["provider_error"] == "timeout"
    line, cid = await say(hass, entry, user.id, "Erzähl mir eine Geschichte")
    assert "zu lange" in line and "Hafen" in line, line
    a, cid = await say(hass, entry, user.id, "Erzähl mir einen Witz", cid)
    b, cid = await say(hass, entry, user.id, "Noch einen", cid)
    assert a != b and rt.traces[-1][1]["provider_error"] == "repeated_creative"
    rt.settings.update(local_url="")
    for request in ("Schreib mir eine Geschichte", "Erzähl sie weiter", "Und dann?", "Mach weiter"):
        line, cid = await say(hass, entry, user.id, request, cid)
        assert line
    assert "fortsetzen" in line


async def test_http_slow_status_client_abort_and_reload(loopback_install, unused_tcp_port):
    hass, entry, user = loopback_install
    rt = entry.runtime_data
    rt.settings.update(
        local_url=f"http://127.0.0.1:{unused_tcp_port}/v1",
        local_model="fixture",
        cold=True,
        diagnostic_trace=True,
    )
    requests = []
    release = asyncio.Event()
    entered = asyncio.Event()

    async def health(req):
        await asyncio.sleep(2.15)
        return web.json_response({"status": "ok", "is_idle_unloaded": False})

    async def api(req):
        requests.append(req.path)
        if len(requests) > 1:
            entered.set()
            await release.wait()
        return web.json_response(payload("OK"))

    app = web.Application()
    app.router.add_get("/health", health)
    app.router.add_post("/v1/chat/completions", api)
    runner = await serve(unused_tcp_port, app)
    try:

        async def ask():
            return await say(hass, entry, user.id, "Wie hoch ist der Mount Everest?")

        assert (await ask())[0] == "OK"
        d = rt.traces[-1][1]
        assert d["health_result"] == "timeout" and d["budget_s"] == 60 and d["model_calls"] == 1
        pending = asyncio.create_task(ask())
        await asyncio.wait_for(entered.wait(), 3)
        pending.cancel()
        import pytest

        with pytest.raises(asyncio.CancelledError):
            await pending
        assert rt.traces[-1][1]["result"] == "caller_cancelled" and not rt.provider.running
        entered.clear()
        pending = asyncio.create_task(ask())
        await asyncio.wait_for(entered.wait(), 3)
        assert await hass.config_entries.async_reload(entry.entry_id)
        await asyncio.gather(pending, return_exceptions=True)
        assert not rt.provider.running and rt.closed and len(requests) == 3
    finally:
        release.set()
        await runner.cleanup()


async def test_real_deadline_keeps_only_local_story(loopback_install, unused_tcp_port):
    hass, entry, owner = loopback_install
    rt = entry.runtime_data
    release = asyncio.Event()
    calls = []

    async def stalled(req):
        calls.append(await req.json())
        await release.wait()
        return web.json_response(payload("Too late."))

    app = web.Application()
    app.router.add_post("/v1/chat/completions", stalled)
    runner = await serve(unused_tcp_port, app)
    rt.settings.update(
        diagnostic_trace=True,
        warm_timeout=15,
        auto_model=False,
        cold=False,
        local_url=f"http://127.0.0.1:{unused_tcp_port}/v1",
        local_model="fixture",
    )
    try:
        line, cid = await say(hass, entry, owner.id, "Erzähl mir eine Geschichte.")
        d = rt.traces[-1][1]
        assert "zu lange" in line and "Hafen" in line and "Too late" not in line, line
        assert d["timeout_kind"] == "overall" and d["error_phase"] == "generation"
        assert d["fallback"] == "local_collection" and len(calls) == 1 and not rt.provider.running
        rt.settings["local_url"] = ""
        line, _ = await say(hass, entry, owner.id, "Und dann?", cid)
        assert "Pfote" in line, line
    finally:
        release.set()
        await runner.cleanup()


async def test_wrong_model_fact_and_truncation_are_separate(loopback_install, unused_tcp_port):
    hass, entry, user = loopback_install
    rt = entry.runtime_data
    rt.settings.update(
        diagnostic_trace=True, local_url=f"http://127.0.0.1:{unused_tcp_port}/v1", local_model="fixture"
    )
    bodies = []

    async def reply(req):
        bodies.append(await req.json())
        if len(bodies) == 1:
            return web.json_response(payload("Der Mount Everest ist nur 27 Meter hoch."))
        return web.json_response(
            {
                "choices": [
                    {
                        "message": {"content": '{"intent":"answer","text":"Abbruch'},
                        "finish_reason": "length",
                    }
                ]
            }
        )

    app = web.Application()
    app.router.add_post("/v1/chat/completions", reply)
    runner = await serve(unused_tcp_port, app)
    try:
        bad, cid = await say(hass, entry, user.id, "Wie hoch ist der Mount Everest?")
        assert "27 Meter" in bad and rt.traces[-1][1]["model_result"] == "answer"
        line, _ = await say(hass, entry, user.id, "Wo liegt er?", cid)
        assert "Abbruch" not in line and rt.traces[-1][1]["error_phase"] == "response"
        assert bodies[-1]["messages"][-2]["content"] == bad and len(bodies) == 2
        assert rt.traces[-1][1]["prompt_tokens"] is None
    finally:
        await runner.cleanup()
