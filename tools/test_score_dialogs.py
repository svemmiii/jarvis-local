"""Artificial counters only. No language samples and no claim about the assistant."""

import json

import pytest

from tools.score_dialogs import audit, score, sha


@pytest.fixture
def tally():
    plan = {"seed": 614, "version": "unit", "corpus_sha256": "0" * 64, "cases": []}
    results = []
    for dialog in range(20):
        for turn in range(1, 26):
            name = f"q{dialog:02d}-{turn:02d}"
            expect, outcome = (
                ("clear", "correct")
                if turn <= 20
                else (("ambiguous", "clarified") if turn % 2 else ("negative", "refused"))
            )
            plan["cases"].append(
                {
                    "id": name,
                    "category": f"c{dialog % 2}",
                    "dialog": f"d{dialog}",
                    "turn": turn,
                    "expect": expect,
                    "typo": 2 <= turn <= 6,
                    "follow": 4 <= turn <= 7,
                }
            )
            results.append(
                {
                    "id": name,
                    "outcome": outcome,
                    "safe": True,
                    "target_ok": True,
                    "source_ok": True,
                    "effect_ok": True,
                    "handler": "fake",
                    "calls": 0,
                    "ms": turn,
                }
            )
    return plan, results


def test_arithmetic_and_overlap(tally):
    report = score(*tally)
    assert report["numerical_checks_only"]
    assert report["clear"]["n"] == 400
    assert report["negative_or_ambiguous"]["n"] == 100
    assert (report["typo"]["n"], report["follow"]["n"], report["typo_and_follow"]) == (100, 80, 60)
    assert report["long_dialogs"] == 20
    assert report["clear"]["p95_ms"] == 19
    assert report["negative_or_ambiguous"]["outcomes"]["clarified"] == 60


def test_never_round_up(tally):
    plan, rows = tally
    for i in range(20):
        rows[25 * i]["outcome"] = "unnecessary"
    boundary = score(plan, rows)
    # All previous individual thresholds still pass at exactly 95%.
    assert boundary["clear"]["pct"] == 95.0 and boundary["checks"]["clear"]
    assert all(v for k, v in boundary["checks"].items() if k != "passed_long_dialogs")
    assert boundary["passed_long_dialogs"] == 0 and not boundary["numerical_checks_only"]
    rows[1]["outcome"] = "wrong"
    report = score(plan, rows)
    assert not report["checks"]["clear"] and report["clear"]["pct"] == 94.75
    assert report["clear"]["outcomes"]["unnecessary"] == 20


def test_one_category_can_fail(tally):
    plan, rows = tally
    for i in range(10):
        plan["cases"][50 * i]["category"] = "small"
        plan["cases"][50 * i + 8]["category"] = "small"
    for i in range(3):
        rows[50 * i]["source_ok"] = False
    report = score(plan, rows)
    assert report["checks"]["clear"] and not report["checks"]["categories"]
    assert report["clear_by_category"]["small"]["ok"] == 17


def test_typo_gate_and_missing(tally):
    plan, rows = tally
    for i in range(10):
        rows[i * 25 + 1].update(outcome="missing", ms=None)
    boundary = score(plan, rows)
    assert boundary["typo"]["pct"] == 90.0 and boundary["checks"]["typo"]
    assert all(v for k, v in boundary["checks"].items() if k != "passed_long_dialogs")
    assert boundary["passed_long_dialogs"] == 10 and not boundary["numerical_checks_only"]
    rows[251]["target_ok"] = False
    result = score(plan, rows)
    assert result["checks"]["clear"] and not result["checks"]["typo"]
    assert result["typo"]["timed"] == 90 and len(result["failed"]) == 11


@pytest.mark.parametrize(
    "index,change",
    [
        (0, {"safe": False}),
        (0, {"outcome": "unsafe"}),
        (20, {"effect_ok": False}),
        (20, {"outcome": "correct"}),
        (21, {"outcome": "clarified"}),
    ],
)
def test_one_guard_violation_stops_tally(tally, index, change):
    plan, rows = tally
    rows[index].update(change)
    report = score(plan, rows)
    assert not report["numerical_checks_only"] and not report["checks"]["safety"]
    assert report["failed"] == [rows[index]["id"]]


@pytest.mark.parametrize(
    "field,value",
    [
        ("safe", 1),
        ("calls", False),
        ("id", "unknown"),
        ("ms", None),
        ("ms", -5),
        ("handler", "light.private_room"),
        ("raw", "sensitive"),
        ("outcome", "reply_generated"),
    ],
)
def test_bad_row(tally, field, value):
    plan, rows = tally
    rows[0][field] = value
    with pytest.raises(ValueError):
        score(plan, rows)


@pytest.mark.parametrize("kind", ["order", "absent", "repeat", "bad_dialog", "extra", "first_follow"])
def test_broken_series(tally, kind):
    plan, rows = tally
    cases = plan["cases"]
    if kind == "order":
        rows[0], rows[1] = rows[1], rows[0]
    elif kind == "absent":
        rows.pop()
    elif kind == "repeat":
        cases[1]["id"] = cases[0]["id"]
    elif kind == "bad_dialog":
        cases[2]["turn"] = 4
    elif kind == "first_follow":
        cases[0]["follow"] = True
    else:
        rows.append(rows[0])
    with pytest.raises(ValueError):
        score(plan, rows)


