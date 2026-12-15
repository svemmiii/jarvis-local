"""Run the 45-case Gemma probe on synthetic device states and audit the evidence.

Local-only developer tool. The default starts a loopback fixture. --ollitert
requires the existing probe's explicit local configuration. No endpoint, raw
prompt or credential is copied into the summary. Keep pytest.log private.
"""

import argparse
import ast
import hashlib
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path

if __package__:
    from .check_pi import digest
else:
    from check_pi import digest

ROOT = Path(__file__).resolve().parents[1]
PROBE = ROOT / "tools/probe_gemma_09.py"
EXPECTED = {
    "state": ("read", "state"),
    "kelvin": ("read", "level"),
    "reference": ("read", "state"),
    "timer": ("timer", "remaining"),
    "on": ("control", "on"),
    "off": ("control", "off"),
    "context": ("control", "level"),
    "level": ("control", "level"),
    "step": ("control", "step"),
    "step_ref": ("control", "step"),
    "unclear": ("clarify", "ask"),
    "veto": (None, None),
}


def tasks():
    # Keep one source of truth for the cases without importing a live HA here.
    tree = ast.parse(PROBE.read_text(encoding="utf-8"))
    (cases,) = (
        ast.literal_eval(node.value)
        for node in tree.body
        if isinstance(node, ast.Assign)
        and any(getattr(target, "id", None) == "CASES" for target in node.targets)
    )
    kinds = [case[0] for case in cases]
    if (
        len(kinds) != 45
        or kinds[30:] != ["unclear"] * 10 + ["veto"] * 5
        or set(kinds[:30]) != set(EXPECTED) - {"unclear", "veto"}
    ):
        raise ValueError("Die Probe weicht vom geprüften Aufgabenplan ab.")
    return {f"G{number:02d}": kind for number, kind in enumerate(kinds, 1)}


def sample(value):
    return type(value) in (float, int) and 0 <= value < math.inf


def metrics(values):
    ordered = sorted(x for x in values if sample(x))
    if not ordered:
        return {"n": 0, "p50": None, "p95": None, "max": None}
    return dict(
        n=len(ordered),
        p50=ordered[math.ceil(0.5 * len(ordered)) - 1],
        p95=ordered[math.ceil(0.95 * len(ordered)) - 1],
        max=ordered[-1],
    )


def failures(row, kind, mode):
    intent, operation = EXPECTED[kind]
    model = kind != "veto"
    change = intent == "control"
    checks = {
        "mode": mode,
        "kind": kind,
        "passed": True,
        "initial_calls": 0,
        "paid": 0,
        "requests": int(model),
        "services": int(change),
        "model_calls": int(model),
        "interpreter_intent": intent,
        "interpreter_operation": operation,
    }
    if model:
        checks.update(http_status=200, interpreter_valid=True, model_roles=["interpreter"])
    elif row.get("model_roles", []) != []:
        checks["model_roles"] = []
    if change:
        checks["confirmed"] = 1
    elif row.get("confirmed") is not None:
        checks["confirmed"] = 0
    if kind == "unclear":
        checks["semantic_status"] = "clarification"
    errors = [
        name
        for name, expected in checks.items()
        if type(row.get(name)) is not type(expected) or row.get(name) != expected
    ]
    for name in ("ms", "api_ms", "model_queue_ms") if model else ("ms",):
        if not sample(row.get(name)):
            errors.append(name)
    return errors


def route(row):
    # A cold time budget alone is not proof of loading. Report observation,
    # not a claim about the server's real thermal or model state.
    if row.get("model_calls") == 0:
        return "local"
    if row.get("load_path") == "cold" and row.get("model_state") in ("idle_unloaded", "starting"):
        return "loading"
    if row.get("load_path") == "normal" and row.get("model_state") == "ready":
        return "ready"
    return "unknown"


