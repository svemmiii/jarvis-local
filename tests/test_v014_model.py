"""Inspect actual HTTP bodies, cross-topic references and standby with cold=False."""

import asyncio
from time import monotonic

from aiohttp import web
from test_history import payload
from test_household import say
from test_v012 import serve

from custom_components.friday_local.history import reported_difference


async def test_public_references_and_joke(loopback_install, unused_tcp_port):
    hass, entry, user = loopback_install
    rt = entry.runtime_data
    rt.settings.update(
        local_url=f"http://127.0.0.1:{unused_tcp_port}/v1", local_model="demo", diagnostic_trace=True
    )
    calls = []
    answers = [
        "Der Mount Everest ist 8.848,86 Meter hoch.",
        "Er liegt zwischen Nepal und China.",
        "Der K2 ist 8.611 Meter hoch.",
        "Ein Witz mit einem Buch.",
        "Ein anderer Witz mit einem Buchstaben.",
        "Die Pointe dreht sich um den Buchstaben.",
    ]

    async def api(req):
        calls.append((await req.json())["messages"])
        return web.json_response(payload(answers[len(calls) - 1]))

    app = web.Application()
    app.router.add_post("/v1/chat/completions", api)
    runner = await serve(unused_tcp_port, app)
    try:
        for i, line in enumerate(
            [
                "Wie hoch ist der Mount Everest?",
                "In welchem Land liegt er?",
                "Wie hoch ist der zweithöchste Berg?",
                "Wieviel niedriger ist der?",
                "Erzähl mir einen Witz",
                "Noch einen",
                "Warum ist der lustig?",
            ]
        ):
            answer, _ = await say(hass, entry, user.id, line, "mountains")
            if i == 3:
                assert "237,86" in answer and len(calls) == 3, (line, answer)
            else:
                assert answers[i if i < 3 else i - 1] in answer, (line, answer, len(calls))
        assert (
            answers[0] in str(calls[2]) and answers[4] in str(calls[-1]) and "Everest" not in str(calls[-1])
        )
        for bad in (
            ["Es sind 6 Meter.", "Das sind 2 m."],
            ["Der Berg ist 23 m hoch.", "Der Berg ist 19 m hoch."],
            ["Der Gipfel ist zwischen 12 m und 21 m hoch."],
        ):
            assert not reported_difference(
                "Wie viel höher ist der?", [("?", v) for v in bad], rt.messages("de")
            )
    finally:
        await runner.cleanup()


async def test_real_auto_idle_153s(loopback_install, unused_tcp_port):
    hass, entry, user = loopback_install
    rt = entry.runtime_data
    rt.settings.update(
        local_url=f"http://127.0.0.1:{unused_tcp_port}/v1",
        local_model="demo",
        diagnostic_trace=True,
        cold=False,
        cold_timeout=45,
    )
    rt.provider.last_activity = monotonic() - 153
    rt.provider.last_model = "demo"
    calls = []
    entered = asyncio.Event()

    async def status(req):
        calls.append(req.path_qs)
        return web.json_response({"status": "idle", "is_idle_unloaded": True, "model": "demo"})

    async def api(req):
        calls.append((await req.json())["messages"])
        entered.set()
        await asyncio.sleep(30.35)
        return web.json_response(payload("Eine Wolke findet ihre Freundin wieder."))

    app = web.Application()
    app.router.add_get("/health", status)
    app.router.add_post("/v1/chat/completions", api)
    runner = await serve(unused_tcp_port, app)
    try:
        story = asyncio.create_task(say(hass, entry, user.id, "Erzähl mir eine kurze Geschichte", "long"))
        await asyncio.wait_for(entered.wait(), 2)
        assert (
            "FRIDAY" in (await asyncio.wait_for(say(hass, entry, user.id, "Wer bist du?", "short"), 1))[0]
        )
        answer, _ = await story
        d = rt.traces[-1][1]
        assert "Wolke" in answer and len(calls) == 2 and "metrics=true" in calls[0], (answer, d)
        assert (
            d["model_state"] == "idle_unloaded"
            and d["budget_s"] == 45
            and d["model_calls"] == 1
            and d["duration_ms"] > 30000
        )
        print("AUTO_IDLE_153", d["duration_ms"], d["generation_budget_s"])
    finally:
        await runner.cleanup()
