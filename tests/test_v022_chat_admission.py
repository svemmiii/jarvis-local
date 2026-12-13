"""X01/X10/X22. Saturation, native HA ownership, history and concurrent recovery."""

import asyncio
from unittest.mock import patch

import pytest
from homeassistant.auth.const import GROUP_ID_USER
from homeassistant.components import conversation
from homeassistant.core import Context
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.chat_session import async_get_chat_session
from test_household import grant, say
from test_runtime import message
from test_v014 import lamp
from test_v022_admission import fill_replay

from custom_components.friday_local import context, runtime


def agent_id(h, entry):
    return er.async_get(h).async_get_entity_id("conversation", "friday_local", entry.entry_id)


def snapshots(monkeypatch, cid):
    original = conversation.ChatLog.as_dict
    lengths = []

    def observe(log):
        if log.conversation_id == cid:
            lengths.append(len(log.content))
        return original(log)

    monkeypatch.setattr(conversation.ChatLog, "as_dict", observe)
    return lengths


@pytest.mark.parametrize("language", ["en", "de"])
@pytest.mark.parametrize("trace", [True, False])
@pytest.mark.parametrize("duplicate", [True, False])
async def test_rejected_text_does_not_copy_the_chat(installed, monkeypatch, language, trace, duplicate):
    h, entry, owner = installed
    rt = entry.runtime_data
    rt.settings.update(language="auto", diagnostic_trace=trace)
    original = Context(user_id=owner.id)
    cid = "native-history"
    aid = agent_id(h, entry)
    line = "Hallo" if language == "de" else "Hello"
    await conversation.async_converse(h, line, cid, original, language, aid)
    fill_replay(rt)
    before = rt.dialogs.seen.copy()
    turns = rt.dialogs.sessions[(owner.id, "assist:text", cid)].sequence
    code = "duplicate" if duplicate else "busy"
    lengths = snapshots(monkeypatch, cid)
    with patch.object(rt.resources, "on_local_request") as resource:
        for i in range(5):
            token = original if duplicate else Context(user_id=owner.id)
            reply = await conversation.async_converse(h, line, cid, token, language, aid)
            assert reply.response.speech["plain"]["speech"] == rt.messages(language).say(code)
            assert reply.conversation_id == cid and not reply.continue_conversation
            assert rt.last_error == code
    assert not lengths and not rt.requests and not resource.called
    assert rt.dialogs.seen == before and not rt.provider.calls
    assert rt.dialogs.sessions[(owner.id, "assist:text", cid)].sequence == turns
    assert rt.counts["rejected"] == 5
    if trace:
        assert len(rt.traces) == 6 and all(t[1]["error"] == code for t in list(rt.traces)[1:])
    else:
        assert not rt.traces
    with (
        async_get_chat_session(h, cid, context=original) as session,
        conversation.async_get_chat_log(h, session) as log,
    ):
        assert [x.content for x in log.content if x.role == "user"] == [line]


@pytest.mark.parametrize("stream", [False, True])
@pytest.mark.parametrize("device", [None, "tablet"])
async def test_open_ha_turn_always_receives_its_native_answer(installed, stream, device):
    h, entry, owner = installed
    aid = agent_id(h, entry)
    rt = entry.runtime_data
    fill_replay(rt)
    ctx = Context(user_id=owner.id)
    events = []
    with async_get_chat_session(h, None, context=ctx) as session:
        cid = session.conversation_id
        text = "Wie warm ist es?"
        inp = conversation.ConversationInput(text, ctx, cid, device, None, "de", aid)
        listener = (lambda _, event: events.append(event)) if stream else None
        with conversation.async_get_chat_log(h, session, inp, chat_log_delta_listener=listener) as log:
            result = await conversation.async_converse(h, text, cid, ctx, "de", aid, device_id=device)
            assert result.response.speech["plain"]["speech"] == rt.messages("de").say("busy")
            assert [x.content for x in log.content if x.role == "assistant"] == [
                rt.messages("de").say("busy")
            ]
            assert [x.content for x in log.content if x.role == "user"] == [text]
    assert not events and not rt.requests and not rt.dialogs.sessions


