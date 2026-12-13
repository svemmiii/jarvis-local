"""X22/X25. Show observed timings on request, never invent a baseline or a successful action."""

import json
from time import monotonic

import pytest
from test_v014 import lamp

from custom_components.friday_local import trace_data
from custom_components.friday_local.diagnostics import async_get_config_entry_diagnostics


def local(ms, **fields):
    return {
        "path": "local",
        "model_calls": 0,
        "local_ms": ms,
        "duration_ms": ms,
        "result": "local_answer",
        "request_id": "private-fixture-string",
        **fields,
    }


def test_quantiles_and_strict_threshold():
    rows = [local(n) for n in range(1, 19)] + [local(250), local(999)]
    report = trace_data.latency_summary(rows[::-1])
    assert report["local"] == dict(
        n=20, p50_ms=10.5, p95_ms=250, max_ms=999, limit_ms=250, inclusive=False, over=2
    )
    assert report["switch"] is None and report["model"] is None
    assert "private-fixture-string" not in json.dumps(report)
    assert trace_data.latency_summary([local(249.9)])["local"]["over"] == 0


@pytest.mark.parametrize(
    "wait",
    [
        "dispatch_ms",
        "hardware_ms",
        "web_ms",
        "api_ms",
        "model_wait_ms",
        "recorder_ms",
        "model_gate_ms",
        "readiness_ms",
        "model_queue_ms",
    ],
)
def test_io_is_not_the_local_series(wait):
    assert trace_data.latency_summary([local(38, **{wait: 1})])["local"] is None


def test_separate_series_and_no_fictitious_observation():
    switch = local(14, duration_ms=3000, operation="on", sent=1, confirmed=1, dispatch_ms=2986)
    model = local(3, path="model", duration_ms=17003, model_calls=1, result="model_answer")
    rows = [
        local(4),
        local(21, result="rejected"),
        switch,
        {**switch, "duration_ms": 3000.1},
        {**switch, "failed": 1},
        {**switch, "confirmed": 0},
        {**switch, "operation": "volume"},
        {**switch, "sent": 2},
        {**switch, "result": "failed"},
        local(10, recorder_called=True),
        model,
        {**model, "result": "caller_cancelled"},
    ]
    report = trace_data.latency_summary(rows)
    assert report["local"]["n"] == 2
    assert report["switch"]["n"] == 2 and report["switch"]["over"] == 1
    assert report["switch"]["inclusive"] is True and report["switch"]["limit_ms"] == 3000
    assert report["model"] == dict(n=1, p50_ms=17003, p95_ms=17003, max_ms=17003)
    assert report["recorded"] == len(rows)
    assert report["lag_limit_ms"] == 50 and "lag_ms" not in report


@pytest.mark.parametrize("bad", [None, True, "private-fixture-string", -1, float("inf"), float("nan")])
def test_bad_samples_not_timed_as_zero(bad):
    report = trace_data.latency_summary([local(bad), {}, local(0)])
    assert report["local"]["n"] == 1 and report["local"]["p95_ms"] == 0
    assert "private-fixture-string" not in json.dumps(report, allow_nan=False)


async def test_export_matches_live_and_forgets_ranges(installed):
    h, entry, user = installed
    rt, eid, calls, ask = await lamp(installed)
    assert not rt.tracing() and rt.report()["timing_summary"] is None
    await ask("Was ist 6 plus 4?")
    assert rt.report()["timing_summary"] is None
    rt.settings.update(diagnostic_trace=True)
    await ask("Was ist 12 plus 9?")
    await ask("Schalte das Fensterlicht ein")
    snapshot = await async_get_config_entry_diagnostics(h, entry)
    summary = snapshot["timing_summary"]
    assert summary["recorded"] == 2 and summary["local"]["n"] == 1
    assert len(calls) == 1 and summary["switch"]["n"] == 1
    assert summary["switch"]["p95_ms"] == rt.traces[-1][1]["duration_ms"]
    assert eid not in json.dumps(summary) and user.id not in json.dumps(summary)
    first, second = rt.traces
    rt.traces[0] = (monotonic() - 8 * 86400, first[1])
    assert rt.report()["timing_summary"]["local"] is None
    rt.traces.clear()
    assert rt.report()["timing_summary"] is None


async def test_on_demand_only(installed, monkeypatch):
    rt, eid, calls, ask = await lamp(installed)
    rt.settings.update(diagnostic_trace=True)
    invocations = []
    monkeypatch.setattr(trace_data, "latency_summary", lambda rows: invocations.append(len(rows)))
    await ask("Was ist 9 plus 3?")
    assert not invocations
    rt.report()
    assert invocations == [1]
