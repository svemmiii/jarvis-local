"""Check the repository layout and build or verify a GitHub-ready source ZIP."""

import argparse
import ast
import hashlib
import json
import re
import stat
import tempfile
from pathlib import Path
from string import Formatter
from zipfile import ZIP_DEFLATED, BadZipFile, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
COMPONENT = Path("custom_components/friday_local")
ROOT_FILES = (
    ".gitignore",
    ".gitleaks.toml",
    ".gitleaksignore",
    "CHANGELOG.md",
    "LICENSE",
    "README.md",
    "hacs.json",
    "pyproject.toml",
)
TREES = (".github", "custom_components", "docs", "tests", "tools")
REQUIRED_COMPONENT_FILES = (
    "__init__.py",
    "config_flow.py",
    "conversation.py",
    "manifest.json",
    "const.py",
    "brand/icon.png",
    "brand/icon@2x.png",
    "www/rights.js",
)
IGNORED = {".git", ".mypy_cache", ".pytest_cache", ".ruff_cache", ".venv", "__pycache__", "htmlcov"}
NUMBER = r"(?:0|[1-9][0-9]*)"
PRERELEASE = rf"(?:{NUMBER}|[0-9]*[A-Za-z-][A-Za-z0-9-]*)"
SEMVER = re.compile(
    rf"{NUMBER}\.{NUMBER}\.{NUMBER}(?:-{PRERELEASE}(?:\.{PRERELEASE})*)?(?:\+[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*)?"
)


def text_fields(data, prefix=()):
    """Map each leaf label to the format placeholders it needs."""
    if isinstance(data, dict):
        return {
            key: fields for k, v in data.items() for key, fields in text_fields(v, (*prefix, k)).items()
        }
    if not isinstance(data, str) or not data.strip():
        raise ValueError(f"Empty or invalid translated text at {'.'.join(prefix)}")
    fields = sorted(field for _, field, _, _ in Formatter().parse(data) if field is not None)
    return {prefix: fields}


def source_files(root):
    """Check release metadata and enumerate repository files shipped in a source release."""
    sources = {}
    for name in ROOT_FILES:
        sources[name] = root / name
    for name in TREES:
        folder = root / name
        if folder.is_symlink() or not folder.is_dir():
            raise ValueError(f"Missing repository directory: {name}")
        for path in folder.rglob("*"):
            rel = path.relative_to(root)
            if IGNORED.intersection(rel.parts) or path.suffix in {".pyc", ".pyo"}:
                continue
            if path.name.startswith(".coverage"):
                continue
            if path.is_symlink():
                raise ValueError(f"Unexpected symlink: {rel}")
            if path.is_file():
                sources[rel.as_posix()] = path

    required = [(COMPONENT / name).as_posix() for name in REQUIRED_COMPONENT_FILES]
    for name in (*ROOT_FILES, ".github/workflows/validate.yml", *required):
        if name not in sources or sources[name].is_symlink() or not sources[name].is_file():
            raise ValueError(f"Missing required file: {name}")
    component = root / COMPONENT
    # SHA-256 of whitespace-normalized upstream PolyForm-Noncommercial-1.0.0.md
    # https://github.com/polyformproject/polyform-licenses/tree/1.0.0
    reference = "5a8c01b594ed382352228ff35852cfd03575600027949beceff63c6c10dd3677"
    for license_path in (root / "LICENSE", component / "LICENSE"):
        terms = " ".join(license_path.read_text(encoding="utf-8").split()).encode()
        if hashlib.sha256(terms).hexdigest() != reference:
            raise ValueError(f"PolyForm Noncommercial 1.0.0 text differs: {license_path}")
    if not (component / "NOTICE").read_text(encoding="utf-8").startswith("Required Notice: Copyright"):
        raise ValueError("Missing required PolyForm copyright notice")
    manifest = json.loads((component / "manifest.json").read_text(encoding="utf-8"))
    metadata = json.loads((root / "hacs.json").read_text(encoding="utf-8"))
    version = manifest.get("version")
    if (
        manifest.get("domain") != component.name
        or not isinstance(version, str)
        or not SEMVER.fullmatch(version)
    ):
        raise ValueError("Invalid manifest domain or semantic version")
    assignments = {
        node.targets[0].id: node.value.value
        for node in ast.parse((component / "const.py").read_text(encoding="utf-8")).body
        if isinstance(node, ast.Assign)
        and isinstance(node.targets[0], ast.Name)
        and isinstance(node.value, ast.Constant)
    }
    if assignments.get("DOMAIN") != component.name or assignments.get("VERSION") != version:
        raise ValueError("const.py and manifest.json disagree")
    if metadata.get("name") != manifest.get("name") or not SEMVER.fullmatch(
        str(metadata.get("homeassistant"))
    ):
        raise ValueError("Invalid hacs.json project name or minimum Home Assistant version")
    for folder in ("translations", "speech", "www"):
        fields = [
            text_fields(json.loads((component / folder / f"{language}.json").read_text(encoding="utf-8")))
            for language in ("de", "en")
        ]
        if fields[0] != fields[1]:
            raise ValueError(f"German and English keys or placeholders differ in {folder}")
    return sources


def write_archive(sources, target):
    """Write deterministic files at the archive root, without overwriting an existing file."""
    with ZipFile(target, "x", ZIP_DEFLATED) as archive:
        for name, path in sorted(sources.items()):
            info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | 0o644) << 16
            archive.writestr(info, path.read_bytes(), compress_type=ZIP_DEFLATED)


def check_archive(sources, target):
    """Verify every file, including the workflow, against the source tree without extracting it."""
    with ZipFile(target) as archive:
        seen = set()
        for item in archive.infolist():
            name = item.filename
            if name in seen or name not in sources or stat.S_ISLNK(item.external_attr >> 16):
                raise ValueError(f"Unexpected or duplicate archive entry: {name}")
            seen.add(name)
            path = sources[name]
            if item.file_size != path.stat().st_size or archive.read(item) != path.read_bytes():
                raise ValueError(f"Different file contents: {name}")
        if missing := sorted(sources.keys() - seen):
            raise ValueError(f"Missing archive file: {missing[0]}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--archive", type=Path, help="verify an existing source ZIP")
    action.add_argument("--build", type=Path, help="create and verify a new source ZIP")
    args = parser.parse_args()
    try:
        sources = source_files(ROOT)
        with tempfile.TemporaryDirectory() as work:
            target = args.archive or args.build or Path(work, "source.zip")
            if args.archive is None:
                write_archive(sources, target)
            check_archive(sources, target)
    except (OSError, ValueError, BadZipFile) as exc:
        parser.exit(1, f"Package check failed: {exc}\n")
    print(f"Verified {len(sources)} repository files including workflow, component and DE/EN catalogs.")


if __name__ == "__main__":
    main()