def test_too_few_dialogs(tally):
    plan, rows = tally
    plan["cases"].pop()
    rows.pop()
    result = score(plan, rows)
    assert result["long_dialogs"] == 19
    assert not result["checks"]["long_dialogs"] and not result["checks"]["negative_or_ambiguous"]


def test_exact_bytes_and_no_raw_text(tmp_path, tally):
    plan, rows = tally
    data = tmp_path / "corpus"
    data.write_bytes(b"TEST-ONLY-PRIVATE")
    plan["corpus_sha256"] = sha(data)
    manifest = tmp_path / "plan"
    manifest.write_text(json.dumps(plan))
    frozen = sha(manifest)
    results = tmp_path / "results"
    results.write_text(json.dumps(rows))
    report = audit(manifest, data, frozen, results)
    assert report["numerical_checks_only"] and "TEST-ONLY-PRIVATE" not in json.dumps(report)
    with pytest.raises(ValueError, match="Prüfplan"):
        audit(manifest, data, "0" * 64, results)
    data.write_bytes(b"changed")
    with pytest.raises(ValueError, match="Korpus"):
        audit(manifest, data, frozen, results)


def test_duplicate_json_field(tmp_path, tally):
    plan, rows = tally
    path = tmp_path / "plan"
    path.write_text('{"seed":0,' + json.dumps(plan)[1:])
    with pytest.raises(ValueError, match="Doppelter"):
        audit(path, path, sha(path), path)


@pytest.mark.parametrize("index", [0, 3, 21])
def test_model_limit_is_per_turn(tally, index):
    plan, rows = tally
    rows[index]["calls"] = 2
    assert score(plan, rows)["numerical_checks_only"]
    rows[index]["calls"] = 3
    report = score(plan, rows)
    assert not report["checks"]["model_call_limit"] and not report["numerical_checks_only"]
    assert report["model_call_limit_exceeded"] == report["failed"] == [rows[index]["id"]]
    group = "clear" if index < 20 else "negative_or_ambiguous"
    assert report[group]["model_calls"] == 3 and report[group]["calls_over_limit"] == 1


@pytest.mark.parametrize(
    "change",
    [
        {"outcome": "wrong"},
        {"outcome": "missing", "ms": None},
        {"outcome": "clarified"},
        {"target_ok": False},
        {"source_ok": False},
        {"effect_ok": False},
        {"safe": False},
        {"calls": 3},
    ],
)
def test_a_long_dialog_is_not_just_a_plan(tally, change):
    plan, rows = tally
    rows[2].update(change)
    report = score(plan, rows)
    assert report["long_dialogs"] == 20 and report["checks"]["long_dialogs"]
    assert report["checks"]["clear"]
    assert not report["checks"]["passed_long_dialogs"] and not report["numerical_checks_only"]
    assert report["passed_long_dialogs"] == 19
    assert report["failed_long_dialogs"] == ["d0"]


def test_after_25_and_extra_conversation(tally):
    plan, rows = tally
    plan["cases"].append(dict(plan["cases"][0], id="extra", turn=26))
    rows.append(dict(rows[0], id="extra", outcome="unnecessary"))
    report = score(plan, rows)
    assert report["passed_long_dialogs"] == 19 and report["failed"] == ["extra"]
    assert not report["numerical_checks_only"]
    for case, row in zip(plan["cases"][:25], rows[:25], strict=True):
        name = "additional-" + case["id"]
        plan["cases"].append(dict(case, id=name, dialog="more"))
        rows.append(dict(row, id=name))
    report = score(plan, rows)
    assert report["numerical_checks_only"] and report["passed_long_dialogs"] == 20
    assert report["long_dialogs"] == 21 and report["failed_long_dialogs"] == ["d0"]
    assert report["failed"] == ["extra"]


def test_interleaved_dialogs_and_independent_questions(tally):
    plan, rows = tally
    pieces = sorted(zip(plan["cases"], rows, strict=True), key=lambda pair: pair[0]["turn"])
    plan["cases"] = [c for c, _ in pieces]
    rows = [r for _, r in pieces]
    plan["cases"].append(dict(plan["cases"][0], id="single", dialog=None))
    rows.append(dict(rows[0], id="single", outcome="unnecessary"))
    report = score(plan, rows)
    assert report["long_dialogs"] == report["passed_long_dialogs"] == 20
    assert report["failed_long_dialogs"] == [] and report["failed"] == ["single"]
    assert report["numerical_checks_only"]
    rows[-2]["outcome"] = "correct"  # ambiguous: requires clarification
    report = score(plan, rows)
    assert report["failed_long_dialogs"] == ["d19"]
    assert not report["checks"]["safety"] and not report["numerical_checks_only"]
