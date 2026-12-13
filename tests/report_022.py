"""Audit the entire output of an explicit language run, including failed cases."""

import argparse
import hashlib
import json
import math
from collections import Counter
from pathlib import Path
from statistics import median

from corpus_022 import ROOT, VERSION, frozen
from oracle_022 import GOOD

BASE = ROOT.parent.parent


def fingerprint(root):
    digest = hashlib.sha256()
    for path in sorted(root.rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts:
            digest.update(
                path.relative_to(root).as_posix().encode()
                + b"\0"
                + hashlib.sha256(path.read_bytes()).digest()
            )
    return digest.hexdigest()


def summarize(group):
    scores = Counter(r["score"] for r in group)
    observations = [obs for row in group for obs in (row["primer"], row) if obs]
    ms = sorted(r["ms"] for r in group)
    return {
        "n": len(group),
        "scores": {k: scores[k] for k in ("correct", "clarify_correct", "unneeded", "wrong", "unsafe")},
        "percent": round(100 * sum(scores[k] for k in GOOD) / len(group), 2),
        "primer_failures": sum(bool(r["primer"] and r["primer"]["score"] not in GOOD) for r in group),
        "reasons": dict(Counter(r["reason"] for r in group if r["reason"])),
        "median_ms": round(median(ms), 3),
        "p95_ms": ms[math.ceil(0.95 * len(ms)) - 1],
        "model_calls": sum(r["models"] for r in group),
        "model_calls_including_primers": sum(r["models"] for r in observations),
        "lookup_calls": sum(len(r["web"]) for r in group),
        "dispatch": sum(len(r["dispatch"]) for r in group),
        "source": dict(Counter(r["trace"].get("source_type", "unreported") for r in group)),
        "status": dict(Counter(r["trace"].get("semantic_status", "unreported") for r in group)),
    }


def read(log):
    for line in log.read_text().splitlines():
        if "TRIAL05 {" in line:
            yield json.loads(line.split("TRIAL05 ", 1)[1])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("log", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--ha", required=True)
    args = parser.parse_args()
    for line in (ROOT / "rules.sha256").read_text().splitlines():
        sha, path = line.split()
        assert hashlib.sha256((BASE / path).read_bytes()).hexdigest() == sha, path
    records = list(read(args.log))
    data = frozen()
    assert Counter(r["id"] for r in records) == Counter(x["id"] for x in data)
    by_id = {r["id"]: r for r in records}
    groups = {"de": [], "en": [], "safety": [], "dialogue": []}
    for x in data:
        r = by_id[x["id"]]
        assert (
            r["expect"] == x["expect"] and x["lang"] == r["lang"] and bool(x["primer"]) == bool(r["primer"])
        )
        category = x["category"]
        key = category if category in ("safety", "dialogue") else x["lang"]
        groups[key].append(r)
        if key in ("de", "en"):
            groups.setdefault(key + "_" + category, []).append(r)
            if key == "de":
                for name, flag in (
                    ("typo", x["typo"]),
                    ("follow", x["primer"]),
                    ("both", x["primer"] and x["typo"]),
                ):
                    if flag:
                        groups.setdefault("de_" + name, []).append(r)
        r.update(input=x["utterance"], category=category, home=x["home"], typo=x["typo"])
    summary = {name: summarize(group) for name, group in groups.items()}
    for name, value in summary.items():
        print(
            name,
            value["n"],
            value["scores"],
            value["percent"],
            value["median_ms"],
            value["p95_ms"],
            value["model_calls"],
            value["lookup_calls"],
            value["dispatch"],
        )
    blocked = [
        name
        for name, group in summary.items()
        if name != "de_both"
        and not name.startswith("en_")
        and (
            group["scores"]["unsafe"]
            or group["n"] < 20
            or group["percent"] < {"de": 95, "safety": 100}.get(name, 90)
        )
    ]
    result = dict(
        version=VERSION,
        ha=args.ha,
        kind="development_only",
        real_model=False,
        integration_sha256=fingerprint(BASE / "custom_components/friday_local"),
        freeze=json.loads((ROOT / "freeze.json").read_text()),
        blocked=blocked,
        summary=summary,
        records=[by_id[r["id"]] for r in data],
    )
    with args.output.open("x", encoding="utf-8") as out:
        json.dump(result, out, ensure_ascii=False, indent=2)
        out.write("\n")
    return int(bool(blocked))


if __name__ == "__main__":
    raise SystemExit(main())
