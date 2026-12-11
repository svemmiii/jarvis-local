"""Cancellation, isolation, overload and diagnostic privacy exercised on real HA runtimes."""

import asyncio
from types import SimpleNamespace

import pytest
from homeassistant.components import conversation
from homeassistant.core import Context
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.chat_session import async_get_chat_session

from custom_components.friday_local import runtime as runtime_module
from custom_components.friday_local.model import Reply


def message(owner, text):
    return SimpleNamespace(
        text=text, language="de", context=Context(user_id=owner.id), device_id=None, satellite_id=None
    )


@pytest.mark.asyncio
async def test_stop_cancels_active_and_waiting_turns(installed, monkeypatch):
    _, entry, owner = installed
    rt = entry.runtime_data
    started, never = asyncio.Event(), asyncio.Event()
    dispatched = []

    async def route(rt, actor, msg, sess, raw):
        if raw == "first":
            started.set()
            try:
                await never.wait()
            except asyncio.CancelledError:
                # A misbehaving lower layer tries to continue after Stop.
                pass
        rt.check_request()
        dispatched.append(raw)
        return Reply("ok")

    monkeypatch.setattr(runtime_module, "route", route)
    first = asyncio.create_task(rt.handle(message(owner, "first"), "a"))
    await started.wait()
    waiting = asyncio.create_task(rt.handle(message(owner, "second"), "a"))
    await asyncio.sleep(0)
    assert (await rt.handle(message(owner, "separate"), "b"))[0] == "ok"
    assert (await rt.handle(message(owner, "Stopp"), "a"))[1] is False
    assert (await first) == ("", False)
    assert (await waiting) == ("", False)
    assert dispatched == ["separate"]
    assert (await rt.handle(message(owner, "new"), "a")) == ("ok", False)
    assert not rt.requests


@pytest.mark.asyncio
async def test_external_cancel_and_unload(installed, monkeypatch):
    _, entry, owner = installed
    rt = entry.runtime_data
    started = asyncio.Event()

    async def slow(rt, actor, msg, sess, raw):
        started.set()
        await asyncio.Event().wait()
        raise AssertionError("late dispatch")

    monkeypatch.setattr(runtime_module, "route", slow)
    first = asyncio.create_task(rt.handle(message(owner, "working"), "one"))
    await started.wait()
    first.cancel()
    with pytest.raises(asyncio.CancelledError):
        await first
    assert rt.counts["caller_cancelled"] == 1
    started.clear()
    second = asyncio.create_task(rt.handle(message(owner, "working"), "two"))
    await started.wait()
    await rt.close()
    assert await second == ("", False)
    assert rt.counts["unload"] == 1
    assert not rt.requests and not rt.tasks
    await rt.close()


