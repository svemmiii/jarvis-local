"""Protect raw measurements, exact workload sizes and nonzero outcomes on the Pi."""

import json
import sys
from copy import deepcopy
from types import SimpleNamespace

import pytest

from tools import check_pi as pi


def peak():
    metrics = {k: {"n": n, "p95_ms": 2} for k, n in pi.PEAK.items()}
    active = deepcopy(metrics)
    active["automation"].update(p95_ms=52, p99_ms=70, max_ms=120)
    data = dict(
        core="ha",
        comparison="friday",
        long=True,
        sustained=False,
        split=False,
        mode="off",
        ticks=6000,
        model_step=20,
        light_step=6,
        delta_ms=dict(automation=50, heartbeat=0, state_listener=0),
        measurements=dict(baseline=metrics, friday=active),
        rejected=0,
    )
    phases = [
        dict(mode=m, busy=dict(light=0, model=0), automation_over_50ms=1)
        for m in ("baseline", "friday", "friday", "baseline")
    ]
    return dict(
        ha="ha",
        source_sha256="hash",
        plan="peak",
        limit_ms=50,
        runs=[dict(label="01-peak", complete=True, results=[data], phases=phases, exit=0)],
    )


def compare(data):
    return pi.compare(data, "ha", "hash", "peak")


def test_exact_limit_and_original_failures():
    data = peak()
    assert compare(data)["passed"]
    run = data["runs"][0]
    run["exit"] = 1
    assert not compare(data)["passed"]
    run["exit"] = 0
    run["results"][0]["delta_ms"]["heartbeat"] = 50.00001
    assert not compare(data)["passed"]


@pytest.mark.parametrize("metric", pi.PEAK)
def test_missing_event_or_question(metric):
    data = peak()
    data["runs"][0]["results"][0]["measurements"]["friday"][metric]["n"] -= 1
    with pytest.raises(ValueError):
        compare(data)


def test_refusals_and_partial_reports():
    data = peak()
    row = data["runs"][0]
    row["phases"][1]["busy"]["light"] = 1
    with pytest.raises(ValueError):
        compare(data)
    row["results"][0]["rejected"] = 1
    assert not compare(data)["passed"]
    row["complete"] = False
    with pytest.raises(ValueError):
        compare(data)


@pytest.mark.parametrize(
    "key,value", [("ha", "other"), ("source_sha256", "other"), ("limit_ms", 51), ("runs", [])]
)
def test_wrong_profile_is_invalid(key, value):
    data = peak()
    data[key] = value
    with pytest.raises(ValueError):
        compare(data)


def test_regular_keeps_all_three_results():
    records = {
        k: dict(n_per_mode=n, baseline_p95_ms=10, friday_p95_ms=3, delta_ms=-7)
        for k, n in pi.REGULAR.items()
    }
    results = [dict(core="ha", comparison="friday", p07=records, phase_trace=[])]
    runs = [
        dict(label=f"0{i}-regular", complete=True, exit=int(i == 2), results=results) for i in range(1, 4)
    ]
    data = dict(ha="ha", source_sha256="hash", plan="regular", limit_ms=50, runs=runs)
    result = pi.compare(data, "ha", "hash", "regular")
    assert [r["passed"] for r in result["runs"]] == [True, False, True]
    assert not result["passed"]
    runs.pop()
    with pytest.raises(ValueError):
        pi.compare(data, "ha", "hash", "regular")


def test_no_overwrite_and_continue_after_incomplete_step(tmp_path, monkeypatch):
    folder = tmp_path / "run"
    monkeypatch.setattr(sys, "argv", ["check_pi.py", "--output", str(folder)])
    calls = []

    def mock_run(args, **kwargs):
        calls.append(args)
        return SimpleNamespace(returncode=1)

    monkeypatch.setattr(pi.subprocess, "run", mock_run)
    assert pi.main() == 1
    report = json.loads((folder / "summary.json").read_text())
    assert len(calls) == len(report["stages"]) == 6
    assert all(not r["complete"] for r in report["stages"])
    assert report["finished"] and not report["passed"] and not report["series_passed"]
    assert "fehlgeschlagen" in (folder / "Ergebnisse.md").read_text()
    with pytest.raises(FileExistsError):
        pi.main()
    assert len(calls) == 6