@pytest.mark.parametrize("elapsed", [119.99, 120.0, 120.01])
@pytest.mark.parametrize("duplicate", [False, True])
async def test_exact_replay_window(installed, monkeypatch, elapsed, duplicate):
    h, entry, owner = installed
    rt = entry.runtime_data
    clock = 5000.0
    monkeypatch.setattr(context, "monotonic", lambda: clock)
    cid = "edge"
    initial = Context(user_id=owner.id)
    await say(h, entry, owner.id, "Hallo", cid, context=initial)
    fill_replay(rt)
    before = rt.dialogs.seen.copy()
    clock += elapsed
    lengths = snapshots(monkeypatch, cid)
    token = initial if duplicate else Context(user_id=owner.id)
    await say(h, entry, owner.id, "Hallo", cid, context=token)
    if elapsed <= 120:
        assert rt.last_error == ("duplicate" if duplicate else "busy")
        assert rt.dialogs.seen == before and not lengths
    else:
        assert len(rt.dialogs.seen) == 1 and rt.counts["local_answer"] == 2 and len(lengths) == 1


@pytest.mark.parametrize("trace", [True, False])
@pytest.mark.parametrize("revoked", [True, False])
async def test_recovery_during_authorization(installed, monkeypatch, trace, revoked):
    h, entry, owner = installed
    rt, eid, calls, ask = await lamp(installed)
    rt.settings["diagnostic_trace"] = trace
    clock = 6000.0
    monkeypatch.setattr(context, "monotonic", lambda: clock)
    fill_replay(rt)
    original = runtime.identify
    started, resume = asyncio.Event(), asyncio.Event()

    async def delayed(*args):
        actor = await original(*args)
        started.set()
        await resume.wait()
        return actor

    monkeypatch.setattr(runtime, "identify", delayed)
    task = asyncio.create_task(ask("Schalte das Fensterlicht ein"))
    await asyncio.wait_for(started.wait(), 3)
    assert not calls and not rt.dialogs.sessions
    if revoked:
        await grant(rt, owner.id, [eid], "block")
    clock += 121
    resume.set()
    await asyncio.wait_for(task, 3)
    assert len(calls) == int(not revoked)
    assert not rt.requests and not rt.provider.calls and len(rt.dialogs.seen) == 1
    assert len(rt.traces) == int(trace)
    assert sum(rt.counts[k] for k in ("local_answer", "model_answer", "rejected", "failed")) == 1
    with (
        async_get_chat_session(h, "chat14", context=Context(user_id=owner.id)) as session,
        conversation.async_get_chat_log(h, session) as log,
    ):
        assert len([x for x in log.content if x.role == "user"]) == 1
        assert len([x for x in log.content if x.role == "assistant"]) == 1


@pytest.mark.parametrize(
    "line", ["Ja", "Nein", "Erinnere mich in 5 Minuten an Tee", "Schalte das Fensterlicht ein"]
)
async def test_full_no_confirmation_or_hardware_action(installed, line):
    rt, _, calls, ask = await lamp(installed)
    await ask("Merke dir die Notiz Morgenwind")
    session = next(iter(rt.dialogs.sessions.values()))
    pending = session.pending
    assert pending
    fill_replay(rt)
    assert await ask(line) == rt.messages("de").say("busy")
    assert pending is session.pending
    assert not rt.journal.data["facts"] and not rt.planner.tasks and not calls
    assert not rt.provider.calls and len(rt.dialogs.seen) == 512
    await ask("Stopp")
    assert not session.pending and not calls and len(rt.dialogs.seen) == 512


