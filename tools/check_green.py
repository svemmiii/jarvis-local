"""Manual Home Assistant OS Green app. No host configuration or Supervisor API required."""

import argparse
import contextlib
import hashlib
import json
import os
import platform
import re
import shutil
import signal
import statistics
import subprocess
import sys
import tempfile
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path
from time import monotonic
from xml.etree import ElementTree

if __package__:
    from . import check_pi as shared
    from .measure_p07 import series
else:
    import check_pi as shared
    from measure_p07 import series

ROOT = Path(__file__).resolve().parents[1]
GUARD = Path("/opt/green_isolation")
OUTPUT = Path("/config")
OPTIONS = Path("/data/options.json")
PROFILES = {"dauerreferenz", "vorpruefung", "messreihe", "kontrolle", "ressourcen", "dauerlauf"}
PREFLIGHT = (
    "tests/test_v022_final.py",
    "tests/test_v022_scheduling.py",
    "tests/test_v022_admission.py",
    "tests/test_v023_meaning.py",
    "tests/test_v023_dialog.py",
    "tests/test_v014_console.py",
    "tests/test_v022_current_readings.py",
    "tests/test_v023_household.py",
    "tests/test_v023_companion.py",
    "tests/test_v023_presence.py",
    "tests/probe_personal_023.py",
    "tests/test_v023_preferences.py",
    "tests/test_v023_metrics.py",
    "tests/test_v023_metric_access.py",
    "tests/test_v023_reasoning.py",
    "tests/test_v023_public_context.py",
    "tests/test_v023_spoken_de.py",
    "tests/test_v023_german_interpreter.py",
    "tests/test_v023_light_conversation.py",
    "tests/test_v023_light_interpreter_context.py",
    "tests/test_v023_timer_return.py",
    "tests/test_v023_light_wording.py",
    "tests/test_v023_light_spelling.py",
    "tests/test_v023_group_context.py",
    "tests/test_v023_group_dialog.py",
    "tests/test_v023_group_transfer.py",
    "tests/test_v023_direction_guard.py",
    "tests/test_v023_http_port.py",
    "tests/test_v023_plan_language.py",
    "tests/test_v023_spoken_cancellation.py",
    "tests/test_v023_direction_answer.py",
    "tests/test_v023_direction_frame.py",
    "tests/test_v023_scoped_answers.py",
    "tests/test_v023_topic_handoff.py",
    "tests/test_v023_direction_dialog.py",
    "tests/test_v023_light_counterquestions.py",
    "tests/test_v023_light_inquiries.py",
    "tests/test_v023_read_spelling.py",
    "tests/test_v023_mixed.py",
    "tests/test_v023_opening_dialog.py",
    "tests/test_v023_timer_note_scope.py",
    "tests/test_v023_topic_switch.py",
    "tests/test_v023_slot_conflict.py",
    "tests/test_v023_save_style.py",
    "tests/test_v023_subject_privacy.py",
    "tests/test_v023_framed_light.py",
    "tests/test_v023_local_math_subject.py",
    "tests/test_v023_transfer_local.py",
    "tests/test_v023_room_dialog.py",
    "tests/test_v023_private_facts.py",
    "tests/test_v023_running_timer.py",
    "tests/test_v023_local_transfer.py",
    "tests/test_v023_light_address.py",
    "tests/test_v023_light_reselection.py",
    "tests/test_v023_light_preface.py",
)
SEQUENCE = (("base", "friday"), ("friday", "base"), ("base", "friday"))
BUDGET = {"idle": 30_000_000, "normal": 60_000_000, "peak": 100_000_000, "rest": 30_000_000}
DURATIONS = {"idle": 600, "normal": 600, "peak": 0, "rest": 300}
CHECKS = {
    "vorpruefung": ["tests"],
    "messreihe": ["tests", "reihe"],
    "kontrolle": ["tests", "kontrolle"],
    "ressourcen": ["tests", "reloads", "ressourcen"],
    "dauerlauf": ["tests", "reloads", "dauerlauf"],
    "dauerreferenz": ["tests", "dauerreferenz"],
}
require = shared.require
number = shared.number


