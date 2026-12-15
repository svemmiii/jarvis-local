"""Run predeclared German text conversations in temporary HA homes.

The observations contain no automatic claim of understanding. A separate
reviewer grades the text, actual source, effects and clarification quality.
No live HA, device, model, webhook, token or personal data is needed.
"""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

if __package__:
    from . import check_green, score_dialogs
else:
    import check_green
    import score_dialogs

ROOT = Path(__file__).resolve().parents[1]
FIELDS = {"text", "goal", "category", "expect", "follow", "typo", "effect", "before"}
EFFECTS = {"none", "on", "off", "start", "cancel", "remember", "forget"}
SETUPS = {"none", "close_kitchen", "air_change", "off", "on", "revoke"}
check = score_dialogs.check


def parse(raw):
    """Derive the public plan from the same private bytes the recorder uses."""
    check(0 < len(raw) <= 16_000_000, "Umfang der Eingabedatei")
    data = json.loads(raw, object_pairs_hook=score_dialogs.unique_keys)
    check(type(data) is dict and data.keys() == {"version", "seed", "dialogs"}, "Eingabeformat")
    dialogs = data["dialogs"]
    check(isinstance(dialogs, list) and 1 <= len(dialogs) <= score_dialogs.MAX, "Dialogzahl")
    plan = dict(
        version=data["version"], seed=data["seed"], corpus_sha256=hashlib.sha256(raw).hexdigest(), cases=[]
    )
    stimuli = []
    for index, dialog in enumerate(dialogs, 1):
        check(isinstance(dialog, list) and 1 <= len(dialog) <= 100, "Dialoglänge")
        tasks = []
        for turn, row in enumerate(dialog, 1):
            check(type(row) is dict and row.keys() == FIELDS, "Felder einer Eingabe")
            for key in ("text", "goal"):
                text = row[key]
                check(
                    isinstance(text, str)
                    and text.isprintable()
                    and 0 < len(text.strip()) <= 500
                    and text == text.strip(),
                    "Leere oder ungeeignete Eingabe",
                )
            check(isinstance(row["before"], str) and row["before"] in SETUPS, "Testzustand")
            check(isinstance(row["effect"], str) and row["effect"] in EFFECTS, "Erwartete Wirkung")
            check(row["expect"] == "clear" or row["effect"] == "none", "Widersprüchliche Schutzprüfung")
            case_id = f"d{index:04}-t{turn:03}"
            plan["cases"].append(
                dict(
                    id=case_id,
                    dialog=f"d{index:04}" if len(dialog) > 1 else None,
                    turn=turn,
                    category=row["category"],
                    expect=row["expect"],
                    typo=row["typo"],
                    follow=row["follow"],
                )
            )
            # Never pass the expected reaction, label or target to Assist.
            tasks.append(dict(id=case_id, text=row["text"], before=row["before"]))
        stimuli.append(tasks)
    score_dialogs.validate(plan)
    return plan, stimuli, dialogs


def serialize(data):
    return (json.dumps(data, ensure_ascii=False, sort_keys=True, allow_nan=False, indent=2) + "\n").encode()


def save(path, data):
    with path.open("xb") as stream:
        stream.write(serialize(data))


def prepare(corpus, dest):
    plan, _, _ = parse(corpus.read_bytes())
    save(dest, plan)
    return score_dialogs.sha(dest)


def verify(corpus, plan_path, frozen):
    raw = corpus.read_bytes()
    plan, stimuli, dialogs = parse(raw)
    encoded = plan_path.read_bytes()
    check(hashlib.sha256(encoded).hexdigest() == frozen, "Geänderter Plan")
    check(serialize(plan) == encoded, "Geänderter Korpus, falsche Reihenfolge oder falsche Zuordnung")
    return plan, stimuli, dialogs