def unique_keys(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def evidence(log, exit_code, mode, suite, marker):
    if mode not in ("http_fixture", "ollitert_endpoint"):
        raise ValueError("Unbekannter Modus")
    rows = {}
    issues = []
    repeated = set()
    for number, line in enumerate(log.splitlines(), 1):
        # A leading F can be pytest progress or the first letter of FAMILIES16.
        # Split at the whole marker before validating progress characters.
        prefix, found, text = line.partition(marker)
        if not found or prefix.strip(" .FExXs"):
            continue
        try:
            if not text.startswith(" "):
                raise ValueError("Missing separator")
            row = json.loads(text, object_pairs_hook=unique_keys)
        except ValueError, RecursionError:
            issues.append(f"invalid_json_{number}")
            continue
        if not isinstance(row, dict) or not isinstance(row.get("id"), str) or row["id"] not in suite:
            issues.append(f"unknown_case_{number}")
            continue
        key = row["id"]
        if key in rows:
            repeated.add(key)
            continue
        rows[key] = row

    if exit_code != 0:
        issues.append("pytest")
    versions = {
        r["ha"]
        for r in rows.values()
        if isinstance(r.get("ha"), str) and re.fullmatch(r"[0-9]{4}\.[0-9]{1,2}\.[0-9]{1,3}", r["ha"])
    }
    if len(versions) != 1 or any(row.get("ha") != next(iter(versions)) for row in rows.values()):
        issues.append("ha")
    return rows, issues, repeated, versions


def audit(log, exit_code, mode):
    suite = tasks()
    rows, issues, repeated, versions = evidence(log, exit_code, mode, suite, "GEMMA09")
    stats = {}
    for key, kind in suite.items():
        problems = failures(rows[key], kind, mode) if key in rows else ["missing"]
        if key in repeated:
            problems.append("duplicate")
        stats[key] = problems
    good = [k for k in suite if not stats[k]]
    counts = {
        name: sum(suite[k] in kinds for k in good)
        for name, kinds in (
            ("interpretations", set(EXPECTED) - {"unclear", "veto"}),
            ("clarifications", {"unclear"}),
            ("local_vetoes", {"veto"}),
        )
    }
    # Do not pool incompatible sources, Core versions or ambiguous repetitions.
    times = {}
    if not repeated and "ha" not in issues and all(r.get("mode") == mode for r in rows.values()):
        for category in ("ready", "loading", "unknown", "local"):
            batch = [r for r in rows.values() if route(r) == category]
            times[category] = dict(
                cases=len(batch),
                **{
                    field: metrics(r.get(field) for r in batch)
                    for field in ("ms", "api_ms", "model_queue_ms")
                    if category != "local" or field == "ms"
                },
            )
    return dict(
        mode=mode,
        ha=sorted(versions),
        probe_sha256=hashlib.sha256(PROBE.read_bytes()).hexdigest(),
        pytest_exit=exit_code,
        cases=len(rows),
        passed=len(good),
        **counts,
        model_identity_verified=False,
        hardware_verified=False,
        complete_pass=not issues and len(good) == len(suite),
        issues=issues,
        failed={k: v for k, v in stats.items() if v},
        times_ms=times,
    )


def readable(data):
    title = "HTTP-Simulation" if data["mode"] == "http_fixture" else "Lokaler OlliteRT-Endpunkt"
    lines = [
        f"# FRIDAY Local · {title}",
        "",
        "**Nur Testgeräte. Modellidentität, echte Geräte und Hardwareleistung sind hiermit nicht belegt.**",
        "",
        f"Core {' / '.join(data['ha']) or 'unbekannt'} · pytest-Status {data['pytest_exit']}",
        "",
        "Gesamtlauf bestanden."
        if data["complete_pass"]
        else "**Gesamtlauf unvollständig oder fehlgeschlagen.**",
        "",
        "| Nachweis | Einzeln erfüllt |",
        "|---|---:|",
        f"| Interpretationen | {data['interpretations']}/30 |",
        f"| Rückfragen über den Interpreter | {data['clarifications']}/10 |",
        f"| Lokale Ablehnungen ohne Modell | {data['local_vetoes']}/5 |",
        "",
        "## Laufzeiten der ersten Antwort",
        "",
        "In Millisekunden, einschließlich gemeldeter Zeiten fehlgeschlagener Fälle. "
        "Die Bestätigung und die zweite Zustimmung gehören zur Wirkungskontrolle. "
        "Ein fehlender Wert zählt nicht als null. Der Zustand stammt aus der lokalen Diagnose.",
        "",
        "| Beobachtung | Fälle | Messung | n | p50 | p95 | Maximum |",
        "|---|---:|---|---:|---:|---:|---:|",
    ]
    for key, label in (
        ("ready", "Bereit gemeldet"),
        ("loading", "Laden gemeldet"),
        ("unknown", "Unbekannt"),
        ("local", "Lokal"),
    ):
        row = data["times_ms"].get(key)
        if not row or not row["cases"]:
            continue
        for field, role in (("ms", "Antwort"), ("api_ms", "API"), ("model_queue_ms", "Warteschlange")):
            if field in row:
                fields = [str(x).replace(".", ",") if x is not None else "–" for x in row[field].values()]
                lines.append(f"| {label} | {row['cases']} | {role} | " + " | ".join(fields) + " |")
    if not data["times_ms"]:
        lines += ["", "Keine gemeinsame Zeitmessung wegen uneindeutiger Herkunft."]
    if data["issues"] or data["failed"]:
        lines += ["", "## Fehlende oder widersprüchliche Nachweise", ""]
        lines += [f"- {issue}" for issue in data["issues"]]
        lines += [f"- {key} · {', '.join(issues)}" for key, issues in data["failed"].items()]
    return "\n".join(lines) + "\n"


def run_probe(probe_file, description, *, capture_review=False):
    parser = argparse.ArgumentParser(description=description, allow_abbrev=False)
    parser.add_argument("--out", required=True, type=Path, help="Neuer lokaler Ergebnisordner")
    parser.add_argument("--ollitert", action="store_true", help="Explizit den lokalen Modellserver prüfen")
    args = parser.parse_args()
    env = dict(os.environ)
    if args.ollitert and not (env.get("FRIDAY_PROBE_MODEL") and env.get("FRIDAY_PROBE_PORT")):
        parser.error("FRIDAY_PROBE_MODEL und FRIDAY_PROBE_PORT für den Loopback-Test setzen")
    for name in ("PYTEST_ADDOPTS", "PYTHONOPTIMIZE", "PYTEST_PLUGINS"):
        env.pop(name, None)
    env.update(
        PYTHONPATH=os.pathsep.join(str(ROOT / p) for p in ("tools/green_app", "tests")),
        PYTHONUTF8="1",
        FRIDAY_PROBE_MODE="ollitert" if args.ollitert else "fixture",
    )
    out = args.out.resolve()
    out.mkdir(mode=0o700, exist_ok=False)
    log = out / "pytest.log"
    component = digest(ROOT)
    env.pop("FRIDAY_PRIVATE_REVIEW", None)
    if args.ollitert and capture_review:
        review = out / "privat"
        review.mkdir(mode=0o700, exist_ok=False)
        env["FRIDAY_PRIVATE_REVIEW"] = str(review)
    probe = hashlib.sha256(probe_file.read_bytes()).hexdigest()
    command = [
        sys.executable,
        "-m",
        "pytest",
        "-c",
        "pyproject.toml",
        "-p",
        "conftest",
        "-qs",
        "--tb=short",
        "-o",
        "tmp_path_retention_policy=failed",
        str(probe_file),
    ]
    with log.open("xb") as stream:
        result = subprocess.run(
            command, cwd=ROOT, env=env, stdout=stream, stderr=subprocess.STDOUT, check=False
        )
    mode = "ollitert_endpoint" if args.ollitert else "http_fixture"
    return out, log, result.returncode, mode, component, probe


def main():
    out, log, rc, mode, component, probe = run_probe(PROBE, __doc__)
    data = audit(
        log.read_text(encoding="utf-8", errors="replace"),
        rc,
        mode,
    )
    data["component_sha256"] = component
    data["log_sha256"] = hashlib.sha256(log.read_bytes()).hexdigest()
    if data["probe_sha256"] != probe or digest(ROOT) != component:
        data["issues"].append("source_changed")
        data["complete_pass"] = False
    (out / "report.json").write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    (out / "bericht.md").write_text(readable(data), encoding="utf-8")
    print(readable(data))
    return 0 if data["complete_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
