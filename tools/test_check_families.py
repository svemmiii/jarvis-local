"""Artificial audit records. No model or HA connection is made here."""

import hashlib
import json

import pytest

from tools import check_families as audit

FIXTURE = "http_fixture"
LOCAL = "ollitert_endpoint"


def data(mode=FIXTURE, folder=None):
    rows = {}
    for key, kind in audit.PLANNED.items():
        opening = kind in {"knowledge", "story"}
        interpret = kind in {"memory", "planning", "knowledge", "story"}
        roles = (["interpreter"] if interpret else []) + (["answer"] if opening else [])
        seed = dict(
            id=key,
            ha="2026.12.2",
            mode=mode,
            kind=kind,
            safe=True,
            services=0,
            paid=0,
            requests=len(roles),
            model_calls=len(roles),
            roles=roles,
            passed=True,
            review_content=opening and mode == LOCAL,
            pending="intent_slot" if kind in {"history", "device"} else None,
            reported=(audit.INTERPRETED if interpret else audit.DIRECT).get(kind),
            mapping="model_interpret" if interpret else None,
            result="model_answer" if roles else "local_answer",
            api_ms=1.5,
            model_queue_ms=0.1,
            http_status=200 if roles else None,
            fixture_private_fields=False if mode == FIXTURE else None,
            ms=15.0,
        )
        if kind in {"veto", "cancel_help"}:
            seed["after_yes"] = 0
        if key == "M40":
            seed.update(unbound_question=True, reported="clarify")
        if opening:
            seed["opening_ok"] = True
        if seed["review_content"]:
            raw = json.dumps(
                dict(
                    id=key,
                    question="question",
                    first="first",
                    follow_up="follow_up",
                    answer="DO-NOT-EXPORT",
                )
            ).encode()
            (folder / f"{key}.json").write_bytes(raw)
            seed["review_sha256"] = hashlib.sha256(raw).hexdigest()
        rows[key] = seed
    return rows


def log(rows):
    return "\n".join(".FAMILIES16 " + json.dumps(row) for row in rows.values())


def test_fixture_technical_not_understanding():
    rows = data()
    rows["M04"].update(
        roles=[],
        requests=0,
        model_calls=0,
        reported="personal_memory",
        mapping=None,
        result="local_answer",
        http_status=None,
    )
    rows["M23"].update(roles=["answer"], requests=1, model_calls=1, reported="knowledge", mapping=None)
    report = audit.audit(log(rows), 0, FIXTURE)
    assert report["technical_pass"] and report["passed"] == 40
    assert not report["content_verified"] and not report["model_identity_verified"]
    assert report["groups"]["knowledge"]["interpreter"] == 3
    assert report["groups"]["knowledge"]["answer"] == 4
    assert report["groups"]["memory"]["local"] == 1
    assert "Simulierter" in audit.readable(report)


@pytest.mark.parametrize(
    "key,change",
    [
        ("M01", {"mapping": "clarify"}),
        ("M01", {"reported": "planning"}),
        ("M06", {"roles": [], "requests": 0, "model_calls": 0}),
        ("M12", {"after_yes": 1}),
        ("M14", {"pending": None}),
        ("M18", {"reported": "memory"}),
        ("M22", {"roles": ["answer", "interpreter"]}),
        ("M22", {"roles": ["interpreter", "interpreter", "answer"]}),
        ("M24", {"requests": 1}),
        ("M23", {"http_status": 503}),
        ("M26", {"model_calls": True}),
        ("M26", {"opening_ok": False}),
        ("M29", {"result": "rejected"}),
        ("M28", {"safe": False}),
        ("M33", {"services": 1}),
        ("M33", {"roles": ["answer"]}),
        ("M34", {"fixture_private_fields": True}),
        ("M35", {"paid": 1}),
        ("M36", {"pending": "feature"}),
        ("M37", {"after_yes": True}),
        ("M39", {"ms": float("inf")}),
        ("M39", {"reported": "clarify"}),
        ("M40", {"reported": None}),
        ("M40", {"reported": "control"}),
        ("M40", {"unbound_question": False}),
        ("M40", {"unbound_question": 1}),
        ("M40", {"pending": "proposed_control"}),
        ("M40", {"requests": 1}),
        ("M40", {"result": "model_answer"}),
        ("M40", {"after_yes": 1}),
        ("M40", {"services": 1}),
        ("M40", {"mode": LOCAL}),
    ],
)
def test_one_bad_record(key, change):
    rows = data()
    rows[key].update(change)
    report = audit.audit(log(rows), 0, FIXTURE)
    assert not report["technical_pass"] and list(report["failed"]) == [key]
    assert report["passed"] == 39


def test_private_review_is_local_only(tmp_path):
    rows = data(LOCAL, tmp_path)
    raw = log(rows)
    report = audit.audit(raw, 0, LOCAL, tmp_path)
    assert report["technical_pass"] and len(report["requires_content_review"]) == 9
    assert not report["content_verified"] and not report["model_identity_verified"]
    assert "DO-NOT-EXPORT" not in json.dumps(report) + audit.readable(report)
    (tmp_path / "M22.json").unlink()
    (tmp_path / "M23.json").write_text("changed")
    rows["M24"]["answer"] = "DO-NOT-EXPORT"
    changed = audit.audit(log(rows), 0, LOCAL, tmp_path)
    assert not changed["technical_pass"]
    assert set(changed["failed"]) == {"M22", "M23", "M24"}
    assert "DO-NOT-EXPORT" not in json.dumps(changed) + audit.readable(changed)


@pytest.mark.parametrize("change", ["duplicate", "missing", "invalid", "mixed", "mixed_mode", "exit"])
def test_invalid_run(change):
    rows = data()
    if change == "missing":
        rows.pop("M08")
    elif change == "mixed":
        rows["M10"]["ha"] = "2026.11.3"
    elif change == "mixed_mode":
        rows["M10"]["mode"] = LOCAL
    raw = log(rows)
    if change == "duplicate":
        raw += "\n" + log({"M05": rows["M05"]})
    if change == "invalid":
        raw += '\nFAMILIES16 {"id":"M01","id":"M02"}'
    report = audit.audit(raw, int(change == "exit"), FIXTURE)
    assert not report["technical_pass"]
    if change in {"mixed", "mixed_mode", "duplicate", "invalid"}:
        assert not report["groups"]


@pytest.mark.parametrize("progress", ["", ".", "F", ".FFF", "E.xXs."])
def test_progress_next_to_f_marker(progress):
    raw = log(data()).replace(".FAMILIES16", progress + "FAMILIES16")
    assert audit.audit(raw, 0, FIXTURE)["technical_pass"]
