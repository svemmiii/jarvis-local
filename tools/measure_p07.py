"""Reproducible, sequential P07 measurements in temporary HA homes, including Raspberry Pi."""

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
REGULAR = "tests/test_responsiveness.py"
EXTENDED = "tests/probe_p07_022.py"
PROFILES = {
    "regular": (REGULAR, {}),
    "short-off": (EXTENDED, {}),
    "short-on": (EXTENDED, {"P07_MODE": "on"}),
    "short-aa": (EXTENDED, {"P07_MODE": "aa"}),
    "sustained": (EXTENDED, {"P07_LONG": "1", "P07_SUSTAINED": "1"}),
    "peak": (EXTENDED, {"P07_LONG": "1"}),
}
for key, extra in (
    ("control", {"P07_MODE": "aa"}),
    ("diagnostic", {"P07_MODE": "on"}),
    ("split", {"P07_SPLIT": "1"}),
):
    PROFILES[key] = (EXTENDED, {**PROFILES["sustained"][1], **extra})


def series(plan):
    if plan == "regular":
        return ["regular"] * 3
    if plan == "short":
        return ["short-off", "short-on", "short-aa"] * 3
    if plan == "peak":
        return ["peak"]
    return (
        ["regular", "control", "sustained", "diagnostic", "split"]
        + ["regular", "split", "diagnostic", "sustained", "control"]
        + ["regular", "diagnostic", "control", "split", "sustained"]
    )


def extract(output, regular):
    phases, results = [], []
    for line in output.splitlines():
        line = line.lstrip(".")
        if line.startswith("PHASE12 {"):
            phases.append(json.loads(line.removeprefix("PHASE12 ")))
        elif line.startswith("P07EXT {"):
            results.append(json.loads(line.removeprefix("P07EXT ")))
        elif regular and line.startswith('{"core":') and '"p07":' in line:
            results.append(json.loads(line))
    return phases, results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", choices=("regular", "short", "reference", "peak"), default="reference")
    parser.add_argument(
        "--output", type=Path, required=True, help="New directory for private logs and summary"
    )
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(mode=0o700, parents=True, exist_ok=False)
    sources = sorted(
        p
        for p in (ROOT / "custom_components" / "friday_local").rglob("*")
        if p.is_file() and "__pycache__" not in p.parts and p.suffix not in (".pyc", ".pyo")
    )
    digest = hashlib.sha256()
    for path in sources:
        digest.update(
            path.relative_to(ROOT).as_posix().encode() + b"\0" + hashlib.sha256(path.read_bytes()).digest()
        )
    report = {
        "ha": version("homeassistant"),
        "python": platform.python_version(),
        "machine": platform.machine(),
        "system": platform.system(),
        "plan": args.plan,
        "limit_ms": 50,
        "source_sha256": digest.hexdigest(),
        "test_sha256": {
            f: hashlib.sha256((ROOT / f).read_bytes()).hexdigest()
            for f in (REGULAR, EXTENDED, "tests/p07_timing.py", "tests/p07_server.py")
        },
        "runs": [],
    }
    for i, label in enumerate(series(args.plan), 1):
        script, flags = PROFILES[label]
        env = {k: v for k, v in os.environ.items() if not k.startswith(("P07_", "FRIDAY_LATENCY_"))}
        env.update(flags)
        name = f"{i:02}-{label}"
        started = monotonic()
        entry = {"label": name, "utc": datetime.now(UTC).isoformat()}
        with tempfile.TemporaryDirectory(prefix="friday-p07-") as tmp:
            env["TMPDIR"] = tmp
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
                    script,
                ],
                cwd=ROOT,
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                errors="replace",
            )
        (output / (name + ".log")).write_text(run.stdout)
        phases, results = extract(run.stdout, label == "regular")
        valid = len(results) == 1 and (label == "regular" or len(phases) == 4)
        entry.update(
            elapsed_s=round(monotonic() - started, 3),
            exit=run.returncode,
            complete=valid,
            phases=phases,
            results=results,
        )
        report["runs"].append(entry)
        temp = output / "summary.tmp"
        temp.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
        temp.replace(output / "summary.json")
        print(name, "OK" if valid and not run.returncode else "FAILED", flush=True)
    return int(any(r["exit"] or not r["complete"] for r in report["runs"]))


if __name__ == "__main__":
    sys.exit(main())
