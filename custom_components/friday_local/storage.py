"""Versioned private storage. Critical acknowledgments wait for a verified atomic write."""

import asyncio
import json
import math
import re
from collections import Counter
from dataclasses import asdict
from pathlib import Path
from uuid import uuid4

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.storage import Store

from .access import PURPOSES
from .const import MAX_INDEX, MAX_JOBS, ROLES
from .model import Grant, Rejected

ENTITY = re.compile(r"[a-z0-9_]+\.[a-z0-9_]+")
SPEAKER = re.compile(r"assist_satellite\.[a-z0-9_]+")
USER = re.compile(r"(?:[a-fA-F0-9]{32}|[0-9A-HJKMNP-TV-Z]{26})")
DIGEST = re.compile(r"[a-f0-9]{64}")
UUID = re.compile(r"[a-f0-9]{32}")
PHONE = re.compile(r"mobile_app_[a-z0-9_]+")
TERMINAL = {"submitted", "uncertain", "undelivered"}
JOB_FIELDS = {"kind", "owner", "name", "due", "status", "language", "origin", "created"}
JOB_EXTRAS = {
    "destination",
    "destination_identity",
    "delivery_via",
    "delivery_reason",
    "local_only",
    "left",
    "ended",
    "scope",
    "room_group",
    "local_interaction",
    "speaker",
    "speaker_identity",
    "private_voice",
    "voice",
    "quiet_level",
    "quiet_player",
    "quiet_identity",
    "service_user",
    "area",
}
PAYLOAD_BYTES = 8_000_000
FILE_BYTES = 16_000_000  # On-disk HA indentation can expand the bounded 8 MB payload.


def valid(condition):
    if not condition:
        raise ValueError("Invalid FRIDAY data")


def text(value, limit, pattern=None, *, empty=False):
    return (
        isinstance(value, str)
        and (empty or bool(value))
        and len(value) <= limit
        and len(value.encode("utf-8")) <= limit
        and (pattern is None or bool(pattern.fullmatch(value)))
    )


def number(value, maximum=253_402_300_799):
    return type(value) in (float, int) and math.isfinite(value) and 0 <= value <= maximum


def shape(value, required, optional=()):
    return isinstance(value, dict) and set(required) <= value.keys() <= set(required).union(optional)


def read_grant(key, raw):
    valid(
        text(key, 255, ENTITY)
        and shape(
            raw,
            {"identity", "level", "shared", "role", "fresh_minutes"},
            {"purpose", "alias", "room", "evidence", "block_bulk", "rule", "function"},
        )
    )
    level, shared = raw["level"], raw["shared"]
    valid(type(level) is int and type(shared) is int and 0 <= shared <= level <= 2)
    valid(text(raw["identity"], 64, DIGEST) and type(raw["role"]) is str and raw["role"] in ("", *ROLES))
    valid(
        type(raw["fresh_minutes"]) is int
        and 1 <= raw["fresh_minutes"] <= 1440
        and (not raw["role"] or level >= 1)
    )
    domain = key.split(".", 1)[0]
    purpose = raw.get("purpose", "")
    if "purpose" not in raw and level == 2:
        # Beta already required the administrator to confirm manual use. Only the
        # light domain also identified the load's purpose unambiguously.
        if domain == "light":
            purpose = "lighting"
        elif domain in ("fan", "switch"):
            level, shared = 1, min(shared, 1)
    valid(purpose in PURPOSES.get(domain, ()) if level == 2 else purpose == "")
    function = raw.get("function", "")
    valid(
        not function
        and function == ""
        or domain == "switch"
        and level >= 1
        and function in PURPOSES["switch"]
        and (level < 2 or function == purpose)
    )
    alias, room, proof = (raw.get(k, "") for k in ("alias", "room", "evidence"))
    valid(
        all(isinstance(v, str) and len(v) <= 64 for v in (alias, room))
        and isinstance(proof, str)
        and (bool(alias or room) == bool(proof))
        and (not proof or text(proof, 64, DIGEST))
    )
    blocked = raw.get("block_bulk", False)
    valid(type(blocked) is bool and (not blocked or level == 0))
    rule = raw.get("rule", "")
    valid(rule in {"", "allow", "deny", "read_only", "inherit"})
    valid(rule != "deny" or blocked)
    valid(rule != "read_only" or level == 1)
    return Grant(
        raw["identity"],
        level,
        shared,
        raw["role"],
        raw["fresh_minutes"],
        purpose,
        alias,
        room,
        proof,
        blocked,
        rule,
        function,
    )


