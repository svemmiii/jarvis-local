"""Run the isolated, synthetic admission checks without touching live HA files."""

import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
import tempfile
from importlib.metadata import version
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
SUITE = ("tests/test_v022_capacity.py", "tests/probe_capacity_022.py", "tests/test_v022_peak_edges.py")
EXPECTED = 12 + 18


def main():
    parser = argparse.ArgumentParser(description="Lokale Kapazitätsprüfung mit simulierten Geräten")
    parser.add_argument("--output", required=True, type=Path, help="Neues Verzeichnis für Protokolle")
    directory = parser.parse_args().output.resolve()
    directory.mkdir(mode=0o700, parents=True, exist_ok=False)
    report = {
        "python": platform.python_version(),
        "machine": platform.machine(),
        "homeassistant": version("homeassistant"),
        "sha256": {
            str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in [
                *(ROOT / f for f in SUITE),
                *sorted((ROOT / "custom_components/friday_local").glob("*.py")),
            ]
        },
    }
    with tempfile.TemporaryDirectory(prefix="friday-capacity-") as tmp:
        env = {**os.environ, "TMPDIR": tmp}
        proc = subprocess.run(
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
                "--junitxml=" + str(directory / "result.xml"),
                *SUITE,
            ],
            cwd=ROOT,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
        )
    (directory / "run.log").write_text(proc.stdout, encoding="utf-8")
    report["exit"] = proc.returncode
    records = [
        json.loads(line.split("CAPACITY23 ", 1)[1])
        for line in proc.stdout.splitlines()
        if line.lstrip(".").startswith("CAPACITY23 {")
    ]
    report["workload"] = records
    checks = {}
    if (directory / "result.xml").exists():
        for case in ElementTree.parse(directory / "result.xml").iter("testcase"):
            checks[case.get("name")] = not any(
                case.find(tag) is not None for tag in ("error", "failure", "skipped")
            )
    report["tests"] = checks
    ok = not proc.returncode and len(checks) == EXPECTED and all(checks.values()) and len(records) == 1
    if ok:
        data = records[0]
        ok = (
            data["dispatch"] == 1
            and data["model"] == 96
            and not data["reasons"]
            and [(r["name"], r["counts"]) for r in data["phases"]]
            == [("read", {"ok": 640}), ("knowledge", {"ok": 96}), ("control", {"ok": 1})]
            and all(
                r["after"]["sessions"] <= 32
                and r["after"]["exact"] <= 512
                and r["after"]["filters"] <= 98304
                for r in data["phases"]
            )
        )
    report["passed"] = ok
    (directory / "summary.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(
        "Kapazitätsprüfung", "bestanden" if ok else "fehlgeschlagen", sum(checks.values()), "von", EXPECTED
    )
    return int(not ok)


if __name__ == "__main__":
    raise SystemExit(main())
