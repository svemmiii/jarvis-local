"""X01/X10/X22. Keep native HA history and the budget independent of optimizations."""

import gc
import json
from collections import deque
from copy import deepcopy
from dataclasses import FrozenInstanceError, asdict, dataclass, fields, is_dataclass, replace
from sys import getsizeof

import pytest
from homeassistant.components import conversation
from homeassistant.components.conversation.chat_log import ChatLogEventType, async_subscribe_chat_logs
from homeassistant.core import Context
from homeassistant.exceptions import Unauthorized
from homeassistant.helpers.chat_session import async_get_chat_session
from homeassistant.helpers.json import json_dumps
from test_v014 import lamp
from test_v022_chat_admission import agent_id

from custom_components.friday_local import context, trace_data
from custom_components.friday_local.conversation import _reply_content
from custom_components.friday_local.history import Mark
from custom_components.friday_local.model import Rejected


@pytest.mark.parametrize("text", ["", "Rückfrage?", "Äußere Tür · 22 °C", "こんにちは", "x" * 8192])
def test_public_fields_are_native_and_immutable(text):
    item = _reply_content("conversation.unit", text, None)
    assert isinstance(item, conversation.AssistantContent)
    snapshot = item.as_dict()
    assert snapshot is item.as_dict()
    assert snapshot == conversation.AssistantContent.as_dict(item)
    assert snapshot["content"] is text and snapshot["created"] is item.created
    assert set(snapshot) == {"role", "agent_id", "created", "content"}
    assert asdict(item)["content"] == text and not item.native
    assert json.loads(json_dumps(snapshot))["content"] == text
    assert json.loads(json_dumps(item)) == json.loads(json_dumps(asdict(item)))
    assert "_fields" not in json.loads(json_dumps(item))
    assert deepcopy(item).as_dict() == snapshot
    with pytest.raises(FrozenInstanceError):
        item.content = "changed"
    for write in (
        lambda: snapshot.update(content="changed"),
        lambda: snapshot.pop("agent_id"),
        lambda: snapshot.clear(),
        lambda: snapshot.__setitem__("content", "changed"),
    ):
        with pytest.raises((TypeError, RuntimeError)):
            write()
    assert snapshot == item.as_dict() and item.content == text
    assert replace(item, content="new").content == "new"
    assert replace(item, content=None).content is None
    private = replace(item, native="marker", thinking_content="progress")
    assert private.native == "marker" and "native" not in private.as_dict()
    assert private.as_dict()["thinking_content"] == "progress"


def test_private_marks_and_unknown_formats_stay_native(monkeypatch):
    stamp = Mark(b"scope", b"pair", "chain")
    item = _reply_content("conversation.unit", "reply", stamp)
    assert type(item) is conversation.AssistantContent and item.native is stamp
    assert "native" not in item.as_dict() and item.as_dict() is not item.as_dict()
    assert type(_reply_content("conversation.unit", None, None)) is conversation.AssistantContent
    original = conversation.AssistantContent.as_dict
    monkeypatch.setattr(
        conversation.AssistantContent, "as_dict", lambda self: {**original(self), "new": []}
    )
    other = _reply_content("conversation.unit", "reply", None)
    assert type(other) is conversation.AssistantContent and other.as_dict()["new"] == []


async def test_subscribers_keep_all_text_without_sharing_conversations(installed):
    hass, entry, user = installed
    rt, eid, calls, ask = await lamp(installed)
    taken = []

    def capture(cid, event, data):
        if event == ChatLogEventType.UPDATED:
            taken.append((cid, data["chat_log"]["content"]))

    close = async_subscribe_chat_logs(hass, capture)
    threshold = gc.get_threshold(), gc.isenabled()
    try:
        replies = []
        for _ in range(45):
            replies.append(await ask("Ist das Fensterlicht an?", "subscriber"))
        await ask("Hallo", "different")
        await ask("Hallo", "different")
        assert len(taken) == 45
        assert [x["content"] for x in taken[-2][1] if x["role"] == "assistant"] == replies
        assert [len(row) for c, row in taken if c == "subscriber"] == list(range(5, 92, 2))
        assert taken[-1][0] == "different" and len(taken[-1][1]) == 5
        assert taken[0][1][2] is taken[-2][1][2] and taken[0][1][2] is not taken[-1][1][2]
        assert taken[0][1][2] is not taken[0][1][4]
        assert "native" not in json_dumps(taken)
        assert not calls and not rt.provider.calls
        session = rt.dialogs.sessions[(user.id, "assist:text", "subscriber")]
        assert session.turns == 20 and session.sequence == 45
        with (
            pytest.raises(Unauthorized),
            async_get_chat_session(hass, "subscriber", context=Context(user_id="other")),
        ):
            pytest.fail("A foreign user must not open the conversation")
        assert threshold == (gc.get_threshold(), gc.isenabled())
        hass.states.async_set(eid, "on")
        assert "eingeschaltet" in await ask("Ist das Fensterlicht an?", "subscriber")
        assert "ausgeschaltet" in taken[0][1][2]["content"]
    finally:
        close()


