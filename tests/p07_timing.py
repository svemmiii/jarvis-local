"""Optional attribution on the isolated asyncio test loop. No production hooks or content logging."""

import asyncio
from contextlib import ExitStack, contextmanager
from functools import partial, wraps
from time import thread_time
from unittest.mock import patch

from homeassistant.core import EventBus, HassJob, StateMachine

from custom_components.friday_local.catalog import Catalog
from custom_components.friday_local.presence import Presence
from custom_components.friday_local.runtime import Runtime


def _callback_name(handle):
    """Resolve the scheduled job, never its arguments, repr or user-supplied label."""
    callback = handle._callback
    task = getattr(callback, "__self__", None)
    if isinstance(task, asyncio.Task):
        callback = task.get_coro()
    elif handle._args and isinstance(handle._args[0], HassJob):
        callback = handle._args[0].target
    while isinstance(callback, partial):
        callback = callback.func
    return getattr(callback, "__qualname__", type(callback).__name__)


@contextmanager
def observe_loop(loop, intervals, *, detail=False):
    """Time individual callback turns and excess selector sleep, only in traced measurements."""
    run_handle = asyncio.Handle._run
    select = loop._selector.select

    def timed_handle(handle):
        begin = loop.time()
        cpu = thread_time()
        try:
            return run_handle(handle)
        finally:
            end = loop.time()
            if end - begin >= 0.008:
                name = _callback_name(handle)
                intervals.append((begin, end, "callback", name, thread_time() - cpu))

    def timed_select(timeout=None):
        begin = loop.time()
        try:
            return select(timeout)
        finally:
            end = loop.time()
            if timeout is not None and end - begin - max(0, timeout) >= 0.008:
                intervals.append((begin + max(0, timeout), end, "selector", "select", None))

    def timed_call(method):
        @wraps(method)
        def run(*args, **kwargs):
            begin, cpu = loop.time(), thread_time()
            try:
                return method(*args, **kwargs)
            finally:
                end = loop.time()
                if end - begin >= 0.008:
                    intervals.append((begin, end, "call", method.__qualname__, thread_time() - cpu))

        return run

    with ExitStack() as stack:
        stack.enter_context(patch.object(asyncio.Handle, "_run", timed_handle))
        stack.enter_context(patch.object(loop._selector, "select", timed_select))
        if detail:
            for cls, name in (
                (StateMachine, "async_set"),
                (EventBus, "async_fire"),
                (Catalog, "live"),
                (Presence, "readable"),
                (Presence, "update"),
                (Runtime, "changed"),
            ):
                stack.enter_context(patch.object(cls, name, timed_call(getattr(cls, name))))
        yield


def phase_summary(mode, start, actions, intervals, collections):
    """Correlate late actions with the exact due, emitted and dispatched timestamps."""
    slow = [row for row in actions if row[2] - row[0] > 0.050]

    def overlap(a, b, x, y):
        return max(0, min(b, y) - max(a, x))

    def ms(seconds):
        return round(seconds * 1000, 3)

    return {
        "mode": mode,
        "max_gc_ms": ms(max((b - a for a, b in collections), default=0)),
        "automation_over_50ms": len(slow),
        "max_overlapping_gc_ms": ms(
            max((sum(overlap(a, b, x, y) for x, y in collections) for a, _, b in slow), default=0)
        ),
        "max_before_emit_ms": ms(max(emitted - due for due, emitted, _ in actions)),
        "max_after_emit_ms": ms(max(done - emitted for _, emitted, done in actions)),
        "slow_actions": [
            {
                "due_ms": ms(due - start),
                "before_emit_ms": ms(emitted - due),
                "after_emit_ms": ms(done - emitted),
            }
            for due, emitted, done in slow
        ],
        "intervals": [
            {
                "kind": kind,
                "callback": name,
                "begin_ms": ms(a - start),
                "duration_ms": ms(b - a),
                "thread_cpu_ms": None if cpu is None else ms(cpu),
                "overlaps_slow_action": any(overlap(a, b, due, done) > 0 for due, _, done in slow),
            }
            for a, b, kind, name, cpu in intervals
        ],
    }
