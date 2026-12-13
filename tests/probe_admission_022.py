"""Non-CI comparison. Run the same script in each tree using an isolated HA fixture."""

import asyncio
import json
from collections import Counter
from time import perf_counter_ns

import pytest
from test_runtime import message


@pytest.mark.parametrize("reason", ["duplicate", "busy"])
@pytest.mark.parametrize("width", [1, 16])
async def test_rejected_burst(installed, reason, width):
    _, entry, owner = installed
    rt = entry.runtime_data
    retry = message(owner, "Hallo")
    await rt.handle(retry, "first")
    if reason == "busy":
        for i in range(511):
            rt.dialogs.admit(i)
    initial = rt.dialogs.seen.copy()
    initial_sessions = rt.dialogs.sessions.copy()
    messages = {rt.messages("de").say(code): code for code in ("busy", "duplicate")}
    replies = Counter()
    start = perf_counter_ns()
    for pos in range(0, 400, width):
        batch = await asyncio.gather(
            *(
                rt.handle(retry if reason == "duplicate" else message(owner, "Hallo"), str(n))
                for n in range(pos, pos + width)
            )
        )
        replies.update(messages.get(text, "unexpected") for text, _ in batch)
    elapsed = round((perf_counter_ns() - start) / 1e6, 3)
    after = len(rt.dialogs.sessions)
    same_sessions = rt.dialogs.sessions == initial_sessions
    same_ids = rt.dialogs.seen == initial
    answered = rt.counts["local_answer"]
    recovery = None
    if reason == "duplicate":
        await rt.handle(message(owner, "Hallo"), "new-legitimate")
        recovery = rt.counts["local_answer"] == answered + 1
    print(
        "ADMISSION13",
        json.dumps(
            dict(
                rejected=reason,
                width=width,
                milliseconds=elapsed,
                counts=replies,
                previous_slots=len(initial_sessions),
                slots_after=after,
                ids_after=len(initial),
                ids_unchanged=same_ids,
                fresh_accepted=recovery,
            )
        ),
    )
    assert answered == 1 and same_ids and not rt.requests and not rt.provider.calls
    assert same_sessions and replies == {reason: 400}
    assert reason == "busy" or recovery