def utc():
    return datetime.now(UTC).isoformat()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, data):
    if not isinstance(data, str):
        data = json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(data, encoding="utf-8")
    tmp.replace(path)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def verify(root=ROOT, guard=GUARD):
    """Check all staged code and test inputs. A package check is not hardware evidence."""
    spec = read(root / "green-manifest.json")
    require((spec["target"], spec["arch"]) == ("green", "aarch64"), "Falsches Hardwareprofil")
    require(
        spec["core"] in {"2026.11.3", "2026.12.2"} and spec["core"] == version("homeassistant"),
        "Falscher HA-Testkern",
    )
    files = spec["files"]
    require(
        all(
            p in files
            for p in (
                *PREFLIGHT,
                "tools/check_green.py",
                "tools/green_worker.py",
                "tools/check_pi.py",
                "tests/probe_p07_022.py",
                "tests/test_responsiveness.py",
            )
        ),
        "Prüfdateien fehlen",
    )
    actual = {
        p.relative_to(root).as_posix()
        for p in root.rglob("*")
        if p.is_file()
        and "__pycache__" not in p.parts
        and p.suffix not in {".pyc", ".pyo"}
        and p != root / "green-manifest.json"
    }
    require(actual == set(files), "Unerwartete oder fehlende Prüfdateien")
    for name, value in files.items():
        path = root / name
        require(
            not path.is_symlink() and path.resolve() == path and sha(path) == value, "Geänderte Prüfdatei"
        )
    require(sha(guard / "sitecustomize.py") == spec["guard"], "Abweichender Netzschutz")
    require(shared.digest(root) == spec["component"], "Abweichender Integrationsstand")
    return spec


def board_name():
    for path in ("/proc/device-tree/model", "/sys/firmware/devicetree/base/model"):
        try:
            return Path(path).read_bytes().rstrip(b"\0").decode("ascii", "replace")[:96]
        except OSError:
            continue
    return None


def authorize(options, system, arch, board):
    require(system == "Linux" and arch == "aarch64", "Nur für ein Home Assistant Green unter HAOS")
    require(board is None or "home assistant green" in board.lower(), "Das erkannte Gerät ist kein Green")
    require(
        options.get("separates_testgeraet") is True,
        "Gesperrt. Nur ein separates Test-Green darf diesen Lauf starten.",
    )
    require(options.get("profil") in PROFILES, "Unbekanntes Profil")
    for key in ("haos_version", "core_version"):
        require(
            isinstance(options.get(key), str)
            and re.fullmatch(r"[0-9]{1,4}(?:\.[0-9]{1,3}){1,2}", options[key]),
            "Bitte die HAOS- und Core-Versionsnummer des Test-Green eintragen.",
        )


def observation(folder):
    result = {
        "utc": utc(),
        "free_bytes": shutil.disk_usage(folder).free,
        "load": list(os.getloadavg()),
        "temperature_c": [],
    }
    with contextlib.suppress(OSError):
        for line in Path("/proc/meminfo").read_text().splitlines():
            field, _, val = line.partition(":")
            if field in {"MemTotal", "MemAvailable", "SwapTotal", "SwapFree"}:
                result[field + "_bytes"] = int(val.split()[0]) * 1024
    for p in Path("/sys/class/thermal").glob("thermal_zone*/temp"):
        with contextlib.suppress(OSError, ValueError):
            value = int(p.read_text()) / 1000
            if -20 < value < 150:
                result["temperature_c"].append(value)
    with contextlib.suppress(OSError):
        result["cpu_limit"] = Path("/sys/fs/cgroup/cpu.max").read_text().strip()
    with contextlib.suppress(OSError):
        result["memory_limit"] = Path("/sys/fs/cgroup/memory.max").read_text().strip()
    return result


def sandbox_env(tmp, guard=GUARD):
    # Explicit, minimal child environment. No credentials or external endpoints.
    return {
        "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
        "LANG": "C.UTF-8",
        "HOME": str(tmp),
        "TMPDIR": str(tmp),
        "PYTHONUNBUFFERED": "1",
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONPATH": str(guard),
        "PYTEST_ADDOPTS": "-p no:cacheprovider",
    }


