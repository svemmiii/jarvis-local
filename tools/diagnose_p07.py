"""Vergleiche P07 und die entladene Kontrolle in frischen, temporären HA-Testinstanzen."""

import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
import tempfile
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path
from time import monotonic

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = "tests/probe_p07_attribution_022.py"
SOURCES = [
    SCRIPT,
    "tests/test_responsiveness.py",
    "tests/p07_timing.py",
    "tests/p07_attribution.py",
    "tests/p07_segments.py",
    "tools/diagnose_p07.py",
]


def read_trace(output, mode, sections):
    """Missing, duplicated or partial output must never look like a pass."""
    candidates = []
    for line in output.splitlines():
        if line.lstrip(".").startswith('{"core":') and '"p07":' in line:
            candidates.append(json.loads(line.lstrip(".")))
    if len(candidates) != 1:
        raise ValueError("Expected one P07 measurement")
    data = candidates[0]
    phases = data["phase_trace"]
    if data["comparison"] != mode or [p["mode"] for p in phases] != ["baseline", mode, mode, "baseline"]:
        raise ValueError("Unexpected run order")
    counts = {"heartbeat": 240, "state_listener": 240, "automation": 48}
    if {key: row["n_per_mode"] for key, row in data["p07"].items()} != counts:
        raise ValueError("Missing P07 samples")
    for p in phases:
        a = p["attribution"]
        if a["actions"] != 24 or len(a["slow"]) != p["automation_over_50ms"]:
            raise ValueError("Incomplete action trace")
        if ("line_probe" in a) != sections:
            raise ValueError("Wrong trace mode")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="Neues Verzeichnis für lokale Messwerte")
    parser.add_argument("--pairs", type=int, default=1, choices=range(1, 6))
    parser.add_argument("--sections", action="store_true", help="Zusätzlich einzelne Codeabschnitte messen")
    args = parser.parse_args()
    base = args.output.resolve()
    base.mkdir(mode=0o700, parents=True, exist_ok=False)
    report = {
        "python": platform.python_version(),
        "ha": version("homeassistant"),
        "machine": platform.machine(),
        "cpus": sorted(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else None,
        "sections": args.sections,
        "diagnostic_only": True,
        "pairs": args.pairs,
        "sha256": {f: hashlib.sha256((ROOT / f).read_bytes()).hexdigest() for f in SOURCES},
        "runs": [],
    }
    for i in range(args.pairs):
        for mode in ("control", "friday") if i % 2 else ("friday", "control"):
            label = f"{i + 1:02}-{mode}"
            row = {"label": label, "utc": datetime.now(UTC).isoformat(), "complete": False}
            env = {
                k: v
                for k, v in os.environ.items()
                if not k.startswith(("P07_", "FRIDAY_LATENCY_", "FRIDAY_P07_"))
            }
            if args.sections:
                env["FRIDAY_P07_SECTIONS"] = "1"
            started = monotonic()
            with tempfile.TemporaryDirectory(prefix="friday-diagnose-") as tmp:
                env["TMPDIR"] = tmp
                try:
                    run = subprocess.run(
                        [
                            sys.executable,
                            "-m",
                            "pytest",
                            "-qs",
                            "--tb=short",
                            "--disable-warnings",
                            "-p",
                            "no:cov",
                            "-o",
                            "tmp_path_retention_policy=none",
                            f"{SCRIPT}::test_loop_attribution[{mode}]",
                        ],
                        cwd=ROOT,
                        env=env,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT,
                        timeout=120,
                    )
                    raw = run.stdout
                    row["exit"] = run.returncode
                except subprocess.TimeoutExpired as exc:
                    raw = exc.stdout or b""
                    row.update(exit=124, timeout=True)
            row["elapsed_s"] = round(monotonic() - started, 3)
            (base / (label + ".log")).write_bytes(raw)
            row["log_sha256"] = hashlib.sha256(raw).hexdigest()
            try:
                row["result"] = read_trace(raw.decode(errors="replace"), mode, args.sections)
                row["complete"] = True
            except (TypeError, KeyError, ValueError) as exc:
                row["error"] = type(exc).__name__
            report["runs"].append(row)
            path = base / "summary.tmp"
            path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            path.replace(base / "summary.json")
            print(label, "OK" if row["complete"] and row["exit"] == 0 else "FAILED", flush=True)
    return int(any(not row["complete"] or row["exit"] for row in report["runs"]))


if __name__ == "__main__":
    sys.exit(main())
