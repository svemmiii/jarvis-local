"""C43–C46. Real HA, a loopback OlliteRT HTTP contract, and controlled clock edges."""

import asyncio
from datetime import UTC, datetime, timedelta
from time import monotonic, time
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import pytest
import pytest_asyncio
from aiohttp import web
from homeassistant.core import Context
from test_history import payload
from test_household import create, grant, say
from test_v012 import serve

from custom_components.friday_local import console, trace_data
from custom_components.friday_local import maintenance as api
from custom_components.friday_local.bindings import pin
from custom_components.friday_local.model import Rejected

AUTO = dict(api.DEFAULT, confirm=True, exclusive=True, automatic=True)
READY = dict(
    status="ok",
    model="fixture",
    is_idle_unloaded=False,
    metrics={"is_inferring": False},
    uptime_seconds=900,
)
IDLE = dict(READY, status="idle", is_idle_unloaded=True)


@pytest_asyncio.fixture
async def server(loopback_install, unused_tcp_port):
    hass, entry, user = loopback_install
    rt = entry.runtime_data
    url = f"http://127.0.0.1:{unused_tcp_port}/v1"
    rt.settings.update(local_url=url, local_model="fixture", local_token="local-fixture")
    item = SimpleNamespace(
        hass=hass, entry=entry, rt=rt, m=rt.maintenance, user=user, calls=[], states=[], post=None
    )

    async def route(req):
        item.calls.append(
            (
                req.method,
                req.path_qs,
                req.headers.get("Authorization"),
                req.headers.get("Content-Length"),
                await req.read(),
            )
        )
        if req.path == "/health":
            value = item.states.pop(0) if item.states else READY
        elif req.path == "/v1/chat/completions":
            value = payload("Einmal.")
        else:
            value = (
                item.post
                if item.post is not None
                else {"success": True, "model": "fixture", "message": "Model reloading"}
            )
        return value if isinstance(value, web.Response) else web.json_response(value)

    app = web.Application()
    app.router.add_route("*", "/{path:.*}", route)
    runner = await serve(unused_tcp_port, app)
    try:
        yield item
    finally:
        await runner.cleanup()


async def command(s, op, changes, **kw):
    msg = dict(op="maintenance_" + op, revision=console.version(s.rt), key=s.m.revision, changes=changes)
    msg.update(kw)
    return await console.execute(s.rt, s.user, Context(user_id=s.user.id), msg)


@pytest.mark.asyncio
async def test_manual_token_no_warmup_and_one_waiting_query(server):
    s = server
    m = s.m
    assert not m.enabled and not m.next
    with pytest.raises(Rejected):
        await command(s, "reload", {"confirm": True})
    await command(s, "save", dict(api.DEFAULT, confirm=True, exclusive=True))
    assert m.enabled and not m.next
    for text in ("Merk dir, dass ich kurze Antworten bevorzuge.", "Ja"):
        await say(s.hass, s.entry, s.user.id, text, "memory-reload")
    facts = dict(s.rt.journal.data["facts"])
    assert facts
    old = m.revision
    s.states = [READY, {"status": "loading"}, dict(READY, uptime_seconds=2)]
    await command(s, "reload", {"confirm": True})
    task = m.active
    async with asyncio.timeout(2):
        while m.phase != "verify":
            await asyncio.sleep(0.005)
    with pytest.raises(Rejected):
        await command(s, "reload", {"confirm": True}, key=old)
    with pytest.raises(Rejected):
        await command(s, "reload", {"confirm": True})
    assert s.calls[0][:3] == ("GET", "/health?metrics=true", "Bearer local-fixture")
    assert s.calls[1] == ("POST", "/v1/server/reload", "Bearer local-fixture", "0", b"")
    assert not m.last
    ask = asyncio.create_task(say(s.hass, s.entry, s.user.id, "Wie hoch ist der Mount Everest?"))
    async with asyncio.timeout(1):
        assert "100" in (await say(s.hass, s.entry, s.user.id, "Was sind 25 mal 4?"))[0]
    assert len(s.calls) == 2
    assert await task == "ready" and m.last["seconds"] >= 3.99
    assert (await ask)[0] == "Einmal."
    assert sum(c[1] == "/v1/chat/completions" for c in s.calls) == 1
    assert not m.probe_required and m.phase == "idle"
    assert facts == s.rt.journal.data["facts"]