def test_single_peak_does_not_certify_series(tmp_path, monkeypatch):
    folder = tmp_path / "run"
    monkeypatch.setattr(sys, "argv", ["check_pi.py", "--output", str(folder), "--single-peak"])

    def success(label, *_):
        return dict(label=label, complete=True, passed=True, seconds=1, cpu_s=1)

    monkeypatch.setattr(pi, "run_stage", success)
    assert pi.main() == 0
    report = json.loads((folder / "summary.json").read_text())
    assert report["passed"] and not report["series_passed"]
    assert report["plan"] == ["capacity", "local", "regular", "peak-1"]


def local_log(p95=1.0):
    def cases(names, n):
        return {name: dict(n=n, p95_ms=p95, p50_ms=0.5) for name in sorted(names)}

    for flag in (False, True):
        for i in range(1, 4):
            yield json.dumps(
                dict(core="ha", diagnostic=flag, run=i, targets=1000, cases=cases(pi.NORMAL, 25))
            )
            samples = {mode: cases(["area", "sensor", "control"], 20) for mode in pi.PRESSURE}
            yield ".STRESS022 " + json.dumps(
                dict(core="ha", tracing=flag, run=i, grants=1000, dispatch=63, samples=samples)
            )


def test_local_limit_is_strict_and_runs_are_unique():
    assert pi.local_times("\n".join(local_log(249.999)), "ha")["passed"]
    assert not pi.local_times("\n".join(local_log(250)), "ha")["passed"]
    rows = list(local_log())
    with pytest.raises(ValueError):
        pi.local_times("\n".join(rows[:-1]), "ha")
    with pytest.raises(ValueError):
        pi.local_times("\n".join([*rows, rows[0]]), "ha")


def test_capacity_does_not_hide_unexpected_dispatch_or_storage():
    phases = [
        dict(name=name, counts={"ok": n}, after=dict(sessions=32, exact=512, filters=98304))
        for name, n in (("read", 640), ("knowledge", 96), ("control", 1))
    ]
    record = dict(dispatch=1, model=96, reasons={}, phases=phases)
    report = dict(
        homeassistant="ha", workload=[record], tests={str(i): True for i in range(30)}, exit=0, passed=True
    )
    assert pi.capacity(report, "ha")["passed"]
    record["dispatch"] = 2
    assert not pi.capacity(report, "ha")["passed"]
    record["dispatch"] = 1
    phases[0]["after"]["sessions"] = 33
    assert not pi.capacity(report, "ha")["passed"]
    report["tests"].pop("1")
    with pytest.raises(ValueError):
        pi.capacity(report, "ha")


def test_registry_failure_is_separate_from_automation_timing(tmp_path):
    light = json.dumps(dict(large_targets=8000, case="light", measured_turns=8, longest_thread_cpu_ms=61))
    lines = [
        "." + light,
        "FAUTO_SCALE 1000 1000 50 4",
        "FAILED tests/test_responsiveness.py::test_large_registry_lookup - AssertionError",
    ]
    (tmp_path / "01-regular.log").write_text("\n".join(lines))
    result = dict(passed=True, runs=[dict(passed=True, label="01-regular")])
    pi.attach_details(result, tmp_path)
    assert not result["passed"]
    assert result["runs"][0]["detail"]["failures"] == ["8.000 Freigaben"]
    assert result["runs"][0]["detail"]["thread_cpu_ms"] == {"light": 61}
    assert not result["runs"][0]["detail"]["all_samples"]
