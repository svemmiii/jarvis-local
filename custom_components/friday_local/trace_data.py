"""Request-local numeric diagnostics, discarded unless the admin enabled tracing."""

from contextvars import ContextVar

current = ContextVar("friday_trace", default=None)
deadline = ContextVar("friday_deadline", default=None)


def record(**values):
    if (trace := current.get()) is not None:
        if (stage := values.get("stage")) and stage != trace.get("stage"):
            stages = trace.setdefault("stages", [])
            if len(stages) < 12:
                stages.append(stage)
        trace.update(values)


def exclude(reason):
    if (trace := current.get()) is not None:
        counts = trace.setdefault("excluded", {})
        counts[reason] = counts.get(reason, 0) + 1
