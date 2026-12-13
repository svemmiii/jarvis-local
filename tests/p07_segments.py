"""Optional CPython 3.14 probe. No profiling of other modules or persistently held frames."""

import sys
from contextlib import contextmanager
from threading import get_ident
from time import thread_time

from p07_attribution import MAX_DETAILS, ms


class Sections:
    """Time adjacent source lines, including called functions but excluding suspended awaits."""

    def __init__(self, clock, targets):
        self.owner = get_ident()
        self.clock = clock
        self.labels = {func.__code__: name for name, func in targets.items()}
        self.pending = {}
        self.samples = []
        self.dropped = 0

    def start(self, code, _offset):
        if get_ident() == self.owner:
            self.pending.pop(code, None)

    def advance(self, code, line):
        if get_ident() != self.owner:
            return
        now = self.clock()
        cpu = thread_time()
        last = self.pending.pop(code, None)
        if last is not None:
            begin, initial, number = last
            if now - begin >= 0.004:
                if len(self.samples) < MAX_DETAILS:
                    self.samples.append((begin, now, cpu - initial, self.labels[code], number))
                else:
                    self.dropped += 1
        if line is not None:
            self.pending[code] = now, cpu, line

    def leave(self, code, _offset, _value):
        self.advance(code, None)

    def report(self, start):
        return {
            "dropped": self.dropped,
            "sections_ge_4ms": [
                dict(
                    begin_ms=ms(a - start),
                    duration_ms=ms(b - a),
                    thread_cpu_ms=ms(cost),
                    function=name,
                    line=line,
                )
                for a, b, cost, name, line in self.samples
            ],
        }


@contextmanager
def observe_sections(clock, targets):
    """Only enable events for the allowlisted code objects in a fresh test process."""
    data = Sections(clock, targets)
    mon = sys.monitoring
    tool = next((i for i in (3, 4) if mon.get_tool(i) is None), None)
    if tool is None:
        raise RuntimeError("Both general monitoring IDs are in use")
    mon.use_tool_id(tool, "friday-p07-test")
    try:
        ev = mon.events
        mask = 0
        for event, handler in (
            (ev.PY_START, data.start),
            (ev.PY_RESUME, data.start),
            (ev.LINE, data.advance),
            (ev.PY_RETURN, data.leave),
            (ev.PY_YIELD, data.leave),
        ):
            mon.register_callback(tool, event, handler)
            mask |= event
        for code in data.labels:
            mon.set_local_events(tool, code, mask)
        yield data
    finally:
        mon.free_tool_id(tool)
