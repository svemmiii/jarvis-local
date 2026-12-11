"""Private store validation, compatibility and corruption recovery."""

import json

import pytest
from homeassistant.exceptions import HomeAssistantError

from custom_components.friday_local.model import Grant, Rejected
from custom_components.friday_local.storage import Database, decode_payload, permitted_log, read_snapshot

USER = "b" * 32
IDENTITY = "a" * 64
REVISION = "f" * 32
JOB_ID = "e" * 32
KEY = "friday_local.test"


def grant(**changes):
    return {"identity": IDENTITY, "level": 2, "shared": 1, "role": "", "fresh_minutes": 30, **changes}


def job(**changes):
    return {
        "owner": USER,
        "origin": "assist:text",
        "kind": "timer",
        "status": "active",
        "due": 300.0,
        "name": "Fixture",
        "language": "de",
        "created": 100.0,
        "destination": "mobile_app_fixture",
        **changes,
    }


def snapshot(**changes):
    return {"grants": {}, "jobs": {}, "override": {}, "revision": REVISION, **changes}


def write(path, payload):
    raw = json.dumps({"key": KEY, "version": 1, "minor_version": 1, "data": payload}).encode()
    path.write_bytes(raw)
    return raw


def test_beta_switch_grants_require_new_classification():
    raw = snapshot(grants={key: grant(shared=2) for key in ("light.a", "fan.a", "switch.a")})
    grants, *_ = decode_payload(raw)
    assert grants["light.a"] == Grant(IDENTITY, 2, 2, purpose="lighting")
    assert grants["fan.a"] == grants["switch.a"] == Grant(IDENTITY, 1, 1)
    raw["grants"]["fan.a"]["purpose"] = "comfort_fan"
    assert decode_payload(raw)[0]["fan.a"].level == 2


@pytest.mark.parametrize(
    "data",
    [
        snapshot(revision=""),
        snapshot(grants={"light.ok": grant(level=True)}),
        snapshot(grants={"light.ok": grant(identity="123")}),
        snapshot(grants={"switch.ok": grant(role="wildcard")}),
        snapshot(grants={"switch.ok": grant(purpose="medical")}),
        snapshot(grants={"light.ok": grant(fresh_minutes=0)}),
        snapshot(grants={"sensor.bad": grant()}),
        snapshot(jobs={JOB_ID: job(due=float("nan"))}),
        snapshot(jobs={JOB_ID: job(created=False)}),
        snapshot(jobs={JOB_ID: job(status="uncertain")}),
        snapshot(jobs={JOB_ID: job(kind="task")}),
        snapshot(jobs={JOB_ID: job(scope="satellite")}),
        snapshot(jobs={JOB_ID: job(destination="notify.all")}),
        snapshot(jobs={JOB_ID: job(private_voice="yes")}),
        snapshot(jobs={JOB_ID: job(status="paused", due=None, left=-2)}),
        snapshot(jobs={JOB_ID: job(kind="reminder", status="arrival", due=300.0)}),
        snapshot(jobs={JOB_ID: job(extra_field=True)}),
        snapshot(jobs={JOB_ID: job(name="x" * 257)}),
        snapshot(override={"state": "away", "since": 200, "until": 100}),
        snapshot(
            presence_log={
                "source_id": "person.fixture",
                "identity": IDENTITY,
                "last_confirmed": 500,
                "evidence_id": "device_tracker.phone",
            }
        ),
        snapshot(presence_log={"source_id": "manual", "identity": "bad", "last_confirmed": 500}),
    ],
)
def test_corrupt_file_is_retained(tmp_path, data):
    path = tmp_path / "store"
    original = write(path, data)
    with pytest.raises(HomeAssistantError):
        read_snapshot(path, KEY)
    assert path.read_bytes() == original and list(tmp_path.iterdir()) == [path]


@pytest.mark.parametrize("raw", [b'{"version":1,', b'{"key":"a","key":"b"}', b"[]"])
def test_unreadable_or_ambiguous_envelope_stays_in_place(tmp_path, raw):
    path = tmp_path / "store"
    path.write_bytes(raw)
    with pytest.raises(HomeAssistantError):
        read_snapshot(path, KEY)
    assert path.read_bytes() == raw


def test_shared_timer_and_presence_evidence():
    speaker = "assist_satellite.fixture"
    j = job(
        scope="satellite",
        owner="sat:" + speaker,
        origin="sat:" + speaker,
        service_user=USER,
        voice=True,
        private_voice=False,
        speaker=speaker,
        speaker_identity=IDENTITY,
        area="Room",
    )
    gps = "device_tracker.p"
    log = {
        "source_id": "person.p",
        "identity": IDENTITY,
        "last_confirmed": 100.0,
        "evidence_id": gps,
        "evidence_identity": IDENTITY,
    }
    data = snapshot(
        jobs={JOB_ID: j},
        grants={"person.p": grant(level=1, shared=0, role="gps"), gps: grant(level=1, shared=0)},
        presence_log=log,
    )
    grants, jobs, _, saved = decode_payload(data)
    assert jobs[JOB_ID] == j and saved == log
    del grants[gps]
    assert permitted_log(saved, grants) == {}
    manual = {"source_id": "manual", "identity": IDENTITY, "last_confirmed": 100.0}
    assert permitted_log(manual, {}) == manual


@pytest.mark.asyncio
async def test_failed_validation_keeps_last_committed_revision(installed):
    hass, entry, _ = installed
    db = entry.runtime_data.db
    async with db.lock:
        await db.commit(override={"state": "present", "since": 1, "until": 100})
        old = db.revision
        with pytest.raises(Rejected, match="disk"):
            await db.commit(jobs={JOB_ID: job(due=True)})
        assert db.revision == old and not db.jobs and db.override["until"] == 100
    reopened = Database(hass, entry.entry_id)
    await reopened.load()
    assert reopened.revision == old and reopened.override == db.override and not reopened.jobs
