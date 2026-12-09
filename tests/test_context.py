"""Session and replay bounds on locked, stale and expired conversations."""

import pytest

from custom_components.jarvis_local import context
from custom_components.jarvis_local.model import Rejected


async def test_session_and_dedup_capacity_expiry_and_locked_turn(monkeypatch):
    now = [100.0]
    monkeypatch.setattr(context, "monotonic", lambda: now[0])
    sessions = context.Dialogs()
    busy = sessions.get("busy", 30)
    busy.updated = now[0]
    busy.kind = "clarify"
    await busy.lock.acquire()
    expired = sessions.get("stale", 30)
    expired.updated = now[0]
    expired.kind = "paid"
    expired.pending = {"question": "private"}
    for n in range(context.MAX_SESSIONS - 2):
        sessions.get(n, 30).updated = now[0]
    with pytest.raises(Rejected, match="busy"):
        sessions.get("overflow", 30)
    for n in range(512):
        sessions.admit(n)
    with pytest.raises(Rejected, match="duplicate"):
        sessions.admit(0)
    with pytest.raises(Rejected, match="busy"):
        sessions.admit(512)
    now[0] += 31
    sessions.prune(30)
    assert busy.kind == "clarify" and not expired.pending and expired.kind == ""
    now[0] += 1801
    assert sessions.get("busy", 30) is busy
    assert set(sessions.sessions) == {"busy"} and not sessions.seen
    busy.lock.release()
    sessions.prune(30)
    assert not sessions.sessions
    sessions.admit(0)
