"""Request-local numeric diagnostics, discarded unless the admin enabled tracing."""

from contextvars import ContextVar
from time import monotonic

started_at = ContextVar("friday_start", default=None)
current = ContextVar("friday_trace", default=None)
deadline = ContextVar("friday_deadline", default=None)


def record(**values):
    if (trace := current.get()) is not None:
        if (stage := values.get("stage")) and stage != trace.get("stage"):
            if end := deadline.get():
                trace.setdefault("remaining_s", {})[stage] = round(max(0, end - monotonic()), 3)
            stages = trace.setdefault("stages", [])
            if len(stages) < 12:
                stages.append(stage)
        trace.update(values)


def exclude(reason):
    if (trace := current.get()) is not None:
        counts = trace.setdefault("excluded", {})
        counts[reason] = counts.get(reason, 0) + 1


def finish(details, outcome):
    """Classify the last observable failure without inferring the caller's reason."""
    error = details.get("error") or details.get("provider_error")
    if outcome in {"caller_cancelled", "stop", "unload"}:
        details["error_phase"] = outcome
    elif error:
        phase = details.get("stage", "local")
        if details.get("timeout_kind") == "connect" or details.get("transport_error") in (
            "connection",
            "refused",
            "unreachable",
        ):
            phase = "connect"
        elif phase == "readiness":
            phase = details.get("http_operation", phase)
        elif error in {"model_truncated", "schema"} and phase == "generation":
            phase = "response"
        elif error == "model_loading":
            phase = "loading"
        elif error.startswith("job_") or error in {"no_notify", "jobs_disabled"}:
            phase = "job_policy"
        details["error_phase"] = phase
        if error == "timeout" and not details.get("timeout_kind"):
            details.update(timeout_kind=phase, phase_limit_s=details.get("http_limit_s"))
    else:
        details["error_phase"] = None
