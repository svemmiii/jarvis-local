"""Offline transitions between both HA domains, including a live-data downgrade."""

import json
from unittest.mock import patch

import pytest

from tools import migrate_domain as mig


def component(root, domain):
    target = root / "custom_components" / domain
    target.mkdir(parents=True)
    (target / "manifest.json").write_text(json.dumps({"domain": domain}))
    (target / "__init__.py").touch()
    return target


def record(root, key, data):
    path = root / ".storage" / key
    path.write_bytes(mig.pack({"version": 1, "key": key, "data": data}))
    return path


def snapshot(root):
    return {f.name: f.read_bytes() for f in (root / ".storage").iterdir()}


@pytest.fixture
def old_home(tmp_path):
    root, eid = tmp_path / "config", "entry_01"
    component(root, mig.NEW)
    (root / ".storage").mkdir()
    with_data = {"owner": "account", "token": "synthetic-credential"}
    old_entity = "conversation.jarvis_local"
    record(
        root,
        "core.config_entries",
        {
            "entries": [
                {
                    "domain": mig.OLD,
                    "entry_id": eid,
                    "title": "JARVIS Local",
                    "data": with_data,
                    "options": {"presence_enabled": True, "local_model": "local", "formality": 77},
                },
                {"domain": "other", "entry_id": "unrelated", "title": "Other", "data": {}},
            ]
        },
    )
    record(
        root,
        "core.entity_registry",
        {
            "entities": [
                {"platform": mig.OLD, "config_entry_id": eid, "entity_id": old_entity, "unique_id": eid},
                {"platform": "other", "config_entry_id": "unrelated", "entity_id": "light.fixture"},
            ]
        },
    )
    record(
        root,
        "core.device_registry",
        {
            "devices": [
                {
                    "config_entries": [eid],
                    "name": "JARVIS Local",
                    "identifiers": [[mig.OLD, eid], ["other", "abc"]],
                }
            ]
        },
    )
    record(
        root,
        "assist_pipeline.pipelines",
        {
            "items": [
                {"name": "JARVIS", "conversation_engine": old_entity, "tts_engine": "tts.piper"},
                {"name": "Jarvis Film", "conversation_engine": "conversation.home_assistant"},
            ]
        },
    )
    record(
        root,
        mig.OLD + "." + eid,
        {
            "grants": {"sensor.air": {"identity": "same", "alias": "Luft"}},
            "jobs": [{"id": "T", "due": 29}],
            "presence": {"last_confirmed": "home"},
        },
    )
    return root, eid


def test_restore_is_byte_exact_and_never_overwrites_changed_data(old_home):
    root, eid = old_home
    backup = root.parent / "rollback"
    before = snapshot(root)
    mig.run("plan", root, backup)
    assert snapshot(root) == before and not backup.exists()
    with pytest.raises(ValueError, match="Stop Home Assistant"):
        mig.run("apply", root, backup)
    mig.run("apply", root, backup, True)

    def data(key):
        return json.loads((root / ".storage" / key).read_bytes())["data"]

    entry = data("core.config_entries")["entries"][0]
    assert (entry["domain"], entry["entry_id"], entry["data"]["token"], entry["options"]["formality"]) == (
        mig.NEW,
        eid,
        "synthetic-credential",
        77,
    )
    assert data("core.entity_registry")["entities"][0]["unique_id"] == eid
    assert data("core.device_registry")["devices"][0]["identifiers"][0] == [mig.NEW, eid]
    pipes = data("assist_pipeline.pipelines")["items"]
    assert (
        pipes[0]["conversation_engine"] == "conversation.friday_local" and pipes[1]["name"] == "Jarvis Film"
    )
    key = mig.NEW + "." + eid
    old_private = json.loads(before[mig.OLD + "." + eid])["data"]
    assert data(key) == old_private
    assert (backup.stat().st_mode & 0o077) == 0
    assert all(not f.stat().st_mode & 0o077 for f in backup.iterdir())
    migrated = snapshot(root)
    with pytest.raises(ValueError, match="exactly one"):
        mig.run("apply", root, backup, True)
    record(root, key, {**old_private, "jobs": []})
    with pytest.raises(ValueError, match="changed since"):
        mig.run("rollback", root, backup, True)
    (root / ".storage" / key).write_bytes(migrated[key])
    mig.run("rollback", root, backup, True)
    assert snapshot(root) == before


def test_reverse_after_runtime_changes_preserves_jobs_and_implicit_denials(old_home):
    root, eid = old_home
    mig.run("apply", root, root.parent / "before", True)
    key = mig.NEW + "." + eid
    data = json.loads((root / ".storage" / key).read_bytes())["data"]
    data["jobs"] = []
    data["grants"]["light.private"] = {"identity": "same", "level": 0, "block_bulk": True}
    record(root, key, data)
    (root / "custom_components" / mig.NEW).rename(root / "friday-retired")
    component(root, mig.OLD)
    mig.run("revert", root, root.parent / "revert-backup", True)
    old = json.loads((root / ".storage" / (mig.OLD + "." + eid)).read_bytes())["data"]
    assert old["jobs"] == [] and list(old["grants"]) == ["sensor.air"]
    assert not (root / ".storage" / key).exists()


def test_collision_and_interrupted_writes(old_home):
    root, eid = old_home
    before = snapshot(root)
    legacy = component(root, mig.OLD)
    backup = root.parent / "journal"
    with pytest.raises(ValueError, match="source component"):
        mig.run("apply", root, backup, True)
    legacy.rename(root / "legacy")
    record(root, mig.NEW + "." + eid, {})
    with pytest.raises(ValueError, match="already exists"):
        mig.run("apply", root, backup, True)
    (root / ".storage" / (mig.NEW + "." + eid)).unlink()
    writes = 0
    original = mig.atomic

    def fail_once(path, raw, owner=None):
        nonlocal writes
        if path.parent == root / ".storage":
            writes += 1
            if writes == 3:
                raise OSError("injected write failure")
        original(path, raw, owner)

    with patch.object(mig, "atomic", fail_once), pytest.raises(OSError):
        mig.run("apply", root, backup, True)
    assert snapshot(root) == before
