"""Authenticated native Assist, SQLite Recorder and eight real loopback requests under load."""

import asyncio
from datetime import UTC, datetime, timedelta
from unittest.mock import patch

import pytest
from aiohttp import web
from homeassistant.components import conversation
from homeassistant.core import Context
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.chat_session import async_get_chat_session
from homeassistant.util.dt import get_default_time_zone
from test_history import payload
from test_household import create, grant, say
from test_v012 import serve
from test_v014 import bind
from test_v021_sources import start


@pytest.mark.parametrize("installed", ["recorder"], indirect=True)
async def test_eight_inferences_progress_device_recorder_and_timer(
    installed, loopback_install, unused_tcp_port
):
    h, entry, user = loopback_install
    assert h is installed[0]
    db = await start(h)
    rt = entry.runtime_data
    rt.settings.update(
        cold=True,
        everyday=True,
        warm_timeout=30,
        cold_timeout=45,
        diagnostic_trace=True,
        local_url=f"http://127.0.0.1:{unused_tcp_port}/v1",
        local_model="demo",
    )
    calls = []
    bind(h, "light", "turn_on turn_off", calls)
    lamp = create(h, "light", "desk", "Aurora")
    with patch.object(er, "utcnow", return_value=datetime.now(UTC) - timedelta(days=4)):
        eid = (
            er.async_get(h)
            .async_get_or_create(
                "sensor",
                "fixture",
                "air",
                original_name="Probe",
                original_device_class="temperature",
                unit_of_measurement="°C",
            )
            .entity_id
        )
    ts = (
        datetime.now(get_default_time_zone()).replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    )
    for seconds, value in [(-90000, "15"), (-43200, "29")]:
        h.states.async_set(
            eid, value, {"unit_of_measurement": "°C", "device_class": "temperature"}, timestamp=ts + seconds
        )
    await rt.catalog.rebuild()
    await grant(rt, user.id, [lamp], "control")
    await grant(rt, user.id, [eid], "read_only")
    await db.async_block_till_done()
    entered = asyncio.Event()
    release = asyncio.Event()
    requests = []
    checks = []

    async def probe(req):
        checks.append(req.path_qs)
        sleep = not requests
        return web.json_response(
            {
                "status": "idle" if sleep else "ok",
                "is_idle_unloaded": sleep,
                "model": "demo",
                "metrics": {"is_inferring": False},
            }
        )

    async def chat(req):
        requests.append(req.headers["X-Request-ID"])
        entered.set()
        await asyncio.wait_for(release.wait(), 20)
        return web.json_response(payload(f"Ergebnis {len(requests)}."))

    app = web.Application()
    app.router.add_get("/health", probe)
    app.router.add_post("/v1/chat/completions", chat)
    runner = await serve(unused_tcp_port, app)
    aid = er.async_get(h).async_get_entity_id("conversation", "friday_local", entry.entry_id)

    async def local(text, channel):
        return (await say(h, entry, user.id, text, channel))[0]

    progress = []
    try:
        for index in range(8):
            entered.clear()
            release.clear()
            ctx = Context(user_id=user.id)
            q = "Warum ist der Himmel blau?"
            with async_get_chat_session(h, None, context=ctx) as session:
                cid = session.conversation_id
                inp = conversation.ConversationInput(q, ctx, cid, None, None, "de", aid)
                events = []
                with conversation.async_get_chat_log(
                    h, session, inp, chat_log_delta_listener=lambda _, d: events.append(d)
                ) as log:
                    job = asyncio.create_task(conversation.async_converse(h, q, cid, ctx, "de", aid))
                    try:
                        await asyncio.wait_for(entered.wait(), 3)
                        if index == 0:
                            async with asyncio.timeout(3):
                                answer = await local("Schalte Aurora an", "local-lamp")
                                assert "Aurora" in answer and [x[:2] for x in calls] == [("turn_on", lamp)]
                                assert "29 °C" in await local(
                                    "Wie hoch war die Temperatur gestern maximal?", "local-history"
                                )
                                assert rt.traces[-1][1]["recorder_called"]
                                await local("Stelle einen Timer für fünf Minuten", "local-timer")
                                assert len(rt.db.jobs) == 1
                                await local("Beende den Timer", "local-timer")
                                assert not rt.db.jobs
                        # Native progress appears only after 1.5 s. Exercise both
                        # a long cold request and a warm request above that threshold.
                        if index < 2:
                            await asyncio.sleep(12.3 if not index else 1.8)
                        assert not job.done()
                    finally:
                        release.set()
                        response = await asyncio.wait_for(job, 4)
                    line = f"Ergebnis {index + 1}."
                    assert response.response.speech["plain"]["speech"] == line
                    assert sum(row.content == line for row in log.content) == 1
                    notices = [e.get("thinking_content") for e in events if e.get("thinking_content")]
                    assert len(notices) <= 1 and not any(e.get("content") for e in events)
                    progress.append(len(notices))
                    assert rt.traces[-1][1]["model_calls"] == 1
        assert progress[:2] == [1, 1] and len(requests) == len(set(requests)) == 8
        assert checks and not rt.paid.calls and len(calls) == 1
        print("PARALLEL021", len(requests), len(checks), progress)
    finally:
        release.set()
        await runner.cleanup()
