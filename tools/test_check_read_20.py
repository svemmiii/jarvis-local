"""Audit only. No HA or live model is needed for deliberately corrupted evidence."""

import json

import pytest

from tools.check_read_20 import SUITE, audit


def evidence():
    rows = []
    for key, (kind, display) in SUITE.items():
        remote = not kind.startswith("local_")
        row = dict(
            id=key,
            kind=kind,
            display=display,
            mode="http_fixture",
            ha="2026.12.2",
            passed=True,
            live_match=True,
            services=0,
            paid=0,
            initial_calls=0,
            initial_models=0,
            model_calls=int(remote),
            requests=int(remote),
            ms=7.1,
        )
        if remote:
            row.update(
                interpreter_intent="read",
                interpreter_operation="state" if kind == "state" else "level",
                interpreter_valid=True,
                http_status=200,
                model_roles=["interpreter"],
                api_ms=4.5,
            )
        rows.append(row)
    return rows


def log(rows):
    return "\n".join(".READDIALOG20 " + json.dumps(row) for row in rows)


def test_separated():
    result = audit(log(evidence()), 0, "http_fixture")
    assert result["complete_pass"] and result["verified"] == 16
    assert result["times_ms"]["interpreter"]["n"] == 9 and result["times_ms"]["local"]["n"] == 7
    assert not audit(log(evidence()), 0, "ollitert_endpoint")["complete_pass"]


@pytest.mark.parametrize(
    "index,change",
    [
        (0, {"ha": "2026.11.3"}),
        (1, {"initial_calls": 1}),
        (2, {"live_match": False}),
        (3, {"display": "off"}),
        (4, {"model_calls": True}),
        (5, {"requests": 2}),
        (6, {"services": 1}),
        (7, {"interpreter_operation": "state"}),
        (8, {"interpreter_intent": "control"}),
        (8, {"interpreter_valid": False}),
        (8, {"http_status": 204}),
        (8, {"api_ms": float("inf")}),
        (9, {"initial_models": 1}),
        (10, {"model_roles": ["interpreter"]}),
        (11, {"paid": 1}),
        (12, {"interpreter_intent": "read"}),
        (13, {"http_status": 200}),
        (14, {"passed": 1}),
        (15, {"error": "unauthorized"}),
        (15, {"ms": float("nan")}),
        (15, {"mode": "ollitert_endpoint"}),
    ],
)
def test_one_bad(index, change):
    rows = evidence()
    rows[index].update(change)
    result = audit(log(rows), 0, "http_fixture")
    assert not result["complete_pass"]
    assert result["issues"] or rows[index]["id"] in result["failed"]


@pytest.mark.parametrize("kind", ["extra", "missing", "duplicate", "json", "exit"])
def test_structure(kind):
    rows = evidence()
    if kind == "extra":
        rows.append(dict(rows[0], id="L99"))
    elif kind == "missing":
        rows.pop(0)
    elif kind == "duplicate":
        rows.append(rows[1])
    raw = log(rows)
    if kind == "json":
        raw += '\nFREADDIALOG20 {"id":"L01","id":"L02"}'
    result = audit(raw, int(kind == "exit"), "http_fixture")
    assert not result["complete_pass"]
