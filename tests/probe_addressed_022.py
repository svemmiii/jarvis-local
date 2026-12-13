"""X01/X05/X22. Saturate the provider and replay table together, then use HA Assist."""

import asyncio
import json

import pytest
from test_history import payload
from test_runtime import message
from test_v014 import lamp
from test_v022_knowledge import model
from test_v022_peak_edges import fill_strict


@pytest.mark.parametrize(
    "first,follow",
    [
        ("Ich möchte, dass du das Fensterlicht einschaltest.", "Die bitte gleich wieder ausmachen."),
        ("I need you to switch Fensterlicht on.", "Now I'd like you to turn it off."),
    ],
    ids=("de", "en"),
)
async def test_three_slots_under_model_pressure(installed, first, follow):
    _, _, owner = installed
    rt, eid, calls, ask = await lamp(installed)
    model(rt, [])
    ready, release = asyncio.Event(), asyncio.Event()
    entered = 0

    async def hold(*args, **kwargs):
        nonlocal entered
        entered += 1
        ready.set()
        await release.wait()
        return payload("Rund 8849 Meter.")

    rt.provider.request = hold
    d = rt.dialogs

    async def question(i):
        return await rt.handle(message(owner, "Wie hoch ist der Mount Everest?"), f"question-{i}")

    jobs = [asyncio.create_task(question(0))]
    try:
        async with asyncio.timeout(5):
            await ready.wait()
            jobs.extend(asyncio.create_task(question(i)) for i in range(1, 5))
            while rt.provider.waiting != 4:
                await asyncio.sleep(0.005)
            assert rt.provider.running == 1
            refused = message(owner, "Wie hoch ist der Mount Everest?")
            assert (await rt.handle(refused, "question-5"))[0] == rt.messages("de").say("busy")
            assert len(d.recent["local_model"]) == 1
            oldest = next(iter(d.recent["local_model"]))
            for _ in range(2):
                assert "ausgeschaltet" in await ask("Ist das Fensterlicht an?", "read")
            assert len(d.recent["read"]) == 2
            fill_strict(d)
            # The refusal came first. Its ID is safe to compact before the two completed reads.
            protected = set(d.seen) - set(d.recent["read"]) - {oldest}
            assert len(protected) == 509
            for line, verb, free in ((first, "turn_on", 2), (follow, "turn_off", 1), (first, "turn_on", 0)):
                reply = await ask(line, "control")
                assert calls and calls[-1][:2] == (verb, eid), reply
                assert len(d.seen) == 512 and len(d.recent["read"]) == free
                assert protected.issubset(d.seen) and oldest not in d.seen and not d.recent["local_model"]
                assert (await rt.handle(refused, "repeated"))[0] == rt.messages("de").say("duplicate")
                assert rt.provider.waiting == 4 and rt.provider.running == 1
            assert await ask(follow, "control") == rt.messages("de").say("busy")
            assert not rt.planner.tasks and not rt.db.jobs
            await rt.handle(message(owner, "Stopp"), "question-3")
            assert await jobs[3] == ("", False)
            assert rt.provider.waiting == 3 and rt.provider.running == 1
    finally:
        release.set()
        await asyncio.gather(*jobs)
    assert entered == 4 and not rt.provider.waiting and not rt.provider.running
    assert [row[:2] for row in calls] == [("turn_on", eid), ("turn_off", eid), ("turn_on", eid)]
    assert not rt.requests and not rt.planner.tasks and not rt.db.jobs
    # The refused turn stays refused. A new command becomes possible once the model calls end.
    assert len(d.recent["local_model"]) == 4 and len(d.seen) == 512
    await ask(follow, "control")
    assert len(calls) == 4 and calls[-1][:2] == ("turn_off", eid)
    assert len(d.seen) == 512 and len(d.recent["local_model"]) == 3 and not rt.requests
    reasons = rt.report()["capacity_rejections"]
    print(
        "ADDRESSED29",
        json.dumps(dict(exact=len(d.seen), reasons=reasons, dispatch=len(calls), entered=entered)),
    )
    assert reasons == {"model_queue": 1, "replay": 1}
