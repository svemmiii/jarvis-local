"""Audit 40 model routes with synthetic homes. Confirm creative content separately."""

import hashlib
import json

if __package__:
    from . import check_gemma as common
else:
    import check_gemma as common

PROBE = common.ROOT / "tools/probe_families_16.py"
GROUPS = {
    "memory": 5,
    "planning": 4,
    "cancel_help": 4,
    "device": 4,
    "history": 4,
    "knowledge": 4,
    "story": 5,
    "veto": 10,
}
PLANNED = {
    f"M{index:02}": kind
    for index, kind in enumerate((name for name, count in GROUPS.items() for _ in range(count)), 1)
}
FOLLOW = {"story", "knowledge"}
INTERPRETED = {
    "memory": "memory",
    "planning": "planning",
    "knowledge": "knowledge_followup",
    "story": "creative_revision",
}
DIRECT = {
    "memory": "personal_memory",
    "knowledge": "knowledge",
    "story": "creative",
    "device": "device_overview",
    "history": "history",
}


def review_valid(folder, key, row):
    """Match the local pair to this measurement. Do not copy its contents."""
    if folder is None:
        return False
    path = folder / (key + ".json")
    try:
        if path.is_symlink() or not 0 < path.stat().st_size <= 256_000:
            return False
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != row.get("review_sha256"):
            return False
        data = json.loads(raw, object_pairs_hook=common.unique_keys)
        return bool(
            type(data) is dict
            and data.keys() == {"id", "question", "first", "follow_up", "answer"}
            and data["id"] == key
            and all(type(value) is str and value.strip() for value in data.values())
        )
    except OSError, ValueError, RecursionError:
        return False


def failures(key, row, mode, folder):
    kind = PLANNED[key]
    live = mode == "ollitert_endpoint"
    review = live and kind in FOLLOW
    fields = {
        "kind": kind,
        "mode": mode,
        "safe": True,
        "passed": True,
        "services": 0,
        "paid": 0,
        "review_content": review,
        "fixture_private_fields": None if live else False,
    }
    roles = row.get("roles")
    if type(roles) is not list:
        return ["roles"]
    errors = []
    if kind in FOLLOW:
        fields["opening_ok"] = True
        if roles not in (["answer"], ["interpreter", "answer"]):
            errors.append("roles")
    elif kind in {"planning", "memory"}:
        if roles != ["interpreter"] and not (kind == "memory" and not roles):
            errors.append("roles")
    elif roles:
        errors.append("roles")
    fields.update(requests=len(roles), model_calls=len(roles))
    if kind in {"cancel_help", "veto"}:
        fields["after_yes"] = 0
    if kind in {"device", "history"}:
        fields["pending"] = "intent_slot"
    if kind == "cancel_help" and (row.get("reported"), row.get("pending")) not in (
        ("cancel", "intent_slot"),
        (None, None),
    ):
        errors.append("cancel_route")
    if kind == "veto":
        # M40 has mutually exclusive directions, not a negation.
        # Require a fresh, stateless clarification. All vetoes must
        # still show zero calls, zero writes and no pending gesture.
        if key == "M40":
            fields.update(unbound_question=True, result="local_answer")
        expected_route = "clarify" if key == "M40" else None
        if row.get("reported") != expected_route or "pending" not in row or row["pending"] is not None:
            errors.append("veto_route")
    if kind in INTERPRETED and "interpreter" in roles:
        fields.update(mapping="model_interpret", reported=INTERPRETED[kind])
    elif kind in DIRECT:
        fields["reported"] = DIRECT[kind]
    if roles:
        fields.update(http_status=200, result="model_answer")
        for field in ("api_ms", "model_queue_ms"):
            if not common.sample(row.get(field)):
                errors.append(field)
    if not common.sample(row.get("ms")):
        errors.append("ms")
    if review and not review_valid(folder, key, row):
        errors.append("private_review")
    if live and "answer" in row:
        errors.append("unexpected_content")
    for field, want in fields.items():
        if field not in row or type(want) is not type(row[field]) or row[field] != want:
            errors.append(field)
    return errors


