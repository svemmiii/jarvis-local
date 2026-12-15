"""Audit 16 German counterquestions via simulated HTTP or an explicit local OlliteRT endpoint."""

import hashlib
import json

if __package__:
    from . import check_gemma as common
else:
    import check_gemma as common

PROBE = common.ROOT / "tools/probe_read_20.py"
SUITE = {
    "L01": ("state", "on"),
    "L02": ("state", "off"),
    "L03": ("state", "off"),
    "L04": ("brightness", "on"),
    "L05": ("brightness", "on"),
    "L06": ("brightness", "on"),
    "L07": ("kelvin", "on"),
    "L08": ("kelvin", "on"),
    "L09": ("kelvin", "rgb"),
    "L10": ("local_state", "off"),
    "L11": ("local_brightness", "on"),
    "L12": ("local_kelvin", "on"),
    "L13": ("local_pair", "on"),
    "L14": ("local_pair", "rgb"),
    "L15": ("local_ask", "on"),
    "L16": ("local_cancel", "on"),
}


def audit(log, rc, mode):
    rows, issues, repeated, versions = common.evidence(log, rc, mode, SUITE, "READDIALOG20")
    failed = {}
    latency = {"local": [], "interpreter": []}
    for key, (kind, display) in SUITE.items():
        if key not in rows or key in repeated:
            failed[key] = ["duplicate" if key in repeated else "missing"]
            continue
        row = rows[key]
        model = not kind.startswith("local_")
        expected = dict(
            mode=mode,
            kind=kind,
            display=display,
            passed=True,
            live_match=True,
            initial_models=0,
            initial_calls=0,
            services=0,
            paid=0,
            requests=int(model),
            model_calls=int(model),
        )
        if model:
            expected.update(
                http_status=200,
                interpreter_valid=True,
                interpreter_intent="read",
                model_roles=["interpreter"],
                interpreter_operation="state" if kind == "state" else "level",
            )
        elif row.get("model_roles", []) != []:
            expected["model_roles"] = []
        errors = [k for k, v in expected.items() if type(row.get(k)) is not type(v) or row[k] != v]
        if not common.sample(row.get("ms")):
            errors.append("ms")
        if model and not common.sample(row.get("api_ms")):
            errors.append("api_ms")
        if not model and any(
            row.get(k) is not None
            for k in ("interpreter_intent", "interpreter_operation", "interpreter_valid", "http_status")
        ):
            errors.append("unexpected_model_trace")
        if row.get("error") or row.get("interpreter_error"):
            errors.append("runtime_error")
        if errors:
            failed[key] = errors
        else:
            latency["interpreter" if model else "local"].append(row["ms"])
    return dict(
        mode=mode,
        ha=sorted(versions),
        issues=issues,
        failed=failed,
        complete_pass=not failed and not issues,
        verified=len(SUITE) - len(failed),
        times_ms={} if issues else {k: common.metrics(v) for k, v in latency.items()},
    )


def main():
    out, log, rc, mode, component, probe = common.run_probe(PROBE, __doc__)
    data = audit(log.read_text(encoding="utf-8", errors="replace"), rc, mode)
    data.update(
        component_sha256=component,
        probe_sha256=probe,
        log_sha256=hashlib.sha256(log.read_bytes()).hexdigest(),
    )
    if common.digest(common.ROOT) != component or hashlib.sha256(PROBE.read_bytes()).hexdigest() != probe:
        data["issues"].append("source_changed")
        data["complete_pass"] = False
    (out / "report.json").write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    label = "HTTP-Simulation" if mode == "http_fixture" else "Lokaler OlliteRT-Endpunkt"
    result = "bestanden" if data["complete_pass"] else "offen"
    lines = [
        f"# FRIDAY Local · Rückfragen zur Leuchte · {label}",
        "",
        f"Gesamtprüfung {result}. {data['verified']} von {len(SUITE)} Einzelprüfungen mit passendem Nachweis.",
        "",
        "Diese bekannten Dialoge mit synthetischen Testgeräten sind keine unabhängige Sprachprüfung. Die Modellidentität wird separat belegt.",
        "",
    ]
    if data["issues"] or data["failed"]:
        lines += ["## Fehlende oder widersprüchliche Nachweise", ""]
        lines += [f"- {issue}" for issue in data["issues"]]
        lines += [f"- {key} · {', '.join(entries)}" for key, entries in data["failed"].items()]
    text = "\n".join(lines) + "\n"
    (out / "bericht.md").write_text(text, encoding="utf-8")
    print(text)
    return 0 if data["complete_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