def validate_job(key, j):
    valid(text(key, 32, UUID) and shape(j, JOB_FIELDS, JOB_EXTRAS))
    valid(j["kind"] in MAX_JOBS and j["language"] in ("de", "en"))
    valid(text(j["name"], 256) and text(j["origin"], 320) and number(j["created"]))
    status = j["status"]
    valid(status in {"active", "paused", "arrival", *TERMINAL})
    if status == "paused":
        valid(j["kind"] == "timer" and j["due"] is None and number(j.get("left"), 366 * 86400))
    elif status == "arrival":
        valid(j["kind"] == "reminder" and j["due"] is None)
    else:
        valid(number(j["due"]))
    if "left" in j:
        valid(number(j["left"], 366 * 86400))
    valid(number(j.get("ended")) if status in TERMINAL else "ended" not in j)
    destination = j.get("destination", "")
    valid(destination == "" or text(destination, 255, PHONE))
    if "destination_identity" in j:
        valid(bool(destination) and text(j["destination_identity"], 64, DIGEST))
    if "delivery_via" in j or "delivery_reason" in j:
        via, reason = j.get("delivery_via"), j.get("delivery_reason")
        valid(status in TERMINAL and type(via) is str and type(reason) is str)
        valid(
            (
                status == "submitted"
                and (via, reason) in {("private", ""), ("speaker", ""), ("private", "fallback")}
            )
            or (status == "uncertain" and via in {"private", "speaker"} and reason == "unconfirmed")
            or (
                status == "undelivered"
                and via == "none"
                and reason
                in {
                    "revoked",
                    "local_only",
                    "changed",
                    "voice_unavailable",
                    "verify_account",
                    "no_destination",
                    "notify_missing",
                    "duplicate_target",
                    "choose_target",
                }
            )
        )
        valid(via != "private" or bool(destination))
        valid(via != "speaker" or j.get("voice") is True)
    scope = j.get("scope", "owner")
    valid(scope in ("owner", "satellite", "personal"))
    if "local_interaction" in j:
        valid(scope == "satellite" and type(j["local_interaction"]) is bool)
    if "room_group" in j:
        valid(scope == "satellite" and text(j["room_group"], 64, DIGEST))
    voice = j.get("private_voice", False)
    valid(
        type(voice) is bool
        and type(j.get("voice", False)) is bool
        and text(j.get("area", ""), 255, empty=True)
    )
    speaker, identity = j.get("speaker", ""), j.get("speaker_identity", "")
    valid((speaker == identity == "") or (text(speaker, 255, SPEAKER) and text(identity, 64, DIGEST)))
    if voice or j.get("voice"):
        valid(bool(speaker))
    quiet_level = j.get("quiet_level", 0)
    quiet_player = j.get("quiet_player", "")
    quiet_identity = j.get("quiet_identity", "")
    valid(type(quiet_level) is int and quiet_level in {0, 5, 10, 15, 20})
    if quiet_level:
        valid(
            j["kind"] == "timer"
            and bool(speaker)
            and text(quiet_player, 255, ENTITY)
            and quiet_player.startswith("media_player.")
            and text(quiet_identity, 64, DIGEST)
        )
    else:
        valid(quiet_player == quiet_identity == "")
    if "local_only" in j:
        valid(
            j["local_only"] is True
            and scope in {"personal", "owner"}
            and j["kind"] == "timer"
            and not destination
            and not speaker
            and not voice
            and not j.get("voice")
        )
    if scope == "personal":
        valid(
            not speaker
            and not voice
            and not j.get("voice")
            and (bool(j.get("destination")) or j.get("local_only") is True)
            and j["status"] != "arrival"
            and j.get("service_user") == j["owner"]
        )
    if scope == "satellite":
        valid(
            bool(speaker)
            and j["owner"] == "sat:" + speaker
            and j["kind"] == "timer"
            and text(j.get("service_user"), 40, USER)
        )
    else:
        valid(text(j["owner"], 40, USER) and j.get("service_user", j["owner"]) == j["owner"])


