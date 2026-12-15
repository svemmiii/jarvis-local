"""Build the separate, offline-copy HAOS local app from the exact tested source files."""

import argparse
import hashlib
import json
import tempfile
from pathlib import Path
from zipfile import ZipFile

if __package__:
    from .check_package import check_archive, write_archive
    from .check_pi import digest
else:
    from check_package import check_archive, write_archive
    from check_pi import digest

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "tools/green_app"
SLUG = "friday_green"
HA = ("2026.12.2", "2026.11.3")
LAB_TOOLS = (
    "test_requirements.py",
    "check_green.py",
    "green_worker.py",
    "check_pi.py",
    "check_capacity.py",
    "measure_p07.py",
    "probe_binding_22.py",
    "probe_context_22.py",
    "probe_everyday_22.py",
    "probe_typography_22.py",
)
RUNS = (
    "test_v022_final.py",
    "test_v022_scheduling.py",
    "test_v022_admission.py",
    "test_v023_meaning.py",
    "test_v023_dialog.py",
    "test_v014_console.py",
    "test_v022_current_readings.py",
    "test_v023_household.py",
    "test_v023_companion.py",
    "test_v023_presence.py",
    "probe_personal_023.py",
    "test_v023_preferences.py",
    "test_v023_metrics.py",
    "test_v023_metric_access.py",
    "test_v023_reasoning.py",
    "test_v023_public_context.py",
    "test_v023_spoken_de.py",
    "test_v023_german_interpreter.py",
    "test_v023_light_conversation.py",
    "test_v023_light_interpreter_context.py",
    "test_v023_timer_return.py",
    "test_v023_light_wording.py",
    "test_v023_light_spelling.py",
    "test_v023_group_context.py",
    "test_v023_group_dialog.py",
    "test_v023_group_transfer.py",
    "test_v023_direction_guard.py",
    "test_v023_http_port.py",
    "test_v023_plan_language.py",
    "test_v023_spoken_cancellation.py",
    "test_v023_direction_answer.py",
    "test_v023_direction_frame.py",
    "test_v023_scoped_answers.py",
    "test_v023_topic_handoff.py",
    "test_v023_direction_dialog.py",
    "test_v023_light_counterquestions.py",
    "test_v023_light_inquiries.py",
    "test_v023_read_spelling.py",
    "test_v023_mixed.py",
    "test_v023_opening_dialog.py",
    "test_v023_timer_note_scope.py",
    "test_v023_topic_switch.py",
    "test_v023_slot_conflict.py",
    "test_v023_save_style.py",
    "test_v023_subject_privacy.py",
    "test_v023_framed_light.py",
    "test_v023_local_math_subject.py",
    "test_v023_transfer_local.py",
    "test_v023_room_dialog.py",
    "test_v023_private_facts.py",
    "test_v023_running_timer.py",
    "test_v023_local_transfer.py",
    "test_v023_light_address.py",
    "test_v023_light_reselection.py",
    "test_v023_light_preface.py",
)


def inputs():
    """Positive list. No user configuration, deployment data, caches or model logs."""
    files = [
        ROOT / "pyproject.toml",
        ROOT / "LICENSE",
        ROOT / "tests/field16/cases.jsonl",
        ROOT / "tests/field16/freeze.sha256",
    ]
    files.extend(ROOT / "tools" / f for f in LAB_TOOLS)
    files.extend((ROOT / "tests").glob("*.py"))
    component = ROOT / "custom_components/friday_local"
    files.extend(
        f
        for f in component.rglob("*")
        if f.is_file() and "__pycache__" not in f.parts and f.suffix not in {".pyc", ".pyo"}
    )
    for f in files:
        if f.is_symlink() or f.resolve() != f or not f.is_file():
            raise ValueError(f"Unerwartete Datei {f.name}")
    return {p.relative_to(ROOT).as_posix(): p for p in sorted(files)}


def manifest(files, ha):
    if ha not in HA:
        raise ValueError("Unbekannte HA-Testversion")
    check = digest(ROOT)
    if (APP / "komponente.sha256").read_text().strip() != check:
        raise ValueError("Komponente wurde seit der Testfreigabe verändert.")
    return {
        "target": "green",
        "arch": "aarch64",
        "core": ha,
        "component": check,
        "guard": hashlib.sha256((APP / "sitecustomize.py").read_bytes()).hexdigest(),
        "files": {name: hashlib.sha256(p.read_bytes()).hexdigest() for name, p in files.items()},
    }


def build(dest, ha=HA[0], verify=False):
    files = inputs()
    data = manifest(files, ha)
    with tempfile.TemporaryDirectory() as temp:
        tmp = Path(temp)
        for name, template in (("Dockerfile", "Dockerfile"), ("config.yaml", "app.yaml")):
            text = (APP / template).read_text().replace("@HA@", ha)
            if ha != HA[0] and name == "config.yaml":
                text = text.replace("0.2.3-29", "0.2.3-29-ha113")
            (tmp / name).write_text(text, encoding="utf-8", newline="\n")
        meta = tmp / "green-manifest.json"
        meta.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n", encoding="utf-8", newline="\n")
        sources = {f"{SLUG}/rootfs/src/{name}": path for name, path in files.items()}
        sources.update(
            {
                f"{SLUG}/rootfs/src/green-manifest.json": meta,
                f"{SLUG}/rootfs/opt/green_isolation/sitecustomize.py": APP / "sitecustomize.py",
                f"{SLUG}/config.yaml": tmp / "config.yaml",
                f"{SLUG}/Dockerfile": tmp / "Dockerfile",
                f"{SLUG}/DOCS.md": APP / "DOCS.md",
                f"{SLUG}/README.md": ROOT / "docs/GREEN-v0.2.3-29.md",
                f"{SLUG}/LICENSE": ROOT / "LICENSE",
            }
        )
        if not verify:
            write_archive(sources, dest)
        check_archive(sources, dest)
        with ZipFile(dest) as z:
            if z.testzip() is not None:
                raise ValueError("ZIP-Prüfung fehlgeschlagen")
    return len(sources)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ha", choices=HA, default=HA[0])
    args = parser.add_mutually_exclusive_group(required=True)
    args.add_argument("--build", type=Path)
    args.add_argument("--archive", type=Path)
    ns = parser.parse_args()
    dest = ns.build or ns.archive
    n = build(dest, ns.ha, bool(ns.archive))
    print("Green", ns.ha, n, "Dateien", hashlib.sha256(dest.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