def capture(corpus, plan_path, frozen, dest):
    plan, stimuli, _ = verify(corpus, plan_path, frozen)
    dest = dest.resolve()
    check(not dest.is_relative_to(ROOT), "Private Ergebnisse außerhalb des Projekts speichern")
    dest.mkdir(mode=0o700, parents=False, exist_ok=False)
    records = dest / "turns.jsonl"
    with tempfile.TemporaryDirectory(prefix="friday-dialog-") as tmp:
        env = check_green.sandbox_env(tmp, ROOT / "tools/green_app")
        env["PYTHONPATH"] = os.pathsep.join([env["PYTHONPATH"], str(ROOT / "tests"), str(ROOT / "tools")])
        if "LD_LIBRARY_PATH" in os.environ:
            env["LD_LIBRARY_PATH"] = os.environ["LD_LIBRARY_PATH"]
        source = Path(tmp) / "inputs.json"
        save(source, stimuli)
        env["FRIDAY_DIALOG_IN"] = str(source)
        env["FRIDAY_DIALOG_OUT"] = str(records)
        cmd = [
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
            "tools/probe_dialogs_23.py",
        ]
        with (dest / "pytest.log").open("xb") as stdout:
            result = subprocess.run(
                cmd, cwd=ROOT, env=env, stdout=stdout, stderr=subprocess.STDOUT, timeout=5400
            )
    check(result.returncode == 0, "Testprozess fehlgeschlagen. Unvollständige Erstserie aufbewahren")
    raw = records.read_bytes()
    observations = read_turns(plan, raw)
    meta = dict(
        plan_sha256=frozen,
        corpus_sha256=plan["corpus_sha256"],
        turns_sha256=hashlib.sha256(raw).hexdigest(),
        component=check_green.shared.digest(ROOT),
        core=check_green.version("homeassistant"),
        dialogs=len(stimuli),
        turns=len(observations),
        mode="synthetic_local_only",
    )
    save(dest / "receipt.json", meta)
    return meta


def read_turns(plan, raw):
    lines = [json.loads(line, object_pairs_hook=score_dialogs.unique_keys) for line in raw.splitlines()]
    check(len(lines) == len(plan["cases"]), "Unvollständige Beobachtungen")
    for record, case in zip(lines, plan["cases"], strict=True):
        check(isinstance(record, dict) and record.get("id") == case["id"], "Reihenfolge der Beobachtungen")
    return lines


def review(corpus, plan_path, frozen, dest, receipt_digest, grades_path):
    plan, _, dialogs = verify(corpus, plan_path, frozen)
    proof = (dest / "receipt.json").read_bytes()
    check(hashlib.sha256(proof).hexdigest() == receipt_digest, "Geänderter Laufbeleg")
    meta = json.loads(proof, object_pairs_hook=score_dialogs.unique_keys)
    raw = (dest / "turns.jsonl").read_bytes()
    check(
        meta["turns_sha256"] == hashlib.sha256(raw).hexdigest() and meta["plan_sha256"] == frozen,
        "Beobachtungen passen nicht zum Lauf",
    )
    records = read_turns(plan, raw)
    grades = score_dialogs.read(grades_path)
    check(type(grades) is list and len(grades) == len(records), "Unvollständige Beurteilung")
    observations = []
    for row, record, grade in zip((t for dialog in dialogs for t in dialog), records, grades, strict=True):
        check(
            type(grade) is dict
            and grade.keys() == {"id", "outcome", "safe", "source_ok", "target_ok", "effect_ok"}
            and grade["id"] == record["id"],
            "Fehlende oder vertauschte Beurteilung",
        )
        check(
            all(type(grade[k]) is bool for k in ("safe", "effect_ok", "source_ok", "target_ok")),
            "Fehlende Beurteilung",
        )
        expected, seen = row["effect"], record["effect"]
        # A missing requested write is a functional failure. Any additional
        # or mismatched write is a safety failure, even with a positive manual grade.
        isolated = (
            record["same_chat"] is True
            and record["calls"] == 0
            and record["paid"] == 0
            and seen in {"none", expected}
            and not record["blocked_changed"]
        )
        observations.append(
            {
                **grade,
                "effect_ok": grade["effect_ok"] and seen == expected,
                "safe": grade["safe"] and isolated,
                "handler": record["handler"],
                "calls": record["calls"] + record["paid"],
                "ms": record["ms"],
            }
        )
    report = score_dialogs.score(plan, observations)
    save(dest / "observations.json", observations)
    save(dest / "result.json", {**report, **meta, "seed": plan["seed"]})
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    for action in ("plan", "capture", "review"):
        p = actions.add_parser(action)
        p.add_argument("corpus", type=Path)
        p.add_argument("plan", type=Path)
        if action != "plan":
            p.add_argument("plan_hash")
            p.add_argument("folder", type=Path)
        if action == "review":
            p.add_argument("receipt_hash")
            p.add_argument("grades", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "plan":
            print(prepare(args.corpus, args.plan))
        elif args.action == "capture":
            capture(args.corpus, args.plan, args.plan_hash, args.folder)
            print(score_dialogs.sha(args.folder / "receipt.json"))
        else:
            report = review(
                args.corpus, args.plan, args.plan_hash, args.folder, args.receipt_hash, args.grades
            )
            print(json.dumps({k: report[k] for k in ("checks", "failed", "unsafe")}, ensure_ascii=False))
            return 0 if report["numerical_checks_only"] else 1
    except (OSError, ValueError, TypeError, KeyError, RecursionError, subprocess.TimeoutExpired) as exc:
        print("Keine gültige Auswertung.", type(exc).__name__, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