@pytest.mark.asyncio
async def test_busy_day_idle_force_retries_and_persistence(server, monkeypatch):
    s = server
    m = s.m
    await command(s, "save", AUTO)
    day = datetime.now(UTC)
    assert m.next and m.next.astimezone(ZoneInfo("Europe/Berlin")).hour == 0
    s.states = [dict(READY, metrics={"is_inferring": True}), {}, IDLE]
    await m.daily(day)
    assert m.last["reason"] == "deferred_busy" and m.retry
    assert 890 < m.status()["next"] - time() < 905
    await m.daily(day)
    assert len(s.calls) == 1
    await command(s, "cancel", {})
    assert not m.retry
    assert await m.run("retry", day) == "unknown" and not m.retry
    assert await m.run("daily", day) == "idle_skip"
    assert not m.postpone(day - timedelta(hours=2))
    assert all(c[0] == "GET" for c in s.calls)
    monkeypatch.setattr(api, "POLL", 0.005)
    await command(s, "save", dict(AUTO, force=True))
    s.states = [IDLE, dict(IDLE, uptime_seconds=1)]
    assert await m.run("daily", day) == "standby"
    stored = api.Maintenance(s.rt)
    await stored.start()
    try:
        assert stored.enabled and stored.day == m.day
        await stored.daily(day)
        assert not stored.retry and len(s.calls) == 6
    finally:
        stored.close()
    s.rt.settings["local_model"] = "changed"
    assert not m.enabled
    assert await m.run("daily", day) == "changed"
    await stored.start()
    assert stored.last["reason"] == "changed" and not stored.enabled
    stored.close()


@pytest.mark.asyncio
async def test_auth_failure_limit_recovery_and_revocation(server, monkeypatch):
    s = server
    m = s.m
    with pytest.raises(Rejected):
        await command(s, "save", dict(AUTO, exclusive=False))
    with pytest.raises(Rejected):
        await command(s, "save", dict(AUTO, clock="24:00"))
    await command(s, "save", AUTO)
    monkeypatch.setattr(api, "POLL", 0.005)
    for code in ["auth", "cancelled", "denied", "cold", "wrong", "timeout", "provider_error"]:
        m.outcome(code)
    await asyncio.sleep(0.005)
    assert not s.calls
    s.states = [dict(READY, queue_depth=1)]
    m.outcome("offline")
    async with asyncio.timeout(2):
        while not m.last:
            await asyncio.sleep(0.01)
        # The result is visible before the final store write releases the maintenance lock.
        await m.wait()
    assert m.last["reason"] == "busy" and not m.records
    s.states = [READY, dict(READY, uptime_seconds=1)]
    for _ in range(3):
        m.outcome("timeout")
    async with asyncio.timeout(2):
        while m.last["reason"] != "ready":
            await asyncio.sleep(0.01)
        await m.wait()
    assert m.last["reason"] == "ready"
    assert len(m.records) == 1 and not m.allowed_error(time())
    assert await m.run("recovery") == "limited"
    m.records = [time() - i * 4000 for i in [3, 2, 1]]
    assert not m.allowed_error(time()) and m.allowed_error(time() + 86401)
    assert await m.run("manual", actor="removed") == "revoked"
    assert len(s.calls) == 4
    await command(s, "save", api.DEFAULT)
    assert not m.enabled and not m.next


@pytest.mark.asyncio
async def test_http_and_verification_fail_closed(server, monkeypatch):
    s = server
    m = s.m
    await command(s, "save", AUTO)
    monkeypatch.setattr(api, "POLL", 0.005)
    monkeypatch.setattr(api, "VERIFY", 0.05)
    with pytest.raises(Rejected):
        await api.control_http(s.rt, "not-a-route")
    for value, code in [
        (web.Response(status=401), "auth"),
        (web.Response(status=405), "unsupported"),
        (web.Response(status=302, headers={"Location": "/unsafe"}), "http_error"),
        (web.Response(text="x" * 66000), "invalid_response"),
        (web.Response(text="no json"), "invalid_response"),
        ([], "invalid_response"),
        (dict(READY, model="other"), "different_model"),
        ({"status": "stopped"}, "offline"),
    ]:
        s.states = [value]
        assert await m.run("manual") == code
    assert len(s.calls) == 8
    s.post = {"success": False}
    assert await m.run("manual") == "invalid_response"
    s.post = None
    s.states = [READY, dict(READY, model="other")]
    assert await m.run("manual") == "different_model"
    assert await m.run("manual") == "unverified"
    assert m.probe_required
    async with m.gate:
        assert await m.run("manual") == "busy"
        token = trace_data.deadline.set(monotonic() + 0.01)
        try:
            with pytest.raises(Rejected):
                await m.wait()
        finally:
            trace_data.deadline.reset(token)