@pytest.mark.parametrize("line", ["Stopp", "Ja", "Hallo"])
async def test_session_owner_is_checked_even_during_overload(installed, line):
    h, entry, owner = installed
    other = await h.auth.async_create_user("Other", group_ids=[GROUP_ID_USER])
    rt = entry.runtime_data
    cid = "private-session"
    await say(h, entry, owner.id, "Merke dir die Notiz Morgenwind", cid)
    session = next(iter(rt.dialogs.sessions.values()))
    assert session.pending
    fill_replay(rt)
    result = await conversation.async_converse(
        h, line, cid, Context(user_id=other.id), "de", agent_id(h, entry)
    )
    assert result.response.response_type.value == "error" and session.pending
    assert not rt.journal.data["facts"] and len(rt.dialogs.seen) == 512


@pytest.mark.parametrize("cid", ["other-session", "changing-channels"])
async def test_switching_channels_invalidates_only_matching_conversation(installed, cid):
    h, entry, owner = installed
    rt = entry.runtime_data
    request = message(owner, "Merke dir die Notiz Morgenwind")
    request.device_id = "tablet"
    await rt.handle(request, "changing-channels")
    session = next(iter(rt.dialogs.sessions.values()))
    assert session.pending
    fill_replay(rt)
    await say(h, entry, owner.id, "Ja", cid)
    assert bool(session.pending) == (cid != "changing-channels")
    assert rt.last_error == "busy" and not rt.journal.data["facts"]


@pytest.mark.parametrize("shutdown", [True, False])
async def test_cancel_during_early_auth(installed, monkeypatch, shutdown):
    h, entry, owner = installed
    rt = entry.runtime_data
    fill_replay(rt)
    started = asyncio.Event()

    async def delayed(*args):
        started.set()
        await asyncio.Event().wait()

    monkeypatch.setattr(runtime, "identify", delayed)
    task = asyncio.create_task(say(h, entry, owner.id, "Hallo", "cancel"))
    await asyncio.wait_for(started.wait(), 3)
    if shutdown:
        await rt.close()
        assert (await task)[0] == ""
    else:
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
    await asyncio.sleep(0)
    assert not rt.requests and not rt.tasks and not rt.dialogs.sessions


@pytest.mark.parametrize("line", ["Hallo", "Schalte das Fensterlicht ein"])
async def test_recovery_keeps_original_deadline(installed, monkeypatch, line):
    from custom_components.friday_local import trace_data

    rt, _, calls, ask = await lamp(installed)
    rt.settings["diagnostic_trace"] = True
    clock = 7000.0
    monkeypatch.setattr(context, "monotonic", lambda: clock)
    fill_replay(rt)
    original = runtime.identify
    deadlines = []

    async def authorize(*args):
        nonlocal clock
        deadlines.append(trace_data.deadline.get())
        clock += 121
        await asyncio.sleep(0)
        return await original(*args)

    monkeypatch.setattr(runtime, "identify", authorize)
    await ask(line)
    assert len(set(deadlines)) == 1 and deadlines[0] is not None
    assert len(rt.traces) == 1 and not rt.requests and len(rt.dialogs.seen) == 1
    assert len(calls) == int("Fensterlicht" in line)


async def test_missing_chat_marker_uses_native_path(installed, monkeypatch):
    from types import SimpleNamespace

    h, entry, owner = installed
    rt = entry.runtime_data
    fill_replay(rt)
    monkeypatch.setattr(conversation, "chat_log", SimpleNamespace())
    lengths = snapshots(monkeypatch, "compatible")
    out, _ = await say(h, entry, owner.id, "Hallo", "compatible")
    assert out == rt.messages("de").say("busy") and lengths
    assert not rt.dialogs.sessions


@pytest.mark.parametrize("line", ["Hallo", "Stopp", "Schalte das Fensterlicht ein"])
async def test_rejection_probe_cannot_dispatch_on_its_own(installed, line):
    h, entry, owner = installed
    rt, _, calls, ask = await lamp(installed)
    rt.settings["diagnostic_trace"] = True
    before = rt.counts.copy()
    assert await rt.handle(message(owner, line), "probe", rejection_only=True) is None
    assert rt.counts == before and not rt.traces and not rt.requests
    assert not rt.dialogs.sessions and not rt.dialogs.seen and not calls
