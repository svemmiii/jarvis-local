"""Request-local numeric diagnostics, discarded unless the admin enabled tracing."""

from contextlib import contextmanager, nullcontext
from contextvars import ContextVar
from math import ceil, isfinite
from statistics import median
from time import monotonic

started_at = ContextVar("friday_start", default=None)
current = ContextVar("friday_trace", default=None)
deadline = ContextVar("friday_deadline", default=None)


def measure(field):
    """Time nested operations only when this request already has a diagnostic trace."""
    trace = current.get()
    return nullcontext() if trace is None else _elapsed(trace, field)


@contextmanager
def _elapsed(trace, field):
    start = monotonic()
    try:
        yield
    finally:
        trace[field] = round(trace.get(field, 0) + max(0, monotonic() - start) * 1000, 3)


def local_ms(total, details):
    """Exclude measured waits once. Inclusive route and dispatch subphases overlap."""
    preparation = details.get("model_queue_ms", 0) + details.get("readiness_ms", 0)
    # A probe can fail before the first generation, leaving no model_wait_ms.
    wait = max(details.get("model_wait_ms", 0), preparation)
    other = sum(
        details.get(key, 0) for key in ("api_ms", "model_gate_ms", "dispatch_ms", "recorder_ms", "web_ms")
    )
    return round(max(0, total - wait - other), 1)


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
    details["technical_status"] = (
        "reply_generated" if outcome in {"local_answer", "model_answer"} else outcome
    )
    details["semantic_status"] = semantic_status(details, outcome)
    details.setdefault("pending_slot", "none")
    details.setdefault("response_question", False)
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


def semantic_status(details, outcome):
    """Report only outcomes backed by a durable write or explicit state feedback."""
    if outcome in {"caller_cancelled", "stop", "unload"}:
        return "interrupted"
    if outcome == "rejected":
        return "rejected"
    if outcome not in {"model_answer", "local_answer"}:
        return "unknown"
    if details.get("response_question"):
        return "clarification"
    if details.get("persisted"):
        return "persisted"
    if details.get("plan_result") == "cancelled":
        return "cancelled"
    confirmed = details.get("confirmed", 0)
    if details.get("stage") == "relation":
        if confirmed and confirmed == details.get("target_count"):
            return "state_confirmed"
        return "partial" if confirmed else "unconfirmed"
    sent = details.get("sent", 0)
    already = details.get("already", 0)
    if details.get("failed") or details.get("unconfirmed") or sent > confirmed:
        if confirmed or already:
            return "partial"
        return "failed" if details.get("failed") else "unconfirmed"
    if sent and confirmed == sent:
        return "state_confirmed"
    if already:
        return "already_satisfied"
    return "unverified"


def _distribution(values, limit=None, *, inclusive=False):
    """Report a median and nearest-rank p95. Missing samples are never zero."""
    ms = sorted(v for v in values if type(v) in (float, int) and 0 <= v and isfinite(v))
    if not ms:
        return None
    data = {
        "n": len(ms),
        "p50_ms": round(median(ms), 3),
        "p95_ms": ms[ceil(len(ms) * 0.95) - 1],
        "max_ms": ms[-1],
    }
    if limit is not None:
        data.update(
            limit_ms=limit,
            inclusive=inclusive,
            over=sum((v > limit if inclusive else v >= limit) for v in ms),
        )
    return data


def latency_summary(rows):
    """Admin snapshot of the bounded trace buffer. Never sample in the background.

    Interactive requests cannot establish a second HA baseline. P07 is only
    a reference value here. No names, identifiers or raw requests are copied.
    """
    local, switch, model = [], [], []
    waits = (
        "dispatch_ms",
        "hardware_ms",
        "web_ms",
        "recorder_ms",
        "api_ms",
        "model_wait_ms",
        "model_gate_ms",
        "readiness_ms",
        "model_queue_ms",
    )
    for row in rows:
        path = row.get("path")
        total = row.get("duration_ms")
        if path == "model" and row.get("result") == "model_answer" and row.get("model_calls"):
            model.append(total)
        if path != "local" or row.get("model_calls") != 0:
            continue
        if (
            row.get("operation") in {"on", "off"}
            and row.get("result") == "local_answer"
            and row.get("sent") == row.get("confirmed") == 1
            and not row.get("unconfirmed")
            and not row.get("failed")
        ):
            switch.append(total)
        elif (
            not row.get("sent")
            and not row.get("recorder_called")
            and not any(row.get(k) for k in waits)
            and not row.get("persisted")
            and row.get("result") in {"local_answer", "rejected"}
        ):
            local.append(row.get("local_ms"))
    return {
        "recorded": len(rows),
        "local": _distribution(local, 250),
        "switch": _distribution(switch, 3000, inclusive=True),
        "model": _distribution(model),
        "lag_limit_ms": 50,
    }
