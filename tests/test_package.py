"""Verify the shipped source archive, language contracts and release metadata."""

import json
import shutil
from zipfile import ZipFile

import pytest

from tools.check_package import ROOT, check_archive, source_files, write_archive


def test_source_archive_matches_repository(tmp_path):
    files = source_files(ROOT)
    target = tmp_path / "source.zip"
    write_archive(files, target)
    check_archive(files, target)
    with ZipFile(target) as archive:
        assert set(archive.namelist()) == files.keys()
        assert ".github/workflows/validate.yml" in archive.namelist()
    with pytest.raises(FileExistsError):
        write_archive(files, target)


@pytest.mark.parametrize("issue", ["missing", "extra", "modified", "wrapped"])
def test_archive_rejects_mismatches(tmp_path, issue):
    source = tmp_path / "README.md"
    source.write_text("test")
    files = {"README.md": source}
    target = tmp_path / "mismatch.zip"
    with ZipFile(target, "w") as archive:
        if issue != "missing":
            archive.writestr(
                "source/README.md" if issue == "wrapped" else "README.md",
                "oops" if issue == "modified" else "test",
            )
        if issue == "extra":
            archive.writestr("../outside", "")
    with pytest.raises(ValueError):
        check_archive(files, target)


@pytest.mark.parametrize(
    "issue", ["semver", "const", "keys", "placeholders", "root_license", "shipped_license", "notice"]
)
def test_source_rejects_inconsistent_contracts(tmp_path, issue):
    for name, source in source_files(ROOT).items():
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    component = tmp_path / "custom_components/jarvis_local"
    if issue in {"root_license", "shipped_license", "notice"}:
        path = {
            "root_license": tmp_path / "LICENSE",
            "shipped_license": component / "LICENSE",
            "notice": component / "NOTICE",
        }[issue]
        path.write_text("changed")
        with pytest.raises(ValueError, match="PolyForm"):
            source_files(tmp_path)
        return
    if issue in {"semver", "const"}:
        path = component / "manifest.json"
        data = json.loads(path.read_text())
        data["version"] = "1.02.0" if issue == "semver" else "200.0.0"
    else:
        path = component / "speech/en.json"
        data = json.loads(path.read_text())
        if issue == "keys":
            del data["turned_on"]
        else:
            data["turned_on"] = "Turned on {unexpected}."
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError):
        source_files(tmp_path)
