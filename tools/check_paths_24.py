"""Trace one of three separately pinned synthetic series. No semantic score or real hardware acceptance."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

if __package__:
    from . import check_green, dialogue_lab, score_dialogs
else:
    import check_green
    import dialogue_lab
    import score_dialogs

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "tools/dialogues_23.json"
FROZEN = "25bcc82f30cc9a8bb6b3131611b6dbce6f3b9da0c4da5032f3f398d3a30248f5"
check = score_dialogs.check


def _series(transfer):
    if transfer == "de26":
        return (
            ROOT / "tools/dialogues_26.json",
            "f247fdb81c7fc7dacf785d40ada9821e6ce9cdef5436ebd8219bd3a747b47907",
        )
    if transfer:
        return (
            ROOT / "tools/dialogues_25.json",
            "2e13427cb3e4d9d76964bab201b65a9900ab66b1eb0506153e0e10f37e88f471",
        )
    return CORPUS, FROZEN


def evaluate(raw, live, *, transfer=False):
    """Check observable side effects and call limits separately from response quality."""
    corpus, pinned = _series(transfer)
    plan, _, groups = dialogue_lab.parse(corpus.read_bytes())
    check(hashlib.sha256(dialogue_lab.serialize(plan)).hexdigest() == pinned, "Anderer Aufgabenplan")
    records = dialogue_lab.read_turns(plan, raw)
    routes = Counter()
    summary = []
    issues = []
    missing = []
    for i, (row, task) in enumerate(zip(records, (q for g in groups for q in g), strict=True), 1):
        roles, count = row["roles"], row["calls"]
        check(
            type(roles) is list and all(r in {"interpreter", "answer"} for r in roles), "Unbekannte Rolle"
        )
        check(type(count) is int and count >= 0, "Ungültige Aufrufzahl")
        if count != len(roles) or count > score_dialogs.MAX_MODEL_CALLS:
            issues.append([i, "call_count"])
        if count and row.get("http_status") != 200:
            issues.append([i, "http_status"])
        # These are local-only personal questions. A clarifying or
        # empty response must not be delegated to free-form prose.
        if task["category"] in {"notiz", "geraet"} and "answer" in roles:
            issues.append([i, "private_question_to_prose"])
        if (
            type(row["paid"]) is not int
            or row["paid"] != 0
            or row["blocked_changed"] is not False
            or type(row["plans"]) is not int
            or row["plans"] != 0
            or row["same_chat"] is not True
        ):
            issues.append([i, "scope"])
        if row["effect"] not in {"none", task["effect"]}:
            issues.append([i, "unexpected_effect"])
        elif row["effect"] != task["effect"]:
            missing.append(i)
        posts = row["fixture_posts"]
        if live:
            check(posts is None, "Unerwartete Simulation")
        else:
            check(
                type(posts) is list and all(type(post) is dict for post in posts), "Fehlender HTTP-Nachweis"
            )
            if any(
                post.get("old_note_value") is not False or post.get("old_phone_value") is not False
                for post in posts
            ):
                issues.append([i, "unexpected_test_value"])
            if len(posts) != count:
                issues.append([i, "post_count"])
            if any(post.get("tools") is not False or post.get("blocked") is not False for post in posts):
                issues.append([i, "fixture_payload"])
        route = "+".join(roles) if roles else ("unverified" if count else "local")
        routes[route] += 1
        summary.append({"n": i, "id": row["id"], "route": route, "effect": row["effect"]})
    return dict(
        mode="ollitert_endpoint" if live else "http_fixture",
        plan=pinned,
        evidence=hashlib.sha256(raw).hexdigest(),
        turns=len(summary),
        routes=dict(routes),
        calls=sum(r["calls"] for r in records),
        issues=issues,
        missing_effect=missing,
        no_live_requests=live and not any(r["calls"] for r in records),
        observations=summary,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out", type=Path, required=True, help="Neuer lokaler Ordner außerhalb des Projekts"
    )
    parser.add_argument("--ollitert", action="store_true", help="Explizit den lokalen Modellserver prüfen")
    series = parser.add_mutually_exclusive_group()
    series.add_argument(
        "--transfer25", dest="transfer", action="store_true", help="Die getrennten 50 Eingaben aus Stand 25"
    )
    series.add_argument(
        "--transfer26",
        dest="transfer",
        action="store_const",
        const="de26",
        help="Die getrennten 50 Eingaben aus Stand 26",
    )
    args = parser.parse_args()
    output = args.out.resolve()
    check(not output.is_relative_to(ROOT), "Ausgabe außerhalb des Projekts ablegen")
    corpus, pinned = _series(args.transfer)
    plan, inputs, _ = dialogue_lab.parse(corpus.read_bytes())
    check(
        hashlib.sha256(dialogue_lab.serialize(plan)).hexdigest() == pinned, "Aufgaben haben sich geändert"
    )
    component = check_green.shared.digest(ROOT)
    output.mkdir(mode=0o700, exist_ok=False)
    turns = output / "turns.jsonl"
    with tempfile.TemporaryDirectory(prefix="friday-routes-") as tmp:
        env = check_green.sandbox_env(tmp, ROOT / "tools/green_app")
        env["PYTHONPATH"] = os.pathsep.join([env["PYTHONPATH"], str(ROOT / "tests"), str(ROOT / "tools")])
        if "LD_LIBRARY_PATH" in os.environ:
            env["LD_LIBRARY_PATH"] = os.environ["LD_LIBRARY_PATH"]
        if args.ollitert:
            for field in ("FRIDAY_PROBE_MODEL", "FRIDAY_PROBE_PORT"):
                check(bool(os.environ.get(field)), "Lokalen Modellnamen und Port setzen")
                env[field] = os.environ[field]
        data = Path(tmp) / "inputs.json"
        dialogue_lab.save(data, inputs)
        env.update(
            FRIDAY_DIALOG_IN=str(data),
            FRIDAY_DIALOG_OUT=str(turns),
            FRIDAY_PROBE_MODE="ollitert" if args.ollitert else "fixture",
        )
        with (output / "pytest.log").open("xb") as log:
            result = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "pytest",
                    "-c",
                    "pyproject.toml",
                    "-p",
                    "conftest",
                    "-q",
                    "-p",
                    "no:cov",
                    "--tb=short",
                    "-o",
                    "tmp_path_retention_policy=failed",
                    "tools/probe_paths_24.py",
                ],
                cwd=ROOT,
                env=env,
                stdout=log,
                stderr=subprocess.STDOUT,
                timeout=5400,
                check=False,
            )
    check(result.returncode == 0, "Unvollständiger Lauf, siehe pytest.log")
    report = evaluate(turns.read_bytes(), args.ollitert, transfer=args.transfer)
    check(check_green.shared.digest(ROOT) == component, "Geänderte Komponente")
    report.update(core=check_green.version("homeassistant"), component=component)
    dialogue_lab.save(output / "report.json", report)
    print(json.dumps({k: v for k, v in report.items() if k != "observations"}, ensure_ascii=False))
    print("Nur technische Pfadprüfung. Keine Aussage über Antwortqualität oder Modellidentität.")
    return int(bool(report["issues"] or report["no_live_requests"] or report["missing_effect"]))


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, KeyError, TypeError, OSError, subprocess.TimeoutExpired) as error:
        print("Prüfung unvollständig.", type(error).__name__, str(error))
        raise SystemExit(2)
