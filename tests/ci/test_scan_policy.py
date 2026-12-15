"""The repository ZIP must retain the same narrowly scoped history checks as Git."""

import re
from zipfile import ZipFile

from tools.check_package import ROOT, source_files, write_archive


def test_archive_keeps_commit_specific_scan_policy(tmp_path):
    sources = source_files(ROOT)
    names = (".gitleaks.toml", ".gitleaksignore")
    target = tmp_path / "policy.zip"
    write_archive({name: sources[name] for name in names}, target)
    with ZipFile(target) as archive:
        for name in names:
            assert archive.read(name) == (ROOT / name).read_bytes()
        lines = archive.read(".gitleaksignore").decode("utf-8").splitlines()
    entries = [s for s in lines if s and not s.startswith("#")]
    assert entries and len(entries) == len(set(entries))
    for entry in entries:
        assert re.fullmatch(r"[a-f0-9]{40}:[^:*?]+:[a-z0-9-]+:[1-9][0-9]*", entry)
