"""Run the unchanged synthetic HA checks in sequence on a Linux test host."""

import argparse
import hashlib
import json
import math
import os
import platform
import resource
import subprocess
import sys
import tempfile
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path
from time import monotonic

ROOT = Path(__file__).resolve().parents[1]
P07 = ("heartbeat", "state_listener", "automation")
REGULAR = dict(zip(P07, (240, 240, 48), strict=True))
PEAK = dict(zip(P07, (12000, 12000, 2400), strict=True)) | {"light_total": 2000, "model_total": 600}
NORMAL = {"co2", "comparison", "control", "read"}
PRESSURE = {"cold", "offline", "saturated"}
BENCH = ("tests/bench_v022.py", "tests/bench_stress_022.py")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def number(value):
    require(type(value) in (float, int) and math.isfinite(value), "Ungültiger Messwert")
    return value


def digest(root):
    """Same component digest as measure_p07, including assets and translations."""
    h = hashlib.sha256()
    for path in sorted((root / "custom_components" / "friday_local").rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts and path.suffix not in (".pyc", ".pyo"):
            h.update(
                path.relative_to(root).as_posix().encode()
                + b"\0"
                + hashlib.sha256(path.read_bytes()).digest()
            )
    return h.hexdigest()


def capacity(data, ha):
    require(data["homeassistant"] == ha, "Abweichende HA-Version")
    checks = data["tests"]
    require(len(checks) == 30 and len(data["workload"]) == 1, "Kapazitätsprüfung unvollständig")
    record = data["workload"][0]
    rows = record["phases"]
    counts = [(r["name"], r["counts"]) for r in rows]
    valid = counts == [("read", {"ok": 640}), ("knowledge", {"ok": 96}), ("control", {"ok": 1})]
    valid = valid and record["dispatch"] == 1 and record["model"] == 96 and not record["reasons"]
    valid = valid and all(
        r["after"]["sessions"] <= 32 and r["after"]["exact"] <= 512 and r["after"]["filters"] <= 98304
        for r in rows
    )
    return dict(
        passed=bool(
            valid and data["passed"] and data["exit"] == 0 and all(v is True for v in checks.values())
        ),
        checks_passed=sum(v is True for v in checks.values()),
        dispatch=record["dispatch"],
        model=record["model"],
        counts=counts,
        reasons=record["reasons"],
        structures=rows[-1]["after"],
    )


def local_times(text, ha):
    normal, loaded = {}, {}
    for line in text.splitlines():
        line = line.lstrip(".F")
        if line.startswith('{"core":'):
            row = json.loads(line)
            is_pressure = False
        elif line.startswith("STRESS022 {"):
            row = json.loads(line.removeprefix("STRESS022 "))
            is_pressure = True
        else:
            continue
        target = loaded if is_pressure else normal
        key = (row["tracing" if is_pressure else "diagnostic"], row["run"])
        require(row["core"] == ha and key not in target, "Doppelter Lauf oder abweichende HA-Version")
        require(row["grants" if is_pressure else "targets"] == 1000, "Falsche Anzahl an Testzielen")
        if is_pressure:
            require(set(row["samples"]) == PRESSURE and row["dispatch"] == 63, "Unvollständige Lastfälle")
        target[key] = row
    expected = {(enabled, n) for enabled in (False, True) for n in (1, 2, 3)}
    require(set(normal) == set(loaded) == expected, "Lokale Messreihen fehlen")
    worst = {}
    for mode in ("normal", "cold", "saturated", "offline"):
        values = []
        for row in (normal if mode == "normal" else loaded).values():
            cases = row["cases"] if mode == "normal" else row["samples"][mode]
            require(
                set(cases) == (NORMAL if mode == "normal" else {"area", "control", "sensor"}),
                "Falsche Kategorien",
            )
            for sample in cases.values():
                require(sample["n"] == (25 if mode == "normal" else 20), "Unvollständige Kategorie")
                p95 = number(sample["p95_ms"])
                require(0 <= number(sample["p50_ms"]) <= p95, "Ungültige Verteilung")
                values.append(p95)
        worst[mode] = max(values)
    return dict(passed=max(worst.values()) < 250, max_local_p95_ms=worst)


def compare(data, ha, source, plan):
    """The original exit status remains binding, including failures hidden by rounding."""
    require(data["ha"] == ha and data["source_sha256"] == source, "Abweichende Version oder Dateien")
    require(data["plan"] == plan and data["limit_ms"] == 50, "Falscher Prüfplan oder Grenzwert")
    runs = data["runs"]
    require(len(runs) == (3 if plan == "regular" else 1), "Falsche Anzahl an Durchläufen")
    observations = []
    for i, run in enumerate(runs, 1):
        require(
            run["label"] == f"{i:02}-{plan}" and run["complete"] is True and len(run["results"]) == 1,
            "Messung unvollständig",
        )
        result = run["results"][0]
        require(result["core"] == ha and result["comparison"] == "friday", "Unerwartete Kontrollmessung")
        row = {"label": run["label"], "exit": run["exit"]}
        if plan == "regular":
            records = result["p07"]
            require(
                {k: v["n_per_mode"] for k, v in records.items()} == REGULAR and result["phase_trace"] == [],
                "Reguläre Stichprobe unvollständig oder instrumentiert",
            )
            delta = {k: number(v["delta_ms"]) for k, v in records.items()}
            row.update(
                baseline_ms=number(records["automation"]["baseline_p95_ms"]),
                active_ms=number(records["automation"]["friday_p95_ms"]),
            )
        else:
            require(
                result["long"] is True
                and not result["sustained"]
                and not result["split"]
                and result["mode"] == "off",
                "Falsches Spitzenlastprofil",
            )
            require(
                (result["ticks"], result["model_step"], result["light_step"]) == (6000, 20, 6),
                "Geänderte Frequenz",
            )
            phases = run["phases"]
            require(
                [p["mode"] for p in phases] == ["baseline", "friday", "friday", "baseline"],
                "Unvollständiger Vergleich",
            )
            for mode in ("baseline", "friday"):
                metrics = result["measurements"][mode]
                require(
                    all(metrics[k]["n"] == n for k, n in PEAK.items()), "Fehlende Ereignisse oder Anfragen"
                )
            busy = {k: sum(p["busy"][k] for p in phases) for k in ("light", "model")}
            require(sum(busy.values()) == result["rejected"], "Widersprüchliche Ablehnungszahlen")
            delta = {k: number(v) for k, v in result["delta_ms"].items()}
            b = result["measurements"]["baseline"]["automation"]
            a = result["measurements"]["friday"]["automation"]
            row.update(
                rejected=busy,
                baseline_ms=number(b["p95_ms"]),
                active_ms=number(a["p95_ms"]),
                automation_p99_ms=number(a["p99_ms"]),
                automation_max_ms=number(a["max_ms"]),
                active_over_50_ms=sum(p["automation_over_50ms"] for p in phases[1:3]),
                counts={k: result["measurements"]["friday"][k]["n"] for k in PEAK},
            )
        require(set(delta) == set(P07), "Fehlende Latenzmessung")
        require(
            abs(row["active_ms"] - row["baseline_ms"] - delta["automation"]) <= 0.002,
            "Inkonsistente Differenz",
        )
        row.update(
            delta_ms=delta,
            passed=run["exit"] == 0
            and max(delta.values()) <= 50
            and not any(row.get("rejected", {}).values()),
        )
        observations.append(row)
    return dict(passed=all(r["passed"] for r in observations), runs=observations)


def regular_detail(text):
    """Distinguish late automations from the adjacent 8k and 10k scale tests."""
    names = {
        "test_event_loop_responsiveness": "Ereignisschleife",
        "test_large_registry_lookup": "8.000 Freigaben",
        "test_many_derived": "Sensorindex",
    }
    limits, registry, scale = [], {}, []
    for line in text.splitlines():
        if line.startswith(
            ("FAILED tests/test_responsiveness.py::", "ERROR tests/test_responsiveness.py::")
        ):
            key = line.split("::", 1)[1].split()[0].split("[")[0]
            limits.append(names.get(key, "Testumgebung"))
        line = line.lstrip(".F")
        if line.startswith('{"large_targets":'):
            data = json.loads(line)
            key = data["case"]
            require(
                data["large_targets"] == 8000
                and data["measured_turns"] == 8
                and key in ("light", "model")
                and key not in registry,
                "Unerwartete Größe der Freigabeliste",
            )
            registry[key] = number(data["longest_thread_cpu_ms"])
        elif line.startswith("AUTO_SCALE "):
            _, total, exposed, build, p95 = line.split()
            scale.append(
                dict(
                    targets=int(total),
                    available=int(exposed),
                    build_ms=number(float(build)),
                    p95_ms=number(float(p95)),
                )
            )
    return dict(
        failures=limits,
        thread_cpu_ms=registry,
        scale=scale,
        all_samples=set(registry) == {"light", "model"}
        and [s["targets"] for s in scale] == [1000, 3000, 8000, 10000],
    )


def attach_details(result, folder):
    for run in result["runs"]:
        path = folder / (run["label"] + ".log")
        details = regular_detail(path.read_text(encoding="utf-8", errors="replace"))
        run["detail"] = details
        if not details["all_samples"] or details["failures"]:
            result["passed"] = run["passed"] = False


def steps(single_peak):
    return ["capacity", "local", "regular"] + [f"peak-{i}" for i in range(1, 2 if single_peak else 4)]


def command(label, base):
    if label == "capacity":
        return [sys.executable, "tools/check_capacity.py", "--output", str(base / label)]
    if label == "local":
        return [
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
            *BENCH,
        ]
    plan = "regular" if label == "regular" else "peak"
    return [sys.executable, "tools/measure_p07.py", "--plan", plan, "--output", str(base / label)]


def report_md(report):
    checks = local = None
    if not report["finished"]:
        verdict = "Messreihe noch unvollständig."
    elif not report["unchanged"]:
        verdict = "Ungültiger Vergleich. Während der Prüfung änderten sich die Dateien der Integration."
    elif not report["passed"]:
        verdict = "Mindestens eine Prüfung ist fehlgeschlagen oder unvollständig."
    elif report["single_peak"]:
        verdict = "Einzelprüfung bestanden. Der Wiederholungsnachweis steht aus."
    else:
        verdict = "Alle synthetischen Prüfschritte bestanden."
    lines = [
        "# FRIDAY Local · synthetische Prüfungen",
        "",
        "**" + verdict + "**",
        "",
        f"Home Assistant {report['ha']} · Python {report['python']} · {report['machine']}",
        "",
        f"Stand der Integration `{report['source_sha256']}`",
        "",
        "Eine Spitzenmessung wurde angefordert. Für den Wiederholungsnachweis sind drei erforderlich."
        if report["single_peak"]
        else "Drei reguläre und drei Spitzenmessungen sind vorgesehen.",
        "",
        "Das Protokoll erfasst simulierte Geräte und Modellantworten. Eine Freigabe für den Produktivbetrieb erfordert weitere Prüfungen.",
        "",
        "| Prüfung | Ergebnis | Dauer in s | CPU in s |",
        "|---|---|---:|---:|",
    ]
    names = {"capacity": "Kapazität", "local": "Lokale Anfragen", "regular": "Reguläre Last"}
    for row in report["stages"]:
        title = names.get(row["label"], row["label"].replace("peak-", "Spitze "))
        state = "bestanden" if row["passed"] else "fehlgeschlagen" if row["complete"] else "unvollständig"
        lines.append(f"| {title} | {state} | {row['seconds']} | {row['cpu_s']} |")
    lines += [
        "",
        "CPU-Zeiten umfassen die gesamten Prüfprozesse einschließlich Home Assistant. Die letzte Spalte der folgenden Tabelle zählt Ablehnungen im Spitzenversuch. Zeitangaben sind p95-Werte in Millisekunden. Für Takt und Empfänger steht die Differenz zur Referenz.",
        "",
        "| Lauf | Automation ohne | Mit | Differenz | Takt | Empfänger | Status | Abgewiesen |",
        "|---|---:|---:|---:|---:|---:|---|---:|",
    ]
    for row in report["stages"]:
        for r in row.get("result", {}).get("runs", []):
            d = r["delta_ms"]
            label = (
                r["label"].replace("-regular", " regulär")
                if row["label"] == "regular"
                else row["label"].replace("peak-", "Spitze ")
            )
            status = "bestanden" if r["passed"] else "fehlgeschlagen"
            if detail := r.get("detail"):
                if detail["failures"]:
                    status += " (" + ", ".join(detail["failures"]) + ")"
                elif not detail["all_samples"]:
                    status += " (Messwerte fehlen)"
            count = sum(r["rejected"].values()) if "rejected" in r else "–"
            lines.append(
                f"| {label} | {r['baseline_ms']} | {r['active_ms']} | {d['automation']} | {d['heartbeat']} | {d['state_listener']} | {status} | {count} |"
            )
        if "max_local_p95_ms" in row.get("result", {}):
            local = max(row["result"]["max_local_p95_ms"].values())
        if "checks_passed" in row.get("result", {}):
            checks = row["result"]["checks_passed"]
    lines.append("")
    for row in report["stages"]:
        if row["label"] != "regular" or not row.get("result"):
            continue
        lines += [
            "Bei 8.000 Freigaben gilt ein eigener Grenzwert von 50 ms für die Thread-CPU-Zeit. Bei acht gemessenen Antworten entspricht das p95 hier dem höchsten Wert. Fehlende Messwerte sind mit einem Strich gekennzeichnet.",
            "",
            "| Lauf | Licht in ms | Modellpfad in ms | Höchstes lokales Sensor-p95 in ms |",
            "|---|---:|---:|---:|",
        ]
        for n, r in enumerate(row["result"]["runs"], 1):
            detail = r.get("detail", {})
            cpu = detail.get("thread_cpu_ms", {})
            sensor = max((t["p95_ms"] for t in detail.get("scale", [])), default="–")
            lines.append(f"| {n} | {cpu.get('light', '–')} | {cpu.get('model', '–')} | {sensor} |")
        lines.append("")
    if checks is not None:
        lines.append(f"{checks} von 30 Kapazitätsprüfungen bestanden.")
    if local is not None:
        lines.append(f"Höchster lokaler p95-Wert über alle Kategorien und Lastfälle {local} ms.")
    lines += [
        "",
        "Für das lokale p95 gilt unter 250 ms. Die zusätzliche Verzögerung von HA darf je Messgröße höchstens 50 ms betragen. Der unveränderte Spitzenversuch verlangt null Ablehnungen.",
        "",
        f"Abgeschlossene Prüfschritte {len(report['stages'])} von {len(report['plan'])}. Ein unvollständiges Protokoll belegt keine erfolgreiche Serie.",
        "",
    ]
    if report["finished"]:
        lines += [
            f"Höchster RSS-Wert eines gesamten Prüfprozesses unter Linux {report['test_process_max_rss_kib']} KiB. Der zusätzliche Speicherbedarf von FRIDAY erfordert einen separaten Vergleich.",
            "",
        ]
    return "\n".join(lines)


def save(base, report):
    for name, data in (
        ("summary.json", json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n"),
        ("Ergebnisse.md", report_md(report)),
    ):
        tmp = base / (name + ".tmp")
        tmp.write_text(data, encoding="utf-8")
        tmp.replace(base / name)


def run_stage(label, base, report):
    log = base / (label + ".log")
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith(("P07_", "FRIDAY_LATENCY_", "FRIDAY_P07_"))
        and k not in ("PYTEST_ADDOPTS", "PYTHONOPTIMIZE")
    }
    started = monotonic()
    cpu = resource.getrusage(resource.RUSAGE_CHILDREN)
    row = {"label": label, "utc": datetime.now(UTC).isoformat(), "complete": False, "passed": False}
    with tempfile.TemporaryDirectory(prefix="friday-pi-") as tmp, log.open("xb") as file:
        env["TMPDIR"] = tmp
        env["PYTEST_ADDOPTS"] = "-p no:cacheprovider"
        trial = subprocess.run(
            command(label, base), cwd=ROOT, env=env, stdout=file, stderr=subprocess.STDOUT
        )
    end = resource.getrusage(resource.RUSAGE_CHILDREN)
    row.update(
        exit=trial.returncode,
        seconds=round(monotonic() - started, 3),
        cpu_s=round(end.ru_utime + end.ru_stime - cpu.ru_utime - cpu.ru_stime, 3),
        log_sha256=hashlib.sha256(log.read_bytes()).hexdigest(),
    )
    try:
        if label == "local":
            result = local_times(log.read_text(encoding="utf-8", errors="replace"), report["ha"])
        else:
            data = json.loads((base / label / "summary.json").read_text(encoding="utf-8"))
            if label == "capacity":
                result = capacity(data, report["ha"])
            else:
                result = compare(
                    data, report["ha"], report["source_sha256"], "regular" if label == "regular" else "peak"
                )
        if label == "regular":
            attach_details(result, base / label)
        row.update(complete=True, result=result, passed=trial.returncode == 0 and result["passed"])
    except (OSError, ValueError, TypeError, KeyError, IndexError, OverflowError) as err:
        row["error"] = type(err).__name__
        if type(err) is ValueError:
            row["reason"] = str(err)
    return row


def main():
    parser = argparse.ArgumentParser(
        description="Isolierter FRIDAY-Labortest für Linux mit synthetischen HA-Geräten"
    )
    parser.add_argument("--output", type=Path, required=True, help="Neues Ergebnisverzeichnis")
    parser.add_argument(
        "--single-peak", action="store_true", help="Einzelmessung ohne Wiederholungsnachweis der Spitze"
    )
    args = parser.parse_args()
    if not __debug__:
        parser.error("Die Prüfumgebung braucht aktivierte Python-Assertions.")
    base = args.output.resolve()
    base.mkdir(exist_ok=False, parents=True, mode=0o700)
    report = dict(
        ha=version("homeassistant"),
        python=platform.python_version(),
        machine=platform.machine(),
        system=platform.system(),
        source_sha256=digest(ROOT),
        single_peak=args.single_peak,
        cpus=sorted(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else None,
        plan=steps(args.single_peak),
        stages=[],
        finished=False,
        passed=False,
        script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    )
    save(base, report)
    for label in report["plan"]:
        print("Start", label, flush=True)
        row = run_stage(label, base, report)
        report["stages"].append(row)
        save(base, report)
        print(label, "OK" if row["passed"] else "FEHLER", flush=True)
    report["finished"] = True
    report["unchanged"] = digest(ROOT) == report["source_sha256"]
    report["passed"] = report["unchanged"] and all(r["passed"] for r in report["stages"])
    report["series_passed"] = report["passed"] and not args.single_peak
    report["test_process_max_rss_kib"] = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    save(base, report)
    return int(not report["passed"])


if __name__ == "__main__":
    sys.exit(main())
