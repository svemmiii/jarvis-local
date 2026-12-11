"""Offline, reversible domain migration for Home Assistant. Requires Python 3.9+."""

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
from pathlib import Path

OLD, NEW = "jarvis_local", "friday_local"
MANIFEST = "migration.json"


def pack(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest() if raw is not None else None


def read(path):
    if path.is_symlink():
        raise ValueError(f"Unexpected symlink: {path.name}")
    return path.read_bytes() if path.exists() else None


def sync_directory(path):
    fd = os.open(path, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def atomic(path, data, owner=None):
    if data is None:
        path.unlink(missing_ok=True)
    else:
        fd, tmp = tempfile.mkstemp(dir=path.parent)
        try:
            with os.fdopen(fd, "wb") as stream:
                if owner is not None:
                    info = os.fstat(stream.fileno())
                    if (info.st_uid, info.st_gid) != tuple(owner):
                        os.fchown(stream.fileno(), *owner)
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(tmp, path)
        finally:
            Path(tmp).unlink(missing_ok=True)
    sync_directory(path.parent)


def brand(text, source, target):
    name = target.split("_")[0]

    def adapt(match):
        word = match[0]
        if word.isupper():
            return name.upper()
        return name.capitalize() if word[0].isupper() else name

    return re.sub(source.split("_")[0], adapt, text, flags=re.I)


def plan(root, source=OLD, target=NEW):
    storage = root / ".storage"
    if storage.is_symlink() or not storage.is_dir():
        raise ValueError("HA .storage directory missing or linked")
    if not (root / "custom_components" / target / "manifest.json").is_file():
        raise ValueError("Install the destination component before migration: " + target)
    records, changes = {}, {}

    def load(name, optional=False):
        raw = read(storage / name)
        if raw is None and optional:
            return None
        if not raw:
            raise ValueError("Required storage record missing: " + name)
        obj = json.loads(raw)
        if obj["key"] != name or not isinstance(obj["data"], dict):
            raise ValueError("Unexpected HA store format: " + name)
        records[name] = raw, obj
        return obj["data"]

    entries = load("core.config_entries")["entries"]
    old = [e for e in entries if e["domain"] == source]
    if len(old) != 1 or any(e["domain"] == target for e in entries):
        raise ValueError("Expected exactly one source config entry and no destination entry")
    entry = old[0]
    eid = entry["entry_id"]
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,80}", eid):
        raise ValueError("Invalid config entry ID")
    entry["domain"] = target
    entry["title"] = brand(entry["title"], source, target)
    names = {}
    registry = load("core.entity_registry", optional=True)
    if registry:
        entities = registry["entities"]
        occupied = {r["entity_id"] for r in entities}
        for row in [*entities, *registry.get("deleted_entities", [])]:
            if row.get("platform") != source or row.get("config_entry_id") != eid:
                continue
            row["platform"] = target
            entity = row.get("entity_id")
            if entity and (new_id := brand(entity, source, target)) != entity:
                if new_id in occupied:
                    raise ValueError("Entity ID collision: " + new_id)
                names[entity] = new_id
                row["entity_id"] = new_id
                occupied.add(new_id)
            for k in ("name", "original_name", "suggested_object_id"):
                if isinstance(row.get(k), str):
                    row[k] = brand(row[k], source, target)
    devices = load("core.device_registry", optional=True)
    if devices:
        for device in [*devices["devices"], *devices.get("deleted_devices", [])]:
            belongs = (
                device.get("config_entry_id") == eid
                or eid in device.get("config_entries", ())
                or eid in device.get("config_entries_subentries", {})
            )
            if belongs:
                if device.get("domain") == source:
                    device["domain"] = target
                for ident in device.get("identifiers", []):
                    if ident[0] == source:
                        ident[0] = target
                for k in ("name", "name_by_user", "model"):
                    if isinstance(device.get(k), str):
                        device[k] = brand(device[k], source, target)
    pipes = load("assist_pipeline.pipelines", optional=True)
    if pipes:
        for pipe in pipes["items"]:
            if not any(
                pipe.get(k) in names or pipe.get(k) == source for k in ("conversation_engine", "tts_engine")
            ):
                continue
            for k in ("conversation_engine", "tts_engine"):
                if pipe.get(k) in names:
                    pipe[k] = names[pipe[k]]
                elif pipe.get(k) == source:
                    pipe[k] = target
            if isinstance(pipe.get("name"), str):
                pipe["name"] = brand(pipe["name"], source, target)
    for name, (raw, obj) in records.items():
        if json.loads(raw) != obj:
            changes[name] = raw, pack(obj)
    old_key, new_key = source + "." + eid, target + "." + eid
    if read(storage / new_key) is not None:
        raise ValueError("Destination private store already exists")
    private = load(old_key, optional=True)
    if private is not None:
        raw, obj = records[old_key]
        obj["key"] = new_key
        if target == OLD:
            # The older grant schema has no bulk exclusion flag. Removing a
            # blocked grant preserves the denial when returning to that version.
            grants = private.get("grants", {})
            for key, grant in list(grants.items()):
                if grant.pop("block_bulk", False):
                    del grants[key]
        changes[new_key] = None, pack(obj)
        changes[old_key] = raw, None
    return changes


def restore(root, backup):
    meta = json.loads((backup / MANIFEST).read_bytes())
    if meta["root"] != str(root.resolve()):
        raise ValueError("Backup belongs to a different configuration")
    storage = root / ".storage"
    originals = {}
    for name, stamps in meta["files"].items():
        if Path(name).name != name or name in {".", ".."}:
            raise ValueError("Invalid backup filename")
        before = read(backup / name)
        if digest(before) != stamps["before"]:
            raise ValueError("Backup checksum mismatch: " + name)
        if digest(read(storage / name)) not in (stamps["before"], stamps["after"]):
            raise ValueError("HA data changed since migration; restore a coherent full HA backup: " + name)
        originals[name] = (before, stamps.get("owner"))
    for name, (raw, owner) in originals.items():
        atomic(storage / name, raw, owner)


def run(action, root, backup, stopped=False):
    root, backup = root.resolve(), backup.resolve()
    if action != "plan" and not stopped:
        raise ValueError("Stop Home Assistant, then pass --ha-stopped")
    if action == "rollback":
        restore(root, backup)
        return
    source, target = (NEW, OLD) if action == "revert" else (OLD, NEW)
    changes = plan(root, source, target)
    print("Affected storage records:", ", ".join(sorted(changes)))
    if action == "plan":
        return
    if not (root / "custom_components" / target / "__init__.py").is_file():
        raise ValueError("Incomplete destination component: " + target)
    if (root / "custom_components" / source).exists():
        raise ValueError("Move the source component outside custom_components while HA is stopped")
    backup.mkdir(mode=0o700, exist_ok=False)
    stamps = {}
    storage = root / ".storage"
    for name, (before, after) in changes.items():
        existing = storage / name
        if before is not None:
            atomic(backup / name, before)
        else:
            # The newly named private store inherits its original filesystem owner.
            existing = storage / (source + name[len(target) :])
        info = existing.stat()
        stamps[name] = {
            "before": digest(before),
            "after": digest(after),
            "owner": [info.st_uid, info.st_gid],
        }
    atomic(backup / MANIFEST, pack({"root": str(root), "files": stamps}))
    sync_directory(backup.parent)
    for name, (before, _) in changes.items():
        if read(root / ".storage" / name) != before:
            raise ValueError("Concurrent HA storage change; stop and inspect before continuing")
    try:
        for name, (_, after) in changes.items():
            atomic(storage / name, after, stamps[name]["owner"])
    except OSError:
        restore(root, backup)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("plan", "apply", "rollback", "revert"))
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--backup", type=Path)
    parser.add_argument("--ha-stopped", action="store_true")
    args = parser.parse_args()
    try:
        run(
            args.action,
            args.config,
            args.backup
            or args.config / (".friday-v012-revert" if args.action == "revert" else ".friday-v012-backup"),
            args.ha_stopped,
        )
    except (OSError, ValueError, KeyError, TypeError) as err:
        sys.exit(f"Migration stopped: {err}")


if __name__ == "__main__":
    main()
