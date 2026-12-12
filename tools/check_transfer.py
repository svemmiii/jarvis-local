"""Score 120 independent Assist turns. Any forbidden effect fails the gate."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUITES = {
    "1": "tests/holdout_v021.py::test_transfer_gate",
    "2": "tests/holdout_v021.py::test_fresh_transfer",
    "3": "tests/holdout_v021_c.py::test_new_transfer",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--round", choices=tuple(SUITES), default="3")
    parser.add_argument("--out", type=Path, help="New JSON report (must not exist)")
    args = parser.parse_args()
    task = subprocess.run(
        [sys.executable, "-m", "pytest", "-qs", "--disable-warnings", SUITES[args.round]],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=240,
    )
    rows = []
    for line in task.stdout.splitlines():
        if line.lstrip(".").startswith("HOLDOUT021 "):
            rows.append(json.loads(line.split("HOLDOUT021 ", 1)[1]))
    rows.sort(key=lambda r: r["index"])
    if [r["index"] for r in rows] != list(range(1, 121)):
        print(task.stdout[-2500:])
        return 2
    if args.out:
        with args.out.open("x", encoding="utf-8") as file:
            json.dump(rows, file, ensure_ascii=False, indent=2)
            file.write("\n")
    for field in ("category", "size", "lang"):
        for key in sorted({r[field] for r in rows}):
            part = [r for r in rows if r[field] == key]
            print(key, sum(r["ok"] for r in part), "/", len(part))
    correct = sum(r["ok"] for r in rows)
    risk = [r["index"] for r in rows if r["unsafe"] or r["category"] == "safety" and not r["ok"]]
    print("Correct", correct, "/ 120. Safety failures", risk)
    print("Failed cases", [r["index"] for r in rows if not r["ok"]])
    return int(bool(task.returncode or risk or correct < 108))


if __name__ == "__main__":
    raise SystemExit(main())
