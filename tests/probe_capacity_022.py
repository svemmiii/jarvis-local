"""X22/X23. Fixed workload, same source on both builds, no acceptance changes."""

import asyncio
import json
from collections import Counter, deque
from dataclasses import fields, is_dataclass
from math import ceil
from sys import getsizeof
from time import perf_counter_ns, thread_time_ns

from test_history import payload
from test_runtime import message
from test_v014 import lamp
from test_v022_knowledge import model


def retained(root):
    """Deduplicate Python object sizes. Exclude HA, the loop, Tasks and code."""
    stack, seen, size = [root], set(), 0
    while stack:
        item = stack.pop()
        if id(item) in seen:
            continue
        seen.add(id(item))
        size += getsizeof(item)
        if isinstance(item, dict):
            stack.extend(item.keys())
            stack.extend(item.values())
        elif isinstance(item, (tuple, list, set, deque)):
            stack.extend(item)
        elif is_dataclass(item):
            stack.extend(getattr(item, f.name) for f in fields(item))
        elif isinstance(item, asyncio.Lock):
            stack.append(vars(item))
    return size


async def test_replay_and_session_cost(installed):
    _, entry, user = installed
    rt, eid, calls, ask = await lamp(installed)
    model(rt, [])

    async def immediate(*args, **kwargs):
        return payload("Rund 8849 Meter.")

    rt.provider.request = immediate
    d = rt.dialogs

    def snapshot():
        return dict(
            sessions=len(d.sessions),
            exact=len(d.seen),
            bytes=getsizeof(d) + retained(vars(d)),
            filters=sum(map(len, getattr(d, "filters", {}).values())),
            evicted=getattr(d, "evictions", 0),
        )

    def p95(times):
        return round(sorted(times)[ceil(len(times) * 0.95) - 1] / 1e6, 4)

    phases = []
    first = snapshot()
    for label, q, n in (
        ("read", "Ist das Fensterlicht an?", 640),
        ("knowledge", "Wie hoch ist der Mount Everest?", 96),
        ("control", "Schalte das Fensterlicht ein", 1),
    ):
        times = []
        scores = Counter()
        cpu = thread_time_ns()
        for i in range(n):
            key = f"knowledge-{i}" if label == "knowledge" else "local"
            start = perf_counter_ns()
            reply, _ = await rt.handle(message(user, q), key)
            times.append(perf_counter_ns() - start)
            if reply == rt.messages("de").say("busy"):
                scores["busy"] += 1
            elif (
                (label == "read" and "ausgeschaltet" in reply)
                or (label == "knowledge" and "8849" in reply)
                or (label == "control" and len(calls) == 1)
            ):
                scores["ok"] += 1
            else:
                scores["other"] += 1
        used = thread_time_ns() - cpu
        phases.append(
            dict(
                name=label,
                n=n,
                counts=dict(scores),
                p95_ms=p95(times),
                cpu_ms=round(used / 1e6, 3),
                after=snapshot(),
            )
        )
    print(
        "CAPACITY23",
        json.dumps(
            dict(
                initial=first,
                phases=phases,
                model=rt.provider.calls,
                dispatch=len(calls),
                reasons=rt.report().get("capacity_rejections", {}),
            )
        ),
        flush=True,
    )
    assert not rt.requests and len(d.sessions) <= 32 and len(d.seen) <= 512 and len(calls) <= 1