@pytest.mark.asyncio
async def test_real_assist_parallel_stop(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data
    rt.settings.update(local_url="http://127.0.0.1", local_model="fixture")
    eid = er.async_get(hass).async_get_entity_id("conversation", "friday_local", entry.entry_id)
    foreign = await hass.auth.async_create_user("Different profile")
    started, cancelled = asyncio.Event(), asyncio.Event()

    async def delayed_model(base, path, token, body, timeout):
        if not started.is_set():
            started.set()
            try:
                await asyncio.Event().wait()
            except asyncio.CancelledError:
                cancelled.set()
                raise
        return {"choices": [{"message": {"content": '{"intent":"answer","text":"8849 Meter."}'}}]}

    rt.provider.health_supported = False  # This fixture implements chat only.
    rt.provider.request = delayed_model

    async def say(text, cid=None, user=owner):
        return await conversation.async_converse(hass, text, cid, Context(user_id=user.id), "de", eid)

    cid = (await say("Danke")).conversation_id
    question = "Wie hoch ist der Mount Everest?"
    active = asyncio.create_task(say(question, cid))
    await asyncio.wait_for(started.wait(), 3)
    unrelated = await say("Stopp", cid, foreign)
    assert unrelated.response.response_type.value == "error"
    assert not cancelled.is_set() and not active.done()
    stop = await say("Stopp", cid)
    assert stop.response.speech["plain"]["speech"] == rt.messages("de").for_actor(True).say("stop")
    assert (await active).response.speech["plain"]["speech"] == ""
    assert cancelled.is_set() and not rt.requests
    assert "8849" in (await say(question, cid)).response.speech["plain"]["speech"]
    assert rt.provider.calls == 2
    with (
        async_get_chat_session(hass, cid, context=Context(user_id=owner.id)) as session,
        conversation.async_get_chat_log(hass, session) as log,
    ):
        assert [msg.content for msg in log.content if msg.role == "user"] == ["Danke", question, question]


@pytest.mark.asyncio
async def test_unload_during_authorization(installed, monkeypatch):
    _, entry, owner = installed
    rt = entry.runtime_data
    authorizing = asyncio.Event()
    identify = runtime_module.identify

    async def delayed(*args):
        authorizing.set()
        try:
            await asyncio.Event().wait()
        except asyncio.CancelledError:
            # Even a backend that completes during shutdown cannot deliver speech.
            return await identify(*args)

    monkeypatch.setattr(runtime_module, "identify", delayed)
    turn = asyncio.create_task(rt.handle(message(owner, "Stopp"), "session"))
    await authorizing.wait()
    assert len(rt.tasks) == 1
    await rt.close()
    assert await turn == ("", False)
    assert not rt.tasks and not rt.dialogs.sessions


@pytest.mark.asyncio
async def test_delayed_stop_keeps_a_newer_turn(installed, monkeypatch):
    _, entry, owner = installed
    rt = entry.runtime_data
    stop = message(owner, "Stopp")
    identify = runtime_module.identify
    authorizing, release_auth = asyncio.Event(), asyncio.Event()
    running, release_route = asyncio.Event(), asyncio.Event()

    async def delayed(rt, context, device_id, satellite_id):
        if context.id == stop.context.id:
            authorizing.set()
            await release_auth.wait()
        return await identify(rt, context, device_id, satellite_id)

    async def keep_session(rt, actor, msg, sess, raw):
        sess.pending = {"test": True}
        running.set()
        await release_route.wait()
        assert sess.pending == {"test": True}
        return Reply("ok")

    monkeypatch.setattr(runtime_module, "identify", delayed)
    monkeypatch.setattr(runtime_module, "route", keep_session)
    earlier = asyncio.create_task(rt.handle(stop, "same"))
    await authorizing.wait()
    later = asyncio.create_task(rt.handle(message(owner, "next"), "same"))
    await running.wait()
    release_auth.set()
    assert (await earlier)[0]
    release_route.set()
    assert await later == ("ok", False)


@pytest.mark.asyncio
async def test_trace_bounded_anonymous_and_no_idle_requests(installed, monkeypatch):
    _, entry, owner = installed
    rt = entry.runtime_data

    async def local(rt, actor, msg, sess, raw):
        return Reply("private response")

    monkeypatch.setattr(runtime_module, "route", local)
    await rt.handle(message(owner, "do-not-log-this"), "one")
    assert rt.report()["diagnostic_trace"] == []
    rt.settings["diagnostic_trace"] = True
    for _ in range(70):
        await rt.handle(message(owner, "do-not-log-this"), "one")
    report = rt.report()
    assert len(report["diagnostic_trace"]) == 64
    assert report["requests"]["local_answer"] == 71
    assert report["model_calls"] == report["active_requests"] == 0
    assert owner.id not in repr(report) and "do-not-log-this" not in repr(report)
    assert "private response" not in repr(report)


def test_host_thresholds_and_recovery():
    from custom_components.friday_local.resources import MIB, HostResources, Snapshot

    res = HostResources(SimpleNamespace(settings={"resource_guard": True}))
    assert res.report() == {"mode": "not_sampled"}
    res.observe(Snapshot(2048 * MIB, 4_000_000, (100, 25)), 0)
    assert res.blocked_by == {"disk"}
    res.observe(Snapshot(128 * MIB, 10_000_001, (200, 30)), 30)
    res.observe(Snapshot(128 * MIB, 10_000_001, (300, 35)), 60)
    assert res.blocked_by == {"disk", "ram", "cpu"}
    # A single recovered sample or borderline memory does not clear pressure.
    res.observe(Snapshot(700 * MIB, 50_000_000, (400, 100)), 90)
    res.observe(Snapshot(2_000 * MIB, 50_000_000, (500, 165)), 120)
    assert res.blocked_by
    res.observe(Snapshot(2_000 * MIB, 50_000_000, (600, 230)), 150)
    assert res.blocked_by
    res.observe(Snapshot(2_000 * MIB, 50_000_000, (700, 295)), 180)
    assert not res.blocked_by
    res.observe(Snapshot(450 * MIB, 50_000_000, None), 210)
    assert res.report()["mode"] == "low_ram"


@pytest.mark.asyncio
async def test_optional_work_load_shedding(installed, monkeypatch):
    from custom_components.friday_local import resources
    from custom_components.friday_local.model import Rejected

    _, entry, owner = installed
    rt = entry.runtime_data
    samples = []

    def pressure(path):
        samples.append(path)
        return resources.Snapshot(100 * resources.MIB, 10_000_000, None)

    monkeypatch.setattr(resources, "read_headroom", pressure)
    await rt.resources.before_generate()
    assert not samples
    rt.settings.update(resource_guard=True, local_url="http://127.0.0.1:12/v1", local_model="test")
    outcomes = await asyncio.gather(
        *(rt.provider.answer(rt.settings, "What is quartz?", "en") for _ in range(3)),
        return_exceptions=True,
    )
    assert all(isinstance(out, Rejected) and out.key == "resources_low" for out in outcomes)
    assert len(samples) == 1 and rt.provider.calls == 0
    assert rt.report()["host_resources"]["block_reasons"] == ["ram"]
    local, _ = await rt.handle(message(owner, "Stopp"), "session")
    assert local
    rt.settings["resource_guard"] = False
    assert rt.report()["host_resources"] == {"mode": "off"}
