"""X22. Non-CI comparison of saturated HA text calls, including native history work."""

import asyncio
import json
from time import perf_counter_ns, thread_time_ns
from unittest.mock import patch

import pytest
from homeassistant.components import conversation
from homeassistant.core import Context
from test_household import create, grant, say
from test_v022_admission import fill_replay


@pytest.mark.parametrize("run", [1, 2, 3])
@pytest.mark.parametrize("error", ["busy", "duplicate"])
async def test_native_overload(installed, run, error):
    """Repeat an established conversation. The identical log observer forwards each snapshot."""
    h, entry, owner = installed
    rt = entry.runtime_data
    lamp = create(h, "light", "desk", "Bogenlampe", "Atelier", value="off")
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [lamp])
    text = "Ist die Bogenlampe an?"
    cid = "native-overload"
    observed = {"snapshots": 0, "contents": 0}
    original = conversation.ChatLog.as_dict
    request = Context(user_id=owner.id)
    previous = await say(h, entry, owner.id, text, cid, context=request)
    assert "ausgeschaltet" in previous[0] and previous[1] == cid
    fill_replay(rt)
    before = rt.dialogs.seen.copy()
    expected = rt.messages("de").say(error)
    history = rt.dialogs.sessions[(owner.id, "assist:text", cid)]
    prior = history.sequence
    await h.async_block_till_done()

    def snapshot(chat):
        if chat.conversation_id == cid:
            observed["snapshots"] += 1
            observed["contents"] += len(chat.content)
        return original(chat)

    elapsed = []
    with patch.object(conversation.ChatLog, "as_dict", snapshot):
        cpu = thread_time_ns()
        start = perf_counter_ns()
        for _ in range(400):
            context = request if error == "duplicate" else Context(user_id=owner.id)
            t = perf_counter_ns()
            reply = await say(h, entry, owner.id, text, cid, context=context)
            elapsed.append(perf_counter_ns() - t)
            assert reply == (expected, cid) and rt.last_error == error
            await asyncio.sleep(0)
        wall = perf_counter_ns() - start
        used = thread_time_ns() - cpu

    assert rt.counts["rejected"] == 400
    assert not rt.requests and not rt.provider.calls and history.sequence == prior
    assert rt.dialogs.seen == before
    print(
        "NATIVE22",
        json.dumps(
            dict(
                run=run,
                error=error,
                rejected=400,
                wall_ms=round(wall / 1e6, 3),
                cpu_ms=round(used / 1e6, 3),
                p95_ms=round(sorted(elapsed)[379] / 1e6, 4),
                **observed,
            )
        ),
    )
