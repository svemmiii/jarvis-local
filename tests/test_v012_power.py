"""Real local HTTP responses and service dispatch during a simulated tablet cold start."""

import asyncio
from time import monotonic, time

import pytest
from aiohttp import web
from test_history import payload
from test_household import create, grant, say
from test_v012 import serve

from custom_components.friday_local.bindings import pin


@pytest.mark.asyncio
async def test_unloaded_warm_generation_beyond_twelve_and_idle_stop(loopback_install, unused_tcp_port):
    hass, entry, owner = loopback_install
    rt = entry.runtime_data
    url = f"http://127.0.0.1:{unused_tcp_port}/v1"
    start = create(hass, "script", "start_fixture", "Start fixture")
    stop = create(hass, "script", "stop_fixture", "Stop fixture")
    await rt.catalog.rebuild()
    rt.settings.update(
        cold=True,
        cold_timeout=45,
        local_url=url,
        local_model="fixture",
        diagnostic_trace=True,
        stop_idle_minutes=1,
        stop_script=pin(rt, stop, "script"),
        stop_base=url,
        wake_script=pin(rt, start, "script"),
        wake_base=url,
    )
    # 0.2.1 requires explicit consent and a verified restart path even for an
    # existing HA stop script. Keep the original concurrency and dispatch assertions.
    from custom_components.friday_local.maintenance import DEFAULT

    rt.settings.update(presence_enabled=True)
    tracker = create(hass, "device_tracker", "vacant", "GPS 1", value="unknown")
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [tracker])
    await grant(rt, owner.id, [tracker], "role", role="gps")
    rt.presence.bind()
    hass.states.async_set(tracker, "not_home", {"gps_timestamp": time()})
    rt.presence.update()
    assert rt.presence.state == "away" and rt.presence.reason == "gps"
    await rt.maintenance.configure(
        owner, dict(DEFAULT, confirm=True, exclusive=True, automatic=True, restart=True, stop=True)
    )
    paths, stop_calls = [], []
    generation = asyncio.Event()
    release_stop = asyncio.Event()
    stop_started = asyncio.Event()
    unloaded = True

    async def health(req):
        paths.append(req.path)
        return web.json_response(
            {
                "status": "idle" if unloaded else "ok",
                "is_idle_unloaded": unloaded,
                "model": "fixture",
                "metrics": {"is_inferring": False},
            }
        )

    async def answer(req):
        nonlocal unloaded
        paths.append(req.path)
        if unloaded:
            generation.set()
            await asyncio.sleep(12.3)
            unloaded = False
        return web.json_response(payload("HTTP-Antwort", {"prompt_tokens": 88, "completion_tokens": 5}))

    async def stop_service(call):
        stop_calls.append(call.context.user_id)
        stop_started.set()
        await release_stop.wait()

    hass.services.async_register("script", stop.split(".")[1], stop_service)
    app = web.Application()
    app.router.add_get("/health", health)
    app.router.add_post("/v1/chat/completions", answer)
    rt.provider.last_activity = monotonic()
    rt.provider.last_model = "fixture"
    # Recent success plus a ready status must never impose a 12 s generation budget.
    rt.provider.set_status("ready")
    runner = await serve(unused_tcp_port, app)
    try:
        assert not paths and not rt.stop_handle
        first = asyncio.create_task(say(hass, entry, owner.id, "Wie hoch ist der Mount Everest?"))
        await asyncio.wait_for(generation.wait(), 3)
        rt.start_server_stop()
        assert rt.stop_task is None and rt.provider.running == 1
        async with asyncio.timeout(1):
            local, _ = await say(hass, entry, owner.id, "Was sind 25 mal 4?")
            assert "100" in local
        assert (await first)[0] == "HTTP-Antwort"
        trace = rt.traces[-1][1]
        assert trace["stage"] == "generation" and trace["model_state"] == "idle_unloaded"
        assert 12_000 < trace["api_ms"] < 45_000 and 12 < trace["generation_budget_s"] <= 45
        assert rt.stop_handle and rt.provider.calls == 1
        assert (await say(hass, entry, owner.id, "Was ist Photosynthese?"))[0] == "HTTP-Antwort"
        assert rt.traces[-1][1]["model_state"] == "ready" and rt.provider.calls == 2
        # The second completion rescheduled the single idle timer. Fire its callback.
        rt.stop_handle.cancel()
        rt.start_server_stop()
        await asyncio.wait_for(stop_started.wait(), 2)
        next_request = asyncio.create_task(say(hass, entry, owner.id, "Wie hoch ist der Mount Everest?"))
        await asyncio.sleep(0)
        assert rt.provider.calls == 2
        release_stop.set()
        assert (await next_request)[0] == "HTTP-Antwort" and rt.provider.calls == 3
        assert stop_calls == [owner.id] and paths.count("/v1/chat/completions") == 3
        assert rt.stop_handle
        await rt.close()
        assert rt.stop_handle is None
    finally:
        release_stop.set()
        await runner.cleanup()


