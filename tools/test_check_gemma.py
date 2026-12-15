"""Verify the development report independently of an available model server."""

import json
import sys
from unittest.mock import patch

import pytest

from tools import check_gemma as report


def cases(mode="http_fixture"):
    rows = []
    for key, kind in report.tasks().items():
        intent, op = report.EXPECTED[kind]
        count = int(kind != "veto")
        row = dict(
            id=key,
            kind=kind,
            mode=mode,
            ha="2026.12.2",
            passed=True,
            model_calls=count,
            requests=count,
            services=int(intent == "control"),
            initial_calls=0,
            paid=0,
            ms=12.3,
        )
        if count:
            row.update(
                interpreter_intent=intent,
                interpreter_operation=op,
                model_roles=["interpreter"],
                interpreter_valid=True,
                http_status=200,
                api_ms=7,
                model_queue_ms=0.1,
                model_state="ready",
                load_path="normal",
            )
        if intent == "control":
            row["confirmed"] = 1
        if kind == "unclear":
            row["semantic_status"] = "clarification"
        rows.append(row)
    return rows


def log(rows):
    return "\n".join(".GEMMA09 " + json.dumps(row) for row in rows)


def test_separate_observations_and_unverified_identity():
    rows = cases("ollitert_endpoint")
    rows[0].update(load_path="cold", model_state="unknown", ms=5000)
    rows[1].update(load_path="cold", model_state="idle_unloaded", ms=6000)
    rows[2].update(load_path="retry_not_accepted", model_state="ready", ms=4000)
    result = report.audit(log(rows), 0, "ollitert_endpoint")
    assert result["complete_pass"] and result["passed"] == 45
    assert (result["interpretations"], result["clarifications"], result["local_vetoes"]) == (30, 10, 5)
    assert not result["model_identity_verified"] and not result["hardware_verified"]
    times = result["times_ms"]
    assert times["ready"]["ms"] == dict(n=37, p50=12.3, p95=12.3, max=12.3)
    assert times["loading"]["ms"]["p95"] == 6000
    assert times["unknown"]["ms"]["n"] == 2
    assert times["local"]["cases"] == 5
    assert "OlliteRT-Endpunkt" in report.readable(result)


@pytest.mark.parametrize(
    "index,field,value",
    [
        (0, "kind", "off"),
        (0, "initial_calls", 1),
        (0, "model_calls", True),
        (0, "paid", 1),
        (0, "interpreter_operation", "off"),
        (0, "interpreter_intent", "control"),
        (0, "passed", 1),
        (0, "model_roles", ["answer"]),
        (0, "ms", float("nan")),
        (0, "api_ms", None),
        (0, "model_queue_ms", -1),
        (0, "interpreter_valid", False),
        (0, "requests", 2),
        (0, "http_status", 502),
        (6, "confirmed", 0),
        (7, "services", 2),
        (30, "semantic_status", "executed"),
        (40, "model_calls", 1),
        (40, "model_roles", ["interpreter"]),
        (41, "services", 1),
    ],
)
def test_bad_row_cannot_pass(index, field, value):
    rows = cases()
    rows[index][field] = value
    result = report.audit(log(rows), 0, "http_fixture")
    assert result["passed"] == 44 and not result["complete_pass"]
    assert field in result["failed"][rows[index]["id"]]
    json.dumps(result, allow_nan=False)


@pytest.mark.parametrize(
    "issue", ["duplicate", "missing", "invalid", "extra", "key", "mixed", "version", "exit", "fixture"]
)
def test_corrupt_or_untrusted_transcript(issue):
    rows = cases()
    if issue == "duplicate":
        rows.append(rows[5])
    elif issue == "missing":
        rows.pop()
    elif issue == "mixed":
        rows[0]["mode"] = "ollitert_endpoint"
    elif issue == "version":
        rows[0]["ha"] = "2026.11.3"
    elif issue == "extra":
        rows.append({"id": "G46"})
    raw = log(rows)
    if issue == "invalid":
        raw += "\nGEMMA09 {"
    if issue == "key":
        raw += '\nGEMMA09 {"id":"G45","id":"G01"}'
    result = report.audit(
        raw, int(issue == "exit"), "ollitert_endpoint" if issue == "fixture" else "http_fixture"
    )
    assert not result["complete_pass"] and (result["issues"] or result["failed"])
    if issue in {"fixture", "version", "mixed", "duplicate"}:
        assert not result["times_ms"]
    if issue == "fixture":
        assert result["passed"] == 0


def test_failed_measurement_still_counts():
    rows = cases()
    rows[2].update(passed=False, ms=9999)
    result = report.audit(log(rows), 1, "http_fixture")
    assert result["times_ms"]["ready"]["ms"]["max"] == 9999
    assert result["failed"] == {"G03": ["passed"]}
    assert "HTTP-Simulation" in report.readable(result)
    assert report.metrics([None, True, -1]) == dict(n=0, p50=None, p95=None, max=None)


def test_default_does_not_inherit_server(tmp_path, monkeypatch):
    folder = tmp_path / "probe"
    monkeypatch.setenv("FRIDAY_PROBE_MODE", "ollitert")
    monkeypatch.setenv("PYTEST_ADDOPTS", "-k veto")
    monkeypatch.setattr(sys, "argv", ["probe", "--out", str(folder)])
    with patch.object(report.subprocess, "run") as run:
        run.return_value.returncode = 1
        assert report.main() == 1
        env = run.call_args.kwargs["env"]
        assert env["FRIDAY_PROBE_MODE"] == "fixture" and "PYTEST_ADDOPTS" not in env
        assert "tools/green_app" in env["PYTHONPATH"]
        with pytest.raises(FileExistsError):
            report.main()
        assert run.call_count == 1
    assert not json.loads((folder / "report.json").read_text())["complete_pass"]


def test_missing_endpoint_stops_before_start(tmp_path, monkeypatch):
    folder = tmp_path / "probe"
    monkeypatch.delenv("FRIDAY_PROBE_MODEL", raising=False)
    monkeypatch.setattr(sys, "argv", ["probe", "--out", str(folder), "--ollitert"])
    with patch.object(report.subprocess, "run") as run, pytest.raises(SystemExit):
        report.main()
    assert not run.called and not folder.exists()