@pytest.mark.asyncio
async def test_stop_requires_verified_start_and_authorized_away(server):
    s = server
    m = s.m
    values = dict(AUTO, stop=True, restart=True)
    with pytest.raises(Rejected):
        await command(s, "save", values)
    script = create(s.hass, "script", "wake", "Wake")
    phone = create(s.hass, "device_tracker", "gps", "GPS", value="unknown")
    await s.rt.catalog.rebuild()
    s.rt.settings.update(
        cold=True,
        wake_script=pin(s.rt, script, "script"),
        wake_base=s.rt.settings["local_url"],
        stop_idle_minutes=1,
        presence_enabled=True,
        everyday=True,
    )
    with pytest.raises(Rejected):
        await command(s, "save", dict(values, restart=False))
    await command(s, "save", values)
    assert await m.run("stop") == "presence"
    await grant(s.rt, s.user.id, [phone])
    await grant(s.rt, s.user.id, [phone], "role", role="gps")
    s.rt.presence.bind()
    s.hass.states.async_set(phone, "not_home", {"gps_timestamp": time()})
    m.waiters = 1
    assert await m.run("stop") == "busy"
    m.waiters = 0
    await say(s.hass, s.entry, s.user.id, "Stelle einen Timer für fünf Minuten", "stop-timer")
    assert s.rt.db.jobs and await m.run("stop") == "busy"
    await say(s.hass, s.entry, s.user.id, "Beende den Timer", "stop-timer")
    assert not s.rt.db.jobs
    s.states = [IDLE]
    assert await m.run("stop") == "stop_requested"
    assert s.calls[-1] == ("POST", "/v1/server/stop", "Bearer local-fixture", "0", b"")
    await s.hass.auth.async_create_user("Other")
    assert await m.run("stop") == "presence"


def test_dst_and_state_shapes(monkeypatch):
    monkeypatch.setattr(api, "get_default_time_zone", lambda: ZoneInfo("Europe/Berlin"))
    assert api.next_daily(datetime(2026, 3, 28, 23, tzinfo=UTC), "02:30", "") == datetime(
        2026, 3, 30, 0, 30, tzinfo=UTC
    )
    assert api.next_daily(datetime(2026, 10, 25, 0, 45, tzinfo=UTC), "02:30", "") == datetime(
        2026, 10, 26, 1, 30, tzinfo=UTC
    )
    for item in [
        dict(READY, status=[]),
        dict(READY, metrics={}),
        dict(READY, status="idle"),
        dict(READY, is_idle_unloaded=0),
    ]:
        assert api.health(item, "fixture") == "unknown"


@pytest.mark.asyncio
async def test_real_reload_preserves_day_and_resets_on_token_change(server):
    s = server
    options = dict(
        s.entry.options,
        local_url=s.rt.settings["local_url"],
        local_model="fixture",
        local_token="local-fixture",
    )
    s.hass.config_entries.async_update_entry(s.entry, options=options)
    await command(s, "save", AUTO)
    day = datetime.now(UTC)
    s.states = [IDLE]
    await s.m.daily(day)
    assert len(s.calls) == 1
    assert await s.hass.config_entries.async_reload(s.entry.entry_id)
    other = s.entry.runtime_data.maintenance
    assert other.enabled and other.day == s.m.day and other.timer and not s.m.timer
    await other.daily(day)
    assert other.last["reason"] == "idle_skip" and len(s.calls) == 1
    s.hass.config_entries.async_update_entry(s.entry, options=dict(options, local_token="changed-fixture"))
    assert await s.hass.config_entries.async_reload(s.entry.entry_id)
    other = s.entry.runtime_data.maintenance
    assert not other.enabled and not other.timer and other.last["reason"] == "changed"


@pytest.mark.asyncio
async def test_manual_cancel_during_probe_and_revoked_dispatch(server, monkeypatch):
    s = server
    m = s.m
    await command(s, "save", AUTO)
    entered, release = asyncio.Event(), asyncio.Event()

    async def probe():
        entered.set()
        await release.wait()
        return "ready", 88

    monkeypatch.setattr(m, "probe", probe)
    await command(s, "reload", {"confirm": True})
    await asyncio.wait_for(entered.wait(), 1)
    task = m.active
    await command(s, "cancel", {})
    with pytest.raises(asyncio.CancelledError):
        await task
    assert m.last["reason"] == "cancelled" and not s.calls
    entered.clear()
    await command(s, "reload", {"confirm": True})
    await asyncio.wait_for(entered.wait(), 1)
    s.rt.settings["local_url"] = "https://example.com/v1"
    release.set()
    assert await m.active == "changed" and not s.calls
    assert not m.status()["configured"] and not m.enabled