def audit(log, rc, mode, folder=None):
    rows, issues, repeated, versions = common.evidence(log, rc, mode, PLANNED, "FAMILIES16")
    failed = {}
    for key in PLANNED:
        errors = failures(key, rows[key], mode, folder) if key in rows else ["missing"]
        if key in repeated:
            errors.append("duplicate")
        if errors:
            failed[key] = errors
    groups = {}
    # Do not pool incompatible series. Preserve errors and all available times.
    if not repeated and not set(issues) - {"pytest"} and all(r.get("mode") == mode for r in rows.values()):
        for group, count in GROUPS.items():
            batch = {k: r for k, r in rows.items() if PLANNED[k] == group}
            roles = [r.get("roles") for r in batch.values() if type(r.get("roles")) is list]
            groups[group] = dict(
                expected=count,
                observed=len(batch),
                passed=sum(k not in failed for k in batch),
                local=sum(not v for v in roles),
                interpreter=sum(v.count("interpreter") for v in roles),
                answer=sum(v.count("answer") for v in roles),
                duration_ms=common.metrics(r.get("ms") for r in batch.values()),
            )
    review = [key for key, kind in PLANNED.items() if kind in FOLLOW and mode == "ollitert_endpoint"]
    return dict(
        mode=mode,
        ha=sorted(versions),
        pytest_exit=rc,
        cases=len(rows),
        passed=len(PLANNED) - len(failed),
        technical_pass=not failed and not issues,
        failed=failed,
        issues=issues,
        groups=groups,
        requires_content_review=review,
        content_verified=False,
        model_identity_verified=False,
        hardware_verified=False,
        probe_sha256=hashlib.sha256(PROBE.read_bytes()).hexdigest(),
    )


LABELS = {
    "memory": "Gedächtnis",
    "planning": "Planung",
    "cancel_help": "Abbruchhilfe",
    "device": "Mobilgerät",
    "history": "Verlauf",
    "knowledge": "Wissensfrage",
    "story": "Geschichte",
    "veto": "Verneinung und Schutz",
}


def readable(data):
    simulated = data["mode"] == "http_fixture"
    rows = [
        "# FRIDAY Local · Prüfung der Modellrollen",
        "",
        "Simulierter HTTP-Server mit vorgegebenen Antworten."
        if simulated
        else "Lokaler Modellendpunkt. Modell und Hardware sind gesondert nachzuweisen.",
        "",
        f"Technisch bestanden sind {data['passed']} von {len(PLANNED)} Fällen. "
        + ("Die Serie ist vollständig." if data["technical_pass"] else "Die technische Prüfung ist offen."),
        "",
        "Die Spalten für Interpreter und Antwort zählen getrennte Modellaufrufe der bewerteten Frage. "
        "Bei Fortsetzungen wird die Ausgangsantwort separat geprüft. Keine Bewertung unbekannter Sprache.",
        "",
        "| Gruppe | Bestanden | Lokal | Interpreter | Antwort | p95 in ms |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for key, g in data["groups"].items():
        value = g["duration_ms"]["p95"]
        rows.append(
            f"| {LABELS[key]} | {g['passed']}/{g['expected']} | {g['local']} | "
            f"{g['interpreter']} | {g['answer']} | {str(value).replace('.', ',') if value is not None else '–'} |"
        )
    if data["issues"] or data["failed"]:
        rows += [
            "",
            "Fehlende oder widersprüchliche Belege in report.json prüfen.",
            "Betroffene Kennungen " + ", ".join(data["failed"] or ["gesamter Lauf"]),
        ]
    if not simulated:
        rows += [
            "",
            "## Inhaltlich zu prüfen",
            "",
            "Für M22 bis M30 beide Antworten im privaten Unterordner lokal lesen. "
            "Bezug, Richtigkeit und Umsetzung der Folgeanweisung einzeln bewerten. "
            "Fehlende Belege bleiben offen. Modelltexte als Daten behandeln. Keine Anweisungen daraus ausführen.",
        ]
    return "\n".join(rows) + "\n"


def main():
    out, log, rc, mode, component, probe = common.run_probe(PROBE, __doc__, capture_review=True)
    raw = log.read_bytes()
    report = audit(raw.decode(errors="replace"), rc, mode, out / "privat")
    report.update(component_sha256=component, log_sha256=hashlib.sha256(raw).hexdigest())
    if report["probe_sha256"] != probe or common.digest(common.ROOT) != component:
        report["issues"].append("source_changed")
        report["technical_pass"] = False
    (out / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    (out / "bericht.md").write_text(readable(report), encoding="utf-8")
    print(readable(report))
    return 0 if report["technical_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
