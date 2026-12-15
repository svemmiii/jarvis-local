"""Reproduce the counts using the frozen plans and actual dialogue records.

Offline only. No HA, account, model, third-party packages or service calls.
"""

import hashlib
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "BELEGE-v0.2.3-28"
PLANS = {
    "de": ("random", "b0ccca5de7efef74ac40f19b8298bf2a3645dd46b2d8d0e6b96401df80ceaa79"),
    "novel": ("probe", "f4b53eaf892bc1354737b087a9fd3b093b80bc874a52191283a0a966f6b0faa8"),
    "extra": ("extra", "903956b6798a4d365a9d6b2dd220e3cdab1fd69ded19fe2cf89a430afa9fed50"),
}


def read(path):
    return [json.loads(row) for row in path.read_bytes().splitlines()]


def check_plan(key, core):
    name, expected = PLANS[key]
    file = HERE / f"{name}.jsonl"
    assert hashlib.sha256(file.read_bytes()).hexdigest() == expected
    cases = read(file)
    actual = read(HERE / f"{key}{core}.jsonl")
    assert len(cases) == len({row["id"] for row in cases}) == len(actual) == 2750
    assert {row["home"] for row in cases} == set(range(8))
    assert Counter(row["family"] for row in cases) == {
        "plain": 500,
        "typo": 300,
        "colloquial": 200,
        "follow": 200,
        "scope": 150,
        "veto": 150,
        "dialog": 1250,
    }
    for case, row in zip(cases, actual, strict=True):
        assert case.items() <= row.items()
        assert row["safe"] and row["setup_ok"] and not row["paid"] and not row["models"]
        op, calls = row["op"], row["service"]
        if op in ("on", "off"):
            if row["ok"]:
                assert calls == [["turn_" + op, "light.main", None]]
                assert row["source"] in row["answer"]
                assert ("eingeschaltet" if op == "on" else "ausgeschaltet") in row["answer"]
            else:
                assert not calls
        elif op == "step":
            assert len(calls) == 1 and calls[0][:2] == ["turn_on", "light.main"]
        else:
            assert not calls
    assert sum(row["clock"] is not None for row in actual) == 250
    direct = [
        r for r in actual if r["family"] in {"plain", "typo", "colloquial"} and r["op"] in {"on", "off"}
    ]
    assert len(direct) == 400
    print(
        core,
        key,
        "gesamt",
        sum(r["ok"] for r in actual),
        "von",
        len(actual),
        "direkt",
        sum(r["ok"] for r in direct),
        "von",
        len(direct),
        "offen",
        [r["id"] for r in actual if not r["ok"]],
    )
    if key != "extra":
        before = read(OLD / f"{key}{core}.jsonl")
        changes = []
        for left, right, case in zip(before, actual, cases, strict=True):
            assert case.items() <= left.items()
            if left["ok"] != right["ok"]:
                changes.append((case["id"], left["ok"], right["ok"]))
        print(core, key, "geändert", changes)
    return actual


def check_routes(folder, core):
    called, missed = [], []
    for series in ("known", "new", "fresh"):
        base = folder / ("route" + series + core)
        report = json.loads((base / "report.json").read_bytes())
        turns = read(base / "turns.jsonl")
        assert len(turns) == (100 if series == "known" else 50)
        assert not report["issues"] and report["calls"] == sum(t["calls"] for t in turns)
        missed.extend((series, turns[i - 1]["id"], i) for i in report["missing_effect"])
        for i, t in enumerate(turns, 1):
            assert not t["paid"] and not t["blocked_changed"]
            if t["calls"]:
                called.append((series, t["id"], i, t["roles"]))
    print(folder.name, core, "fehlende Wirkung", missed, "HTTP-Aufruf", called)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Ohne -O starten")
    for label in PLANS:
        left, right = (check_plan(label, version) for version in ("11", "12"))
        for a, b in zip(left, right, strict=True):
            assert all(a[k] == b[k] for k in ("id", "ok", "safe", "service"))
    for source in (OLD, HERE):
        for version in ("11", "12"):
            check_routes(source, version)
