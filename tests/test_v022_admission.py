"""X01/X22. A rejected request cannot consume a conversation or move a reference."""

import asyncio
from time import monotonic
from unittest.mock import patch

import pytest
from test_runtime import message

from custom_components.friday_local import context
from custom_components.friday_local.const import MAX_SESSIONS


def fill_replay(rt):
    for n in range(512 - len(rt.dialogs.seen)):
        rt.dialogs.admit(n)
    assert len(rt.dialogs.seen) == 512


@pytest.mark.parametrize("reason", ["busy", "duplicate"])
async def test_no_session_or_resource_sample_after_rejection(installed, reason):
    _, entry, owner = installed
    rt = entry.runtime_data
    request = message(owner, "Hallo")
    await rt.handle(request, "first")
    if reason == "busy":
        fill_replay(rt)
        request = message(owner, "Hallo")
    sessions = rt.dialogs.sessions.copy()
    seen = rt.dialogs.seen.copy()
    with patch.object(rt.resources, "on_local_request") as probe:
        for i in range(40):
            await rt.handle(request, f"retry-{i}")
            assert rt.last_error == reason
    assert rt.dialogs.sessions == sessions
    assert rt.dialogs.seen == seen
    probe.assert_not_called()
    assert not rt.requests


async def test_saturated_handoff_and_recovery(installed, monkeypatch):
    _, entry, owner = installed
    rt = entry.runtime_data
    rt.settings.update(handoff=True)
    source = rt.dialogs.get((owner.id, "assist:device", "before"), 600)
    source.language, source.kind, source.ids = "de", "control", ("light.left",)
    now = monotonic()
    monkeypatch.setattr(context, "monotonic", lambda: now)
    fill_replay(rt)
    now += 120
    await rt.handle(message(owner, "Und in ppm"), "another")
    assert rt.last_error == "busy" and source.ids == ("light.left",)
    assert len(rt.dialogs.sessions) == 1
    assert len(rt.dialogs.seen) == 512
    now += 0.1
    await rt.handle(message(owner, "Hallo"), "next")
    assert len(rt.dialogs.seen) == 1
    assert rt.counts["local_answer"] == 1


async def test_busy_confirmations_stop_and_scope_change(installed):
    _, entry, owner = installed
    rt = entry.runtime_data
    for name in ("stop-here", "change-here"):
        await rt.handle(message(owner, "Merke dir die Notiz Morgenwind"), name)
    stop, change = rt.dialogs.sessions.values()
    assert stop.pending and change.pending
    fill_replay(rt)
    before = stop.pending
    await rt.handle(message(owner, "Ja"), "stop-here")
    assert rt.last_error == "busy" and stop.pending is before
    await rt.handle(message(owner, "Stopp"), "stop-here")
    assert not stop.pending and change.pending
    other = message(owner, "Ja")
    other.device_id = "other-channel"
    await rt.handle(other, "change-here")
    assert rt.last_error == "busy"
    assert not change.pending and len(rt.dialogs.sessions) == 2
    assert not rt.journal.data["facts"] and len(rt.dialogs.seen) == 512


async def test_full_conversations_do_not_claim_replay_ids(installed):
    _, entry, owner = installed
    rt = entry.runtime_data
    for i in range(MAX_SESSIONS):
        rt.dialogs.get((owner.id, "assist:text", str(i)), 600).kind = "read"
    inp = message(owner, "Hallo")
    await rt.handle(inp, "new")
    assert rt.last_error == "busy" and not rt.dialogs.seen
    assert len(rt.dialogs.sessions) == MAX_SESSIONS
    await rt.handle(inp, "0")
    assert len(rt.dialogs.seen) == 1 and rt.counts["local_answer"] == 1


async def test_racing_duplicate_is_admitted_once(installed):
    _, entry, owner = installed
    rt = entry.runtime_data
    request = message(owner, "Hallo")
    await asyncio.gather(*(rt.handle(request, str(i)) for i in range(16)))
    assert rt.counts["local_answer"] == 1 and rt.counts["rejected"] == 15
    assert len(rt.dialogs.seen) == len(rt.dialogs.sessions) == 1
    assert not rt.requests


async def test_replay_precedence_when_both_full(installed):
    _, entry, owner = installed
    rt = entry.runtime_data
    retry = message(owner, "Hallo")
    await rt.handle(retry, "start")
    fill_replay(rt)
    for i in range(MAX_SESSIONS - 1):
        rt.dialogs.get((owner.id, "assist:text", str(i)), 600).kind = "read"
    for session in rt.dialogs.sessions.values():
        session.pending = {"type": "remember", "expires": monotonic() + 30}
    await rt.handle(retry, "new")
    assert rt.last_error == "duplicate"
    await rt.handle(message(owner, "Hallo"), "new")
    assert rt.last_error == "busy"
    assert len(rt.dialogs.sessions) == 32 and len(rt.dialogs.seen) == 512
    assert all(s.pending for s in rt.dialogs.sessions.values())
