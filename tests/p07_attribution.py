"""Bounded, opt-in evidence for P07. All hooks are confined to the synthetic test."""

import gc
import sys
from contextlib import contextmanager
from threading import get_ident
from time import thread_time

MAX_DETAILS = 64
MIN_DETAIL = 0.001
LATE = 0.050


def ms(seconds):
    return round(seconds * 1000, 3)


def covered(begin, end, ranges):
    """Union clipped to one window. Nested calls and adjacent pauses count once."""
    cursor = begin
    total = 0.0
    for left, right in sorted(ranges):
        start, stop = max(left, cursor), min(right, end)
        if start < stop:
            total += stop - start
            cursor = stop
    return total


def site(frame):
    """Only module families, no paths, source text, locals, or retained frames."""
    nearest, friday = "other", False
    for depth in range(24):
        if frame is None:
            break
        name = frame.f_globals.get("__name__")
        if isinstance(name, str):
            for prefix in ("custom_components.friday_local", "homeassistant", "asyncio", "aiohttp"):
                if name == prefix or name.startswith(prefix + "."):
                    if depth == 0:
                        nearest = prefix
                    if prefix == "custom_components.friday_local":
                        friday = True
                    break
        frame = frame.f_back
    return nearest, friday


class Collections:
    """Track only long collections. Keep the unfiltered original P07 trace independently."""

    def __init__(self, clock):
        self.clock = clock
        self.owner = get_ident()
        self.pending = None
        self.samples = []
        self.dropped = 0

    def __call__(self, phase, info):
        if phase == "start":
            self.pending = self.clock(), thread_time(), get_ident(), info.get("generation")
        elif phase == "stop" and self.pending is not None:
            end, cpu = self.clock(), thread_time()
            begin, initial_cpu, thread, gen = self.pending
            self.pending = None
            if end - begin < MIN_DETAIL:
                return
            if len(self.samples) >= MAX_DETAILS:
                self.dropped += 1
                return
            # This is the stack at the end of the GC interval, not object ownership.
            family, friday = site(sys._getframe(1))
            cost = cpu - initial_cpu if thread == get_ident() else None
            self.samples.append((begin, end, gen, thread == self.owner, cost, family, friday))


@contextmanager
def observe_collections(clock):
    tracker = Collections(clock)
    gc.callbacks.append(tracker)
    try:
        yield tracker
    finally:
        gc.callbacks.remove(tracker)


def breakdown(start, actions, intervals, collections, tracker):
    """Keep overlap distinct from causality. Do not adjust any pass/fail criteria."""
    calls = [(a, b) for a, b, kind, *_ in intervals if kind == "callback"]
    selectors = [(a, b) for a, b, kind, *_ in intervals if kind == "selector"]
    slow = []
    for due, fired, done in actions:
        if done - due <= LATE:
            continue
        union = covered(due, done, [*calls, *selectors, *collections])
        slow.append(
            {
                "due_ms": ms(due - start),
                "delay_ms": ms(done - due),
                "gc_before_emit_ms": ms(covered(due, fired, collections)),
                "gc_after_emit_ms": ms(covered(fired, done, collections)),
                "callbacks_ms": ms(covered(due, done, calls)),
                "selector_ms": ms(covered(due, done, selectors)),
                "uncovered_ms": ms(max(0.0, done - due - union)),
                "collection_indices": [
                    i for i, (a, b, *_) in enumerate(tracker.samples) if min(b, done) > max(a, due)
                ],
            }
        )
    return {
        "actions": len(actions),
        "slow": slow,
        "dropped": tracker.dropped,
        "collections_ge_1ms": [
            {
                "begin_ms": ms(a - start),
                "duration_ms": ms(b - a),
                "generation": gen,
                "loop_thread": owner,
                "thread_cpu_ms": None if cpu is None else ms(cpu),
                "frame_family": family,
                "friday_on_stack": friday,
            }
            for a, b, gen, owner, cpu, family, friday in tracker.samples
        ],
    }