@pytest.mark.asyncio
async def test_stopped_server_starts_once_and_unreachable_offline_no_paid(
    loopback_install, unused_tcp_port
):
    hass, entry, owner = loopback_install
    rt = entry.runtime_data
    url = f"http://127.0.0.1:{unused_tcp_port}/v1"
    script = create(hass, "script", "wake_fixture", "Start fixture")
    await rt.catalog.rebuild()
    rt.settings.update(
        cold=True, cold_timeout=45, local_url=url, local_model="fixture", diagnostic_trace=True
    )
    line, _ = await say(hass, entry, owner.id, "Wie hoch ist der Mount Everest?")
    assert rt.last_error == "offline" and rt.provider.calls == rt.paid.calls == 0
    assert rt.traces[-1][1]["stage"] == "readiness"
    assert rt.traces[-1][1]["transport_error"] == "refused"
    rt.settings.update(wake_base=url, wake_script=pin(rt, script, "script"))
    starts, runners = [], []
    app = web.Application()

    async def health(req):
        return web.json_response({"status": "loading", "is_idle_unloaded": False})

    async def generate(req):
        return web.json_response(payload("Bereit."))

    app.router.add_get("/health", health)
    app.router.add_post("/v1/chat/completions", generate)

    async def wake(call):
        starts.append((call.data["entity_id"], call.context.user_id))
        runners.append(await serve(unused_tcp_port, app))

    hass.services.async_register("script", "turn_on", wake)
    try:
        line, _ = await say(hass, entry, owner.id, "Wie hoch ist der Mount Everest?")
        assert line == "Bereit." and starts == [(script, owner.id)]
        assert rt.provider.calls == 1 and rt.paid.calls == 0
        assert rt.traces[-1][1]["model_state"] == "starting"
        assert rt.traces[-1][1]["stages"][-3:] == ["wake_script", "wait_server", "generation"]
    finally:
        for runner in runners:
            await runner.cleanup()


@pytest.mark.asyncio
async def test_truncation_and_failure_phase_have_no_automatic_retry(loopback_install, unused_tcp_port):
    hass, entry, owner = loopback_install
    rt = entry.runtime_data
    rt.settings.update(
        local_url=f"http://127.0.0.1:{unused_tcp_port}/v1", local_model="local", diagnostic_trace=True
    )
    bodies = []

    async def answer(req):
        bodies.append(await req.json())
        data = payload("Unvollständige Ausgabe", {"prompt_tokens": 20, "completion_tokens": 128})
        data["choices"][0]["finish_reason"] = "length"
        return web.json_response(data)

    app = web.Application()
    app.router.add_post("/v1/chat/completions", answer)
    runner = await serve(unused_tcp_port, app)
    try:
        line, _ = await say(hass, entry, owner.id, "Wie hoch ist der Mount Everest?")
        assert line == rt.messages("de").say("model_truncated")
        trace = rt.traces[-1][1]
        assert trace["stage"] == "generation" and trace["error"] == "model_truncated"
        assert trace["completion_tokens"] == 128 and len(bodies) == 1 and rt.paid.calls == 0
    finally:
        await runner.cleanup()


@pytest.mark.asyncio
async def test_real_total_timeout_reports_stage_without_retry(loopback_install, unused_tcp_port):
    hass, entry, owner = loopback_install
    rt = entry.runtime_data
    rt.settings.update(
        cold=True,
        cold_timeout=15,
        auto_model=False,
        local_url=f"http://127.0.0.1:{unused_tcp_port}/v1",
        local_model="fixture",
        diagnostic_trace=True,
    )
    release = asyncio.Event()
    entered = asyncio.Event()

    async def health(req):
        return web.json_response(
            {"status": "ok", "model": "different-resident-model", "is_idle_unloaded": False}
        )

    async def generate(req):
        entered.set()
        await release.wait()
        return web.json_response(payload())

    app = web.Application()
    app.router.add_get("/health", health)
    app.router.add_post("/v1/chat/completions", generate)
    runner = await serve(unused_tcp_port, app)
    try:
        start = monotonic()
        result, _ = await say(hass, entry, owner.id, "Wie hoch ist der Mount Everest?")
        elapsed = monotonic() - start
        assert entered.is_set() and 14.5 <= elapsed < 18 and rt.provider.calls == 1
        assert result == rt.messages("de").say("timeout")
        trace = rt.traces[-1][1]
        assert trace["stage"] == "generation" and trace["model_state"] == "unknown"
        assert trace["error"] == "timeout" and trace["phase_limit_s"] == pytest.approx(15, abs=0.2)
    finally:
        release.set()
        await runner.cleanup()


@pytest.mark.asyncio
async def test_idle_shutdown_skips_external_generation_or_unknown_health(loopback_install, unused_tcp_port):
    hass, entry, owner = loopback_install
    rt = entry.runtime_data
    url = f"http://127.0.0.1:{unused_tcp_port}/v1"
    start = create(hass, "script", "start_other", "Start fixture")
    stop = create(hass, "script", "stop_other", "Stop fixture")
    await rt.catalog.rebuild()
    rt.settings.update(
        cold=True,
        local_url=url,
        local_model="fixture",
        stop_idle_minutes=1,
        stop_script=pin(rt, stop, "script"),
        stop_base=url,
        wake_script=pin(rt, start, "script"),
    )
    rt.settings.update(wake_base=url)
    from custom_components.friday_local.maintenance import DEFAULT

    await rt.maintenance.configure(
        owner, dict(DEFAULT, confirm=True, exclusive=True, automatic=True, restart=True, stop=True)
    )
    called = []
    statuses = iter(
        [
            {"status": "ok", "is_idle_unloaded": False, "metrics": {"is_inferring": True}},
            {"status": "ok", "is_idle_unloaded": False},
            {"status": "unknown"},
        ]
    )

    async def health(req):
        return web.json_response(dict(next(statuses), model="fixture"))

    async def halt(call):
        called.append(call.service)

    app = web.Application()
    app.router.add_get("/health", health)
    runner = await serve(unused_tcp_port, app)
    hass.services.async_register("script", stop.split(".")[1], halt)
    try:
        for reason in ("busy", "unknown", "unknown"):
            await rt.stop_server()
            assert rt.maintenance.last["reason"] == reason
        assert not called and rt.provider.calls == 0
    finally:
        await runner.cleanup()