def invoke(env, args, log, timeout):
    """Hold only our process group. A stop cannot leave the current benchmark running."""
    with log.open("xb") as stream:
        proc = subprocess.Popen(
            [sys.executable, *map(str, args)],
            cwd=ROOT,
            env=env,
            stdout=stream,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        try:
            result = proc.wait(timeout=timeout)
        except BaseException:
            with contextlib.suppress(ProcessLookupError):
                os.killpg(proc.pid, signal.SIGTERM)
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                with contextlib.suppress(ProcessLookupError):
                    os.killpg(proc.pid, signal.SIGKILL)
                proc.wait()
            raise
    return result


def validate_series(report, ha, component):
    require(
        report["plan"] == shared.steps(False)
        and report["single_peak"] is False
        and report["machine"] == "aarch64"
        and report["system"] == "Linux"
        and report["ha"] == ha
        and report["source_sha256"] == component,
        "Kein vollständiger Vergleich auf dem Zielgerät",
    )
    require([r["label"] for r in report["stages"]] == report["plan"], "Prüfschritte fehlen")
    return all(report[k] is True for k in ("unchanged", "finished", "passed", "series_passed")) and all(
        r["passed"] is True and r["complete"] is True and r["exit"] == 0 and r["result"]["passed"] is True
        for r in report["stages"]
    )


def validate_control(report, ha, component):
    require(
        report["ha"] == ha
        and report["source_sha256"] == component
        and report["machine"] == "aarch64"
        and report["plan"] == "reference"
        and report["limit_ms"] == 50,
        "Falscher Kontrollplan",
    )
    labels = series("reference")
    require(
        [r["label"] for r in report["runs"]] == [f"{i:02}-{label}" for i, label in enumerate(labels, 1)],
        "Unvollständige Kontrollreihe",
    )
    ok = True
    for label, r in zip(labels, report["runs"], strict=True):
        if r["exit"] != 0 or not r["complete"] or len(r["results"]) != 1:
            ok = False
            continue
        v = r["results"][0]
        require(v["core"] == ha, "Abweichende HA-Version")
        if label == "regular":
            require(
                {k: c["n_per_mode"] for k, c in v["p07"].items()} == shared.REGULAR,
                "Unvollständiger Vergleich",
            )
            delta = {k: m["delta_ms"] for k, m in v["p07"].items()}
        else:
            require(
                v["mode"] == {"control": "aa", "diagnostic": "on"}.get(label, "off")
                and v["split"] == (label == "split")
                and v["long"]
                and v["sustained"]
                and v["ticks"] == 6000
                and len(r["phases"]) == 4,
                "Ungültige Kontrollmessung",
            )
            require((v["model_step"], v["light_step"]) == (500, 30), "Kontrollfrequenz geändert")
            delta = v["delta_ms"]
            if v["rejected"] != 0:
                ok = False
        require(set(delta) == set(shared.P07), "Messgrößen fehlen")
        if max(map(number, delta.values())) > 50:
            ok = False
    return ok


def diff_pair(base, active):
    """Keep process usage and the paired difference separate, in decimal bytes."""
    for expected, row in enumerate((base, active)):
        require(
            row["enabled"] is bool(expected)
            and row["standard"] is True
            and row["phase"] == "resources"
            and row["targets"] == 1000
            and row["dispatch"] == 25 * expected,
            "Falsches Ressourcenprofil",
        )
        require(
            number(row["startup_s"]) > 0
            and row["peak"]["state_events"] == 1000
            and row["peak"]["registry_events"] == 998
            and row["peak"]["held"] is bool(expected),
            "Unvollständige Last",
        )
        require(number(row["normal"]["timing_ms"]["n"]) == 100, "Normallast unvollständig")
        for stage, minimum in DURATIONS.items():
            sample = row[stage]
            require(
                number(sample["seconds"]) >= minimum
                and number(sample["seconds"]) > 0
                and number(sample["cpu_s"]) >= 0,
                "Messzeit zu kurz",
            )
            require(
                sample["rss"]["n"] >= {"idle": 122, "normal": 102, "peak": 22, "rest": 62}[stage]
                and number(sample["rss"]["maximum"]) >= number(sample["rss"]["p50"]) > 0,
                "Speicherstichprobe unvollständig",
            )
    counts = active["reloads"]
    require(len(counts) == 10 and all(c == counts[0] for c in counts), "Zehn stabile Reloads fehlen")
    require(active["peak"]["reads_ms"]["n"] == 20, "Lokale Messungen bei belegter Queue fehlen")

    def cpu(s):
        return 100 * s["idle"]["cpu_s"] / s["idle"]["seconds"]

    idle_cpu = cpu(active) - cpu(base)
    rss = {}
    pss = {}
    for phase in BUDGET:
        # Keep high-water marks separately. A process HWM also includes earlier phases.
        metric = "maximum" if phase in {"peak", "rest"} else "p50"
        rss[phase] = active[phase]["rss"][metric] - base[phase]["rss"][metric]
        pss[phase] = (
            active[phase]["pss"][metric] - base[phase]["pss"][metric]
            if active[phase]["pss"] and base[phase]["pss"]
            else None
        )
    own = max(active["before"]["bytes"], active["after"]["bytes"])
    passed = (
        active["peak"]["simulated_timeout"] is True
        and 0 < number(active["peak"]["switch_ms"]) <= 3000
        and idle_cpu < 0.5
        and all(v < BUDGET[k] for k, v in rss.items())
        and all(v is None or v < BUDGET[k] for k, v in pss.items())
        and active["idle_calls"] == 0
        and all(active[k]["children"] == 0 for k in BUDGET)
        and 0 < own < 50_000_000
        and 0 <= number(active["normal"]["timing_ms"]["p95"]) < 250
        and 0 <= number(active["peak"]["reads_ms"]["p95"]) < 250
    )
    return dict(
        passed=passed,
        rss_bytes=rss,
        pss_bytes=pss,
        idle_cpu_pct_one_core=idle_cpu,
        start_s=active["startup_s"] - base["startup_s"],
        observed_storage_bytes=own,
    )


def resources_result(runs):
    require(
        len(runs) == 3 and all(tuple(data) == seq for data, seq in zip(runs, SEQUENCE, strict=True)),
        "Drei vollständige, wechselnde Messpaare erforderlich",
    )
    pairs = [diff_pair(data["base"], data["friday"]) for data in runs]
    startup = statistics.median(p["start_s"] for p in pairs)
    return dict(pairs=pairs, median_start_s=startup, passed=startup < 1 and all(p["passed"] for p in pairs))


def validate_samples(stream):
    for minute in range(1, 2161):
        row = json.loads(next(stream, "{}"))
        require(
            row.get("index") == minute
            and 0 <= number(row["lag_s"]) < 60
            and minute * 60 <= number(row["elapsed"]) < (minute + 1) * 60
            and number(row["VmRSS"]) > 0,
            "Unvollständige Minutenreihe",
        )
    require(next(stream, None) is None, "Überzählige Minutenmessung")


def endurance_result(parts):
    require(len(parts) == 2, "Zwei Messabschnitte mit Neustart erforderlich")
    for idx, part in enumerate(parts, 1):
        segment = part["long"]
        require(
            part["phase"] == f"endurance-{idx}"
            and part["standard"] is True
            and part["enabled"] is True
            and part["targets"] == 1000,
            "Falsches Dauerprofil",
        )
        require(
            [row["hour"] for row in segment["hours"]] == list(range(1, 37))
            and number(segment["elapsed"]) >= 36 * 3600
            and segment["paused_preserved"] is True
            and segment["queries"] == 360
            and segment["local_only_alarms"] == 36
            and segment["simulated_failures"] == segment["simulated_recoveries"] == 1,
            "Dauerprüfung oder Wiederanlauf unvollständig",
        )
        for row in segment["hours"]:
            require(
                row["elapsed"] >= row["hour"] * 3600
                and row["processes"] == 0
                and row["sessions"] <= 32
                and row["counts"] == segment["hours"][0]["counts"]
                and row["timers"] == 1 + row["hour"] + (idx - 1) * 36,
                "Lücke im Dauerprofil",
            )
    return {
        "passed": True,
        "hours": 72,
        "restart": "synthetic_ha_process",
        "local_only_alarms": 72,
        "queries": 720,
        "hardware_delivery": False,
    }


def test_group(env, folder, label):
    files = PREFLIGHT if label == "tests" else ("tests/test_v022_reloads.py",)
    xml = folder / f"{label}.xml"
    args = [
        "-m",
        "pytest",
        "-qs",
        "-p",
        "no:cov",
        "--disable-warnings",
        "--tb=short",
        "-o",
        # pytest 9 removes each successful tmp_path immediately only with
        # "failed". The outer test directory is still removed on lab exit.
        "tmp_path_retention_policy=failed",
        "--junitxml=" + str(xml),
        *files,
    ]
    rc = invoke(env, args, folder / f"{label}.log", 5400)
    cases = list(ElementTree.parse(xml).iter("testcase"))
    require(len(cases) == (2608 if label == "tests" else 1), "Falsche Anzahl an Tests")
    passed = sum(not any(c.find(key) is not None for key in ("error", "skipped", "failure")) for c in cases)
    return {"tests": len(cases), "ok": passed, "exit": rc, "passed": rc == 0 and len(cases) == passed}


def worker(env, folder, home, phase, mode, tag):
    name = f"{tag}-{mode}-{phase}"
    out = folder / f"{name}.json"
    log = folder / f"{name}.log"
    timeout = 37 * 3600 if phase.startswith("endurance") else 3600
    rc = invoke(env, ["tools/green_worker.py", phase, mode, home, out], log, timeout)
    require(rc == 0, "Messprozess fehlgeschlagen. Siehe " + log.name)
    require(
        not any(
            "detected blocking call" in line.lower() and "friday_local" in line.lower()
            for line in log.read_text(errors="replace").splitlines()
        ),
        "Blocking-Warnung im Messprozess",
    )
    return read(out)


def fresh_home(env, folder, mode, tag):
    home = Path(tempfile.mkdtemp(dir=env["TMPDIR"]))
    (home / ".friday-synthetic").touch()
    worker(env, folder, home, "seed", mode, tag)
    return home


def run_stage(label, env, folder, spec):
    if label in {"tests", "reloads"}:
        return test_group(env, folder, label)
    if label in {"reihe", "kontrolle"}:
        check = label == "reihe"
        args = ["tools/check_pi.py"] if check else ["tools/measure_p07.py", "--plan", "reference"]
        rc = invoke(env, [*args, "--output", folder / label], folder / (label + ".log"), 4 * 3600)
        data = read(folder / label / "summary.json")
        valid = (validate_series if check else validate_control)(data, spec["core"], spec["component"])
        return dict(passed=rc == 0 and valid, exit=rc, details=f"{label}/summary.json")
    if label == "ressourcen":
        runs = []
        for i, seq in enumerate(SEQUENCE, 1):
            pair = {}
            for mode in seq:
                tag = f"paar-{i}"
                print(tag, mode, flush=True)
                home = fresh_home(env, folder, mode, tag)
                pair[mode] = worker(env, folder, home, "resources", mode, tag)
            runs.append(pair)
        return resources_result(runs)
    require(label in {"dauerlauf", "dauerreferenz"}, "Unbekannter Schritt")
    mode = "friday" if label == "dauerlauf" else "base"
    home = fresh_home(env, folder, mode, "lang")
    segments = []
    for phase in ("endurance-1", "endurance-2"):
        print(phase, flush=True)
        segment = worker(env, folder, home, phase, mode, "lang")
        require(
            segment["standard"] is True
            and segment["phase"] == phase
            and segment["targets"] == 1000
            and segment["enabled"] is (mode == "friday")
            and segment["long"]["elapsed"] >= 36 * 3600,
            "Falscher Langzeitabschnitt",
        )
        series_file = folder / f"lang-{mode}-{phase}.samples.jsonl"
        with series_file.open(encoding="utf-8") as stream:
            validate_samples(stream)
        segments.append(segment)
    if mode == "base":
        require(all(p["long"]["events"] == 360 for p in segments), "Referenz unvollständig")
        return {"passed": True, "hours": 72, "baseline": True}
    return endurance_result(segments)


def save(folder, report):
    write(folder / "Status.json", report)
    status = "unvollständig"
    if report["finished"]:
        status = "bestanden" if report["passed"] else "fehlgeschlagen"
    lines = [
        "# FRIDAY Local auf Home Assistant Green",
        "",
        f"**Profil {report['profile']} · {status}**",
        "",
        f"Test-Core {report['ha']} · HAOS {report['haos_version']} · Host-Core {report['core_version']} (beide manuell angegeben)",
        "",
        f"Komponente `{report['component']}`",
        "",
        "Dieses Profil prüft ein synthetisches System. Gerätetest, echte Modellantworten und Freigabe bleiben offen.",
        "",
        "| Schritt | Ergebnis | Laufzeit in Sekunden |",
        "|---|---|---:|",
    ]
    for row in report["stages"]:
        result = row.get("result", {})
        mark = "bestanden" if result.get("passed") is True else ("Fehler" if result else "unvollständig")
        lines.append(f"| {row['name']} | {mark} | {row.get('seconds', '–')} |")
    lines += [
        "",
        "Alle Messwerte und der Abbruchgrund stehen in [Status.json](Status.json). Die Protokolle enthalten auch fehlgeschlagene Versuche.",
        "",
    ]
    if (folder / "reihe/Ergebnisse.md").is_file():
        lines.append("[Einzelmessungen](reihe/Ergebnisse.md)")
    write(folder / "Ergebnisse.md", "\n".join(lines) + "\n")


def terminate(*_args):
    raise KeyboardInterrupt


def execute(options, spec, board, folder):
    profile = options["profil"]
    report = dict(
        profile=profile,
        haos_version=options["haos_version"],
        core_version=options["core_version"],
        board=board,
        board_visible=board is not None,
        arch=platform.machine(),
        python=platform.python_version(),
        ha=spec["core"],
        component=spec["component"],
        manifest_sha256=sha(ROOT / "green-manifest.json"),
        start=observation(folder),
        plan=CHECKS[profile],
        stages=[],
        passed=False,
        finished=False,
        release_approved=False,
    )
    save(folder, report)
    try:
        shutil.copyfile(ROOT / "green-manifest.json", folder / "green-manifest.json")
        shutil.copyfile("/opt/versions.txt", folder / "versions.txt")
        size = sum(
            (ROOT / p).stat().st_size
            for p in spec["files"]
            if p.startswith("custom_components/friday_local/")
        )
        report["component_bytes"] = size
        require(0 < size <= 15_000_000, "Ungültige Komponentengröße")
        with tempfile.TemporaryDirectory(prefix="friday-green-") as tmp:
            env = sandbox_env(tmp)
            require(
                invoke(env, ["-c", "import sys; assert sys.friday_lab_loopback"], folder / "schutz.log", 30)
                == 0,
                "Netzschutz nicht aktiv",
            )
            for label in report["plan"]:
                print("Start", label, flush=True)
                row = dict(name=label, start=observation(folder))
                report["stages"].append(row)
                save(folder, report)
                start = monotonic()
                try:
                    row["result"] = run_stage(label, env, folder, spec)
                finally:
                    row.update(end=observation(folder), seconds=round(monotonic() - start, 3))
                    save(folder, report)
                if row["result"]["passed"] is not True:
                    print("Nicht bestanden", label, flush=True)
                    break
        require(verify() == spec, "Quellen haben sich geändert")
        report["finished"] = len(report["stages"]) == len(report["plan"])
        report["passed"] = report["finished"] and all(
            r["result"]["passed"] is True for r in report["stages"]
        )
    except (Exception, KeyboardInterrupt) as exc:
        report["error"] = type(exc).__name__ + " " + str(exc)[:300]
        print("Abbruch", report["error"], flush=True)
    finally:
        report["end"] = observation(folder)
        save(folder, report)
    print("Profil", profile, "bestanden" if report["passed"] else "nicht bestanden", folder, flush=True)
    return int(not report["passed"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", help="Nur Paketinhalt prüfen")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Python-Assertions müssen aktiv sein")
    os.umask(0o077)
    try:
        spec = verify()
        if args.verify:
            print("Paket geprüft. Kein Hardwaretest.", spec["component"])
            return 0
        options = read(OPTIONS)
        board = board_name()
        authorize(options, platform.system(), platform.machine(), board)
        require(ROOT == Path("/src") and OUTPUT.is_dir(), "Nur innerhalb der Labor-App starten")
        signal.signal(signal.SIGTERM, terminate)
        prefix = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ-") + options["profil"] + "-"
        folder = Path(tempfile.mkdtemp(dir=OUTPUT, prefix=prefix))
        print("Ergebnisordner", folder, flush=True)
        return execute(options, spec, board, folder)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    sys.exit(main())