def validate_jobs(jobs):
    valid(isinstance(jobs, dict) and len(jobs) <= 1300)
    by_owner = Counter()
    by_kind = Counter()
    for key, job in jobs.items():
        validate_job(key, job)
        if job["status"] not in TERMINAL:
            by_owner[job["owner"], job["kind"]] += 1
            by_kind[job["kind"]] += 1
    valid(all(n <= MAX_JOBS[kind] for (_, kind), n in by_owner.items()))
    valid(by_kind["timer"] <= 256 and by_kind["reminder"] <= 1000)


def validate_override(data):
    valid(
        data == {}
        or (
            shape(data, {"state", "since", "until"})
            and data["state"] in ("present", "away")
            and number(data["since"])
            and number(data["until"])
            and data["until"] > data["since"]
        )
    )


def validate_log(data):
    if data == {}:
        return
    valid(shape(data, {"last_confirmed", "source_id", "identity"}, {"evidence_id", "evidence_identity"}))
    valid(number(data["last_confirmed"]) and text(data["identity"], 64, DIGEST))
    valid(data["source_id"] == "manual" or text(data["source_id"], 255, ENTITY))
    valid(("evidence_id" in data) == ("evidence_identity" in data))
    if "evidence_id" in data:
        valid(
            data["source_id"].startswith("person.")
            and text(data["evidence_id"], 255, ENTITY)
            and data["evidence_id"].startswith("device_tracker.")
            and text(data["evidence_identity"], 64, DIGEST)
        )


def permitted_log(data, grants):
    if not data or data["source_id"] == "manual":
        return data
    source = grants.get(data["source_id"])
    if not source or source.identity != data["identity"] or source.level < 1 or source.role != "gps":
        return {}
    if "evidence_id" in data:
        evidence = grants.get(data["evidence_id"])
        if not evidence or evidence.identity != data["evidence_identity"] or evidence.level < 1:
            return {}
    return data


def decode_payload(data):
    valid(shape(data, {"revision", "grants", "jobs", "override"}, {"presence_log"}))
    valid(
        text(data["revision"], 32, UUID)
        and isinstance(data["grants"], dict)
        and len(data["grants"]) <= MAX_INDEX
    )
    grants = {k: read_grant(k, g) for k, g in data["grants"].items()}
    validate_jobs(data["jobs"])
    validate_override(data["override"])
    presence_log = data.get("presence_log", {})
    validate_log(presence_log)
    return grants, data["jobs"], data["override"], permitted_log(presence_log, grants)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        valid(key not in result)
        result[key] = value
    return result


def read_snapshot(path, key):
    """Read only our file. Failed parsing leaves every byte at the original path."""
    try:
        try:
            stream = Path(path).open("rb")
        except FileNotFoundError:
            return None
        with stream:
            raw = stream.read(FILE_BYTES + 1)
        valid(len(raw) <= FILE_BYTES)
        record = json.loads(raw, object_pairs_hook=unique_object)
        valid(shape(record, {"version", "key", "data"}, {"minor_version"}))
        valid(type(record["version"]) is int and record["version"] == 1 and record["key"] == key)
        minor = record.get("minor_version", 1)
        valid(type(minor) is int and minor == 1)
        data = record["data"]
        grants, jobs, override, presence = decode_payload(data)
        return grants, jobs, override, presence, data["revision"], len(raw)
    except (ValueError, TypeError, KeyError, OverflowError, OSError, RecursionError) as err:
        raise HomeAssistantError("Invalid or unreadable FRIDAY store; original retained") from err