async def test_active_stream_stays_native(installed):
    hass, entry, user = installed
    await lamp(installed)
    ctx = Context(user_id=user.id)
    aid = agent_id(hass, entry)
    line = "Ist das Fensterlicht an?"
    seen = []
    with async_get_chat_session(hass, None, context=ctx) as sess:
        cid = sess.conversation_id
        req = conversation.ConversationInput(line, ctx, cid, None, None, "de", aid)
        with conversation.async_get_chat_log(
            hass, sess, req, chat_log_delta_listener=lambda _, d: seen.append(d)
        ) as log:
            await conversation.async_converse(hass, line, cid, ctx, "de", aid)
            assert type(log.content[-1]) is conversation.AssistantContent
            assert "ausgeschaltet" in log.content[-1].content
    assert not seen


def reference_size(root):
    seen = set()

    def size(obj):
        if id(obj) in seen:
            return 0
        seen.add(id(obj))
        total = getsizeof(obj)
        if isinstance(obj, dict):
            total += sum(size(k) + size(v) for k, v in obj.items())
        elif isinstance(obj, (tuple, list, set, frozenset, deque)):
            total += sum(map(size, obj))
        elif is_dataclass(obj):
            total += sum(size(getattr(obj, f.name)) for f in fields(obj))
        return total

    return size(root)


@pytest.mark.parametrize("topic", ["read", "co₂", "r" * 1000])
def test_window_charge_never_loses_bytes(topic, monkeypatch):
    s = context.Session()
    shared = ["shared", topic]
    shared.append(shared)
    s.refs["ref"] = (0, shared)
    for n in range(220):
        s.window.append(context.CompletedPair(2 ** (n + 1), n if n % 3 else None, topic))
        assert s.turns == min(n + 1, 20)
        assert context.context_size(s.window) == reference_size(s.window)
        assert s.usage(estimate_pairs=True) >= s.usage()
    exact = s.usage()
    monkeypatch.setattr(context, "MAX_CONTEXT", exact)
    assert s._fits()
    with pytest.raises(Rejected):
        s.remember("new", "X" * 1024)
    assert "new" not in s.refs
    monkeypatch.setattr(context, "MAX_CONTEXT", exact - 1)
    assert not s._fits()
    s.window.clear()
    assert s.turns == 0 and s._fits()


def test_extra_mutable_data_requires_full_walk():
    @dataclass(frozen=True, slots=True)
    class Extended(context.CompletedPair):
        more: list

    nested = []
    s = context.Session()
    s.window.append(Extended(1, None, "read", nested))
    assert s._fits()
    nested.append("X" * 65536)
    assert not s._fits()
    for i in range(20):
        s.window.append(context.CompletedPair(i, None, "read"))
    assert s._fits()
    assert s.usage() == s.usage(estimate_pairs=True)


def test_trace_records_exact_bytes_without_unneeded_eviction(monkeypatch):
    s = context.Session()
    for n in range(20):
        s.window.append(context.CompletedPair(n, n, "control"))
    s.kind = "control"
    s.sequence = 21
    exact = s.usage()
    assert s.usage(estimate_pairs=True) > exact + 128
    monkeypatch.setattr(context, "MAX_CONTEXT", exact + 128)
    s.complete(None, 21, s.rights_revision)
    assert s.turns == 20
    details = {}
    token = trace_data.current.set(details)
    try:
        s.complete(None, 22, s.rights_revision)
        assert details["context_bytes"] == s.usage() and details["completed_pairs"] == 20
    finally:
        trace_data.current.reset(token)