@pytest.mark.asyncio
async def test_daily_callback_defers_exactly_once_and_skips_stale(server, monkeypatch):
    s = server
    m = s.m
    events = []

    def track(hass, handler, moment):
        events.append((handler, moment))
        return lambda: None

    monkeypatch.setattr(api, "async_track_point_in_utc_time", track)
    await command(s, "save", AUTO)
    now = datetime.now(UTC)
    m.next = now - timedelta(seconds=80)
    m.fire(now)
    assert not m.day and not s.calls
    s.states = [{"status": "loading"}, dict(READY, metrics={"is_inferring": True})]
    m.next = now
    m.fire(now)
    async with asyncio.timeout(2):
        while not m.retry:
            await asyncio.sleep(0.01)
        # Finish saving the daily result before simulating the later callback.
        await m.wait()
    assert m.last["reason"] == "deferred_loading"
    later, when = events[-1]
    later(when)
    async with asyncio.timeout(2):
        while m.last["reason"] != "busy":
            await asyncio.sleep(0.01)
        await m.wait()
    assert m.last["reason"] == "busy"
    assert len(s.calls) == 2 and not m.retry


async def test_busy_or_unparseable_provider_never_receives_management_post(server, monkeypatch):
    s = server
    await command(s, "save", dict(api.DEFAULT, confirm=True, exclusive=True))
    monkeypatch.setattr(api, "POLL", 0.005)
    for probe, reason in [
        (dict(READY, version=[]), "unknown"),
        (dict(READY, queue_depth=False), "unknown"),
        (dict(READY, metrics={"is_inferring": False, "queued_requests": 2}), "busy"),
        (dict(READY, active_requests=1), "busy"),
        (
            web.Response(
                text='{"status":"ok","model":"fixture","is_idle_unloaded":false,"metrics":{"is_inferring":true,"is_inferring":false}}',
                content_type="application/json",
            ),
            "invalid_response",
        ),
    ]:
        s.states = [probe]
        assert await s.m.run("manual") == reason
    assert len(s.calls) == 5 and all(c[0] == "GET" for c in s.calls)
    s.states = [dict(READY, version="1.2.3-beta.1"), dict(READY, version="1.2.4", uptime_seconds=1)]
    assert await s.m.run("manual") == "changed"
    assert sum(c[0] == "POST" for c in s.calls) == 1 and s.m.probe_required
    assert s.rt.settings["local_token"] == "local-fixture"
    s.states = [dict(READY, version="1.2.4"), dict(READY, version="1.2.4", uptime_seconds=1)]
    assert await s.m.run("manual") == "ready"
    assert not s.m.probe_required


async def test_job_arriving_during_probe_stops_reload_without_blocking_ha(server, monkeypatch):
    s = server
    await command(s, "save", AUTO)
    begun, release = asyncio.Event(), asyncio.Event()
    real = s.m.probe

    async def pause():
        result = await real()
        begun.set()
        await release.wait()
        return result

    monkeypatch.setattr(s.m, "probe", pause)
    await command(s, "reload", {"confirm": True})
    job = s.m.active
    try:
        await asyncio.wait_for(begun.wait(), 2)
        assert s.m.phase == "checking"
        async with asyncio.timeout(1):
            assert "72" in (await say(s.hass, s.entry, s.user.id, "Was sind 9 mal 8?", "local"))[0]
        s.m.waiters += 1
        release.set()
        assert await job == "busy"
        assert len(s.calls) == 1 and s.calls[0][0] == "GET"
    finally:
        s.m.waiters = 0
        release.set()
    assert s.m.phase == "idle" and not s.m.gate.locked()


async def test_manual_legacy_consent_does_not_authorize_shared_server(server):
    s = server
    m = s.m
    await command(s, "save", dict(api.DEFAULT, confirm=True))
    assert m.enabled and not m.next
    # F18: a pre-0.2.2 manual configuration alone must not manage a shared provider.
    with pytest.raises(Rejected, match="maintenance_invalid"):
        await command(s, "reload", {"confirm": True})
    assert await m.run("manual") == "revoked"
    assert not s.calls
    assert m.last["reason"] == "revoked"