def verify(path, revision):
    try:
        with Path(path).open("rb") as stream:
            raw = stream.read(FILE_BYTES + 1)
        return len(raw) if len(raw) <= FILE_BYTES and json.loads(raw)["data"]["revision"] == revision else 0
    except OSError, ValueError, KeyError, TypeError, RecursionError:
        return 0


class Database:
    def __init__(self, hass, entry_id):
        self.hass = hass
        self.store = Store(
            hass,
            1,
            f"friday_local.{entry_id}",
            private=True,
            atomic_writes=True,
            serialize_in_event_loop=False,
        )
        self.lock = asyncio.Lock()
        self.grants: dict[str, Grant] = {}
        self.granted_count = 0
        self.presence_keys = ()
        self.has_aliases = False
        self.jobs: dict[str, dict] = {}
        self.override: dict = {}
        self.presence_log: dict = {}
        self.revision = ""
        self.bytes = 0
        self.writing_grants = False

    async def load(self):
        # Reading the documented private Store path avoids HA's invalid-JSON
        # recovery renaming a file containing unfinished timers or grants.
        snapshot = await self.hass.async_add_executor_job(read_snapshot, self.store.path, self.store.key)
        if snapshot is not None:
            self.grants, self.jobs, self.override, self.presence_log, self.revision, self.bytes = snapshot
            self.index_grants()

    def index_grants(self):
        """Only immutable summary data. Never retain actor permissions or live readings."""
        self.granted_count = sum(g.level > 0 for g in self.grants.values())
        self.has_aliases = any(g.alias for g in self.grants.values())
        self.presence_keys = tuple(
            k for k, g in self.grants.items() if g.role in {"gps", "router", "sleep", "dnd"}
        )

    async def commit(self, *, grants=None, jobs=None, override=None, presence_log=None, guard=None):
        """Caller holds lock. Publish state only after the on-disk revision changes."""
        if not self.lock.locked():
            raise RuntimeError("unlocked commit")
        new_grants = self.grants if grants is None else grants
        new_jobs = self.jobs if jobs is None else jobs
        new_override = self.override if override is None else override
        new_log = self.presence_log if presence_log is None else presence_log
        revision = uuid4().hex

        def encode_snapshot():
            try:
                validate_log(new_log)
                allowed_log = permitted_log(new_log, new_grants)
                data = {
                    "revision": revision,
                    "grants": {
                        k: {
                            field: value
                            for field, value in asdict(v).items()
                            if value
                            or field not in {"alias", "room", "evidence", "block_bulk", "rule", "function"}
                        }
                        for k, v in new_grants.items()
                    },
                    "jobs": new_jobs,
                    "override": new_override,
                    "presence_log": allowed_log,
                }
                decode_payload(data)
                size = len(json.dumps(data, ensure_ascii=False, allow_nan=False).encode())
            except (TypeError, ValueError, KeyError, OverflowError, RecursionError) as err:
                raise Rejected("disk") from err
            if size > PAYLOAD_BYTES:
                raise Rejected("capacity")
            return data, allowed_log

        if grants is not None:
            self.writing_grants = True
        try:
            data, allowed_log = await self.hass.async_add_executor_job(encode_snapshot)

            async def persist():
                # Encoding may have yielded long enough for an actor or slot to expire.
                if guard:
                    guard()
                await self.store.async_save(data)
                written = await self.hass.async_add_executor_job(verify, self.store.path, revision)
                if not written:
                    raise Rejected("disk")
                self.grants, self.jobs, self.override, self.presence_log = (
                    new_grants,
                    new_jobs,
                    new_override,
                    allowed_log,
                )
                if grants is not None:
                    self.index_grants()
                self.revision, self.bytes = revision, written

            transaction = self.hass.async_create_task(persist(), "friday_local durable commit")
            try:
                await asyncio.shield(transaction)
            except asyncio.CancelledError:
                await transaction
                raise
        finally:
            self.writing_grants = False
