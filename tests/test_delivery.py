"""Timer command regression and once-per-job routing across private/shared output."""

import pytest
from homeassistant.auth.const import GROUP_ID_USER
from homeassistant.core import Context
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from custom_components.friday_local.access import Actor
from custom_components.friday_local.context import Session
from custom_components.friday_local.delivery import deliver
from custom_components.friday_local.model import Rejected, words
from custom_components.friday_local.schedule import is_job_followup, new_timer, seconds


@pytest.mark.parametrize(
    ("raw", "name", "duration"),
    [
        ("Stelle einen Baguette-Timer auf +1,5 Minuten", "baguette", 90),
        ("Starte einen Timer namens Pizza für 1.25 Stunden", "pizza", 4500),
        ("Set a 2 minute pasta timer", "pasta", 120),
        ("Timer für 10 Sekunden namens Nudeln", "nudeln", 10),
        ("Baguette-Timer für sieben Minuten", "baguette", 420),
    ],
)
def test_named_timer_syntax(raw, name, duration):
    assert new_timer(raw, words(raw), 0) == (name, duration, "active")


@pytest.mark.parametrize(
    "s", ["-2 Minuten", "−1,5 Minuten", "- 2 minutes", "0.1 seconds", "--2 Minuten", "1.00002 Stunden"]
)
def test_duration_invalid(s):
    assert seconds("+\u00a01,5 minutes")[0] == 90
    with pytest.raises(Rejected):
        seconds(s)


@pytest.mark.asyncio
async def test_scoped_timer_uuid_and_ordinal(installed):
    hass, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(jobs=True, private_notify="mobile_app_fixture")

    async def phone(call):
        pass

    hass.services.async_register("notify", "mobile_app_fixture", phone)
    actor = Actor(user.id, (user,), True, False, Context(user_id=user.id), "assist:text")
    msg = rt.messages("de")
    sess = Session()
    for raw in ("Baguette-Timer für 7 Minuten", "Timer für 40 Sekunden"):
        await rt.scheduler.handle_request(actor, msg, raw, words(raw), session=sess)
    first, second = rt.db.jobs
    assert sess.ids == (second,)
    assert is_job_followup("pausiere ihn")
    await rt.scheduler.handle_request(
        actor, msg, "Pausiere ihn", "pausiere ihn", session=sess, reference=second
    )
    assert rt.db.jobs[first]["status"] == "active" and rt.db.jobs[second]["status"] == "paused"
    assert (
        await rt.scheduler.handle_request(
            actor, msg, "Welcher Timer läuft?", "wie lange hat der timer noch", session=sess
        )
    ).ask
    plan = sess.pending
    assert rt.scheduler.is_choice("der erste", plan)
    await rt.scheduler.resolve_choice(actor, msg, "der erste", "der erste", sess, plan)
    assert sess.ids == (first,)
    with pytest.raises(Rejected):
        await rt.scheduler.handle_request(
            actor,
            msg,
            "Verlängere ihn um -1,5 Minuten",
            "verlaengere ihn um 1 5 minuten",
            session=sess,
            reference=first,
        )
    remain = rt.db.jobs[first]["due"]
    await rt.scheduler.handle_request(
        actor,
        msg,
        "Verlängere ihn um 1,5 Minuten",
        "verlaengere ihn um 1 5 minuten",
        session=sess,
        reference=first,
    )
    assert abs(rt.db.jobs[first]["due"] - remain - 90) < 0.5


@pytest.mark.asyncio
async def test_voice_route_and_uncertain_send(installed, monkeypatch):
    from test_household import create, grant

    hass, entry, user = installed
    rt = entry.runtime_data
    sid = create(
        hass,
        "assist_satellite",
        "kitchen",
        "Kitchen Voice",
        "Kitchen",
        value="idle",
        attrs={"supported_features": 1},
    )
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id, identifiers={("fixture", "kitchen_voice")}
    )
    er.async_get(hass).async_update_entity(sid, device_id=device.id)
    await rt.catalog.rebuild()
    await grant(rt, user.id, [sid])
    guest = await hass.auth.async_create_user("Fixture speaker", group_ids=[GROUP_ID_USER])
    item = rt.catalog.live(sid)
    rt.settings.update(
        jobs=True,
        private_notify="mobile_app_fixture",
        shared_timers=True,
        voice_delivery=True,
        satellite=sid,
        satellite_identity=item.identity,
        satellite_device_id=device.id,
        guest_user=guest.id,
    )
    outputs = []

    async def transport(call):
        outputs.append((call.domain, call.data, call.context.user_id))

    hass.services.async_register("notify", "mobile_app_fixture", transport)
    hass.services.async_register("assist_satellite", "announce", transport)
    # Isolate output decisions from the independently tested presence evaluator.
    monkeypatch.setattr(rt.presence, "update", lambda *_: None)
    rt.presence.state, rt.presence.rest = "present", "awake"
    actor = Actor("sat:" + sid, (guest,), False, True, Context(user_id=guest.id), "sat:" + sid)
    msg = rt.messages("de")
    raw = "Baguette-Timer für 7 Minuten"
    await rt.scheduler.handle_request(actor, msg, raw, words(raw), session=Session())
    key, job = next(iter(rt.db.jobs.items()))
    assert job["owner"] == "sat:" + sid and job["scope"] == "satellite" and job["speaker"] == sid
    with pytest.raises(Rejected, match="jobs_disabled"):
        await rt.scheduler.handle_request(
            actor,
            msg,
            "Erinnere mich in 5 Minuten an private Daten",
            "erinnere mich in 5 minuten an private daten",
        )
    personal = Actor(user.id, (user,), True, False, Context(user_id=user.id), "assist:text")
    with pytest.raises(Rejected, match="no_job"):
        await rt.scheduler.handle_request(personal, msg, "Pausiere ihn", "pausiere ihn", reference=key)
    assert await deliver(rt, key, job) == "submitted"
    domain, data, uid = outputs.pop()
    assert (
        domain == "assist_satellite"
        and data["entity_id"] == sid
        and not data["preannounce"]
        and uid == guest.id
    )
    assert "baguette" not in data["message"].lower()
    for presence, rest, device_state in [
        ("present", "asleep", "idle"),
        ("probably_away", "awake", "idle"),
        ("present", "unknown", "idle"),
        ("unknown", "awake", "idle"),
        ("away", "awake", "idle"),
        ("present", "awake", "responding"),
    ]:
        rt.presence.state, rt.presence.rest = presence, rest
        hass.states.async_set(sid, device_state, {"supported_features": 1})
        assert await deliver(rt, key, job) == "submitted" and [o[0] for o in outputs] == ["notify"]
        outputs.clear()
    rt.presence.state, rt.presence.rest = "present", "awake"
    hass.states.async_set(sid, "idle", {"supported_features": 1})

    async def uncertain(call):
        outputs.append((call.domain, call.data, call.context.user_id))
        raise HomeAssistantError("audio outcome unknown")

    hass.services.async_register("assist_satellite", "announce", uncertain)
    assert await deliver(rt, key, job) == "uncertain"
    assert [o[0] for o in outputs] == ["assist_satellite"]
    outputs.clear()
    rt.settings["shared_timers"] = False
    assert await deliver(rt, key, job) == "undelivered" and not outputs


@pytest.mark.asyncio
async def test_followups_through_native_conversation(installed):
    from test_household import say

    hass, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(jobs=True, private_notify="mobile_app_fixture")

    async def phone(call):
        pass

    hass.services.async_register("notify", "mobile_app_fixture", phone)
    first, cid = await say(hass, entry, user.id, "Timer für 40 Sekunden")
    assert "gespeichert" in first
    second, cid = await say(hass, entry, user.id, "Starte einen Timer namens Pizza für +1,5 Minuten", cid)
    assert "gespeichert" in second
    assert "aktualisiert" in (await say(hass, entry, user.id, "Pausiere ihn", cid))[0]
    assert [j["status"] for j in rt.db.jobs.values()] == ["active", "paused"]
    assert "1 Minute und 30 Sekunden" in (await say(hass, entry, user.id, "Wie lange noch?", cid))[0]
    assert "mehrere" in (await say(hass, entry, user.id, "Beende den Timer", cid))[0]
    assert "aktualisiert" in (await say(hass, entry, user.id, "der erste", cid))[0]
    assert len(rt.db.jobs) == 1 and next(iter(rt.db.jobs.values()))["status"] == "paused"
    assert rt.provider.calls == 0


def test_quiet_recordings_have_the_declared_signal_peaks():
    import array
    import sys
    import wave
    from pathlib import Path

    root = Path(__file__).resolve().parents[1] / "custom_components" / "friday_local" / "www" / "timers"
    for language in ("de", "en"):
        for level in (5, 10, 15, 20):
            with wave.open(str(root / f"{language}-{level}.wav"), "rb") as stream:
                assert (
                    stream.getframerate() == 22050
                    and stream.getsampwidth() == 2
                    and stream.getnchannels() == 1
                )
                assert 1 < stream.getnframes() / stream.getframerate() < 2
                amplitude = array.array("h", stream.readframes(stream.getnframes()))
                if sys.byteorder != "little":
                    amplitude.byteswap()
                assert abs(max(abs(a) for a in amplitude) - 32767 * level / 100) < 1


@pytest.mark.asyncio
async def test_quiet_clip_uses_bound_player_without_changing_volume(installed, monkeypatch):
    from test_household import create, grant

    hass, entry, user = installed
    rt = entry.runtime_data
    sid = create(
        hass,
        "assist_satellite",
        "office",
        "Bound satellite",
        "Office",
        value="idle",
        attrs={"supported_features": 1},
    )
    player = create(
        hass, "media_player", "office", "Bound player", "Office", value="idle", attrs={"volume_level": 0.78}
    )
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id, identifiers={("fixture", "office_voice")}
    )
    for eid in (sid, player):
        er.async_get(hass).async_update_entity(eid, device_id=device.id)
    await rt.catalog.rebuild()
    for eid in (sid, player):
        await grant(rt, user.id, [eid])
    rt.settings.update(
        jobs=True,
        voice_delivery=True,
        satellite=sid,
        satellite_identity=rt.catalog.live(sid).identity,
        satellite_device_id=device.id,
        quiet_player=player,
        quiet_player_identity=rt.catalog.live(player).identity,
        quiet_timer_level=15.0,
        private_notify="mobile_app_fixture",
    )
    events = []

    async def transport(call):
        events.append((call.domain, dict(call.data)))

    hass.services.async_register("notify", "mobile_app_fixture", transport)
    hass.services.async_register("assist_satellite", "announce", transport)
    actor = Actor(user.id, (user,), True, False, Context(user_id=user.id), "assist:text")
    raw = "Timer für 40 Sekunden"
    await rt.scheduler.handle_request(actor, rt.messages("de"), raw, words(raw), session=Session())
    key, job = next(iter(rt.db.jobs.items()))
    monkeypatch.setattr(rt.presence, "update", lambda *_: None)
    rt.presence.state, rt.presence.rest = "present", "quiet"
    assert job["quiet_level"] == 15 and job["quiet_identity"] == rt.catalog.live(player).identity
    for new_level, effective in [(20, 15), (10.0, 10)]:
        rt.settings["quiet_timer_level"] = new_level
        assert await deliver(rt, key, job) == "submitted"
        assert events.pop() == (
            "assist_satellite",
            {
                "entity_id": sid,
                "media_id": f"/friday_local_assets/timers/de-{effective}.wav",
                "preannounce": False,
            },
        )
    hass.states.async_set(player, "playing", {"volume_level": 0.37})
    assert await deliver(rt, key, job) == "submitted" and events.pop()[0] == "notify"
    assert hass.states.get(player).attributes["volume_level"] == 0.37
    hass.states.async_set(player, "idle", {"volume_level": 0.55})
    rt.settings["quiet_timer_level"] = 0
    assert await deliver(rt, key, job) == "submitted" and events.pop()[0] == "notify"
    rt.settings["quiet_timer_level"] = 5
    await grant(rt, user.id, [player], "revoke")
    assert await deliver(rt, key, job) == "submitted" and events.pop()[0] == "notify"


def test_calendar_reminders_and_malformed_commands():
    from datetime import UTC, datetime

    from custom_components.friday_local.schedule import choice_key, new_reminder

    now = datetime(2026, 8, 24, 21, tzinfo=UTC).timestamp()
    expected = datetime(2026, 8, 25, 7, 45, tzinfo=UTC).timestamp()
    raw = "Erinnere mich morgen um 7:45 an den Schlüssel"
    assert new_reminder(raw, words(raw), UTC, now) == ("den Schlüssel", expected, "active")
    for raw, reason in [
        ("Wann soll ich mich erinnern?", "unsupported"),
        ("Erinnere mich morgen beim Frühstück", "duration"),
        ("Erinnere mich morgen um 28:90 an den Schlüssel", "duration"),
        ("Remind me 5 seconds to check the time", "duration"),
    ]:
        with pytest.raises(Rejected, match=reason):
            new_reminder(raw, words(raw), UTC, now)
    for raw in [
        "Wie funktioniert ein Timer für 4 Minuten",
        "Unbekannter Befehl für 4 Minuten",
        "Stelle einen Pizza-Timer auf 4 Minuten und danach noch einen",
        "Stelle einen Timer namens Pizza für 4 Minuten namens Nudeln",
        "Stelle einen Timer neben 4 Minuten",
    ]:
        with pytest.raises(Rejected):
            new_timer(raw, words(raw), now)
    choices = [("one", "Pizza"), ("two", "Pizza"), ("three", "Ofen")]
    assert choice_key("Pizza", choices) is None
    assert choice_key("ofen", choices) == "three"


@pytest.mark.asyncio
async def test_arrival_reminder_receipt_and_pruning(installed, monkeypatch):
    from time import time

    hass, entry, owner = installed
    rt = entry.runtime_data
    actor = Actor(owner.id, (owner,), True, False, Context(user_id=owner.id), "assist:text")
    rt.settings.update(jobs=True, private_notify="mobile_app_fixture", presence_enabled=False)
    sends = []

    async def phone(call):
        sends.append(call.data["message"])

    hass.services.async_register("notify", "mobile_app_fixture", phone)
    msg = rt.messages("de")
    raw = "Erinnere mich bei meiner nächsten Heimkehr an den Schlüssel"
    with pytest.raises(Rejected, match="no_sensor"):
        await rt.scheduler.handle_request(actor, msg, raw, words(raw))
    rt.settings["presence_enabled"] = True
    await rt.scheduler.handle_request(actor, msg, raw, words(raw))
    key = next(iter(rt.db.jobs))
    assert rt.db.jobs[key]["status"] == "arrival"
    with pytest.raises(Rejected, match="job_state"):
        await rt.scheduler.handle_request(actor, msg, "Pausiere sie", "pausiere sie", reference=key)
    assert (await rt.scheduler.handle_request(actor, msg, "Status Erinnerung", "status erinnerung")).text
    assert (
        "Schlüssel"
        in (await rt.scheduler.handle_request(actor, msg, "Liste Erinnerungen", "liste erinnerungen")).text
    )
    rt.presence.state = "away"
    rt.scheduler.arrive()
    await rt.scheduler.arrival_task
    assert rt.db.jobs[key]["status"] == "arrival" and not sends
    rt.presence.state = "present"
    rt.scheduler.arrive()
    rt.scheduler.arrive()
    await rt.scheduler.arrival_task
    assert rt.db.jobs[key]["status"] == "active"
    rt.scheduler.fire()
    await rt.scheduler.worker
    assert rt.db.jobs[key]["status"] == "submitted" and len(sends) == 1
    assert (
        "Schlüssel"
        in (
            await rt.scheduler.handle_request(actor, msg, "Erinnerung Quittungen", "erinnerung quittungen")
        ).text
    )
    with pytest.raises(Rejected, match="no_job"):
        await rt.scheduler.handle_request(actor, msg, "Wie lange noch", "wie lange noch", reference=key)
    async with rt.db.lock:
        await rt.db.commit(jobs={key: dict(rt.db.jobs[key], ended=time() - 8 * 86400)})
    await rt.scheduler.drain()
    assert not rt.db.jobs and len(sends) == 1


@pytest.mark.asyncio
async def test_timer_followup_bounds_and_stale_choice(installed, monkeypatch):
    from custom_components.friday_local.schedule import MAX_JOBS

    hass, entry, owner = installed
    rt = entry.runtime_data
    rt.settings.update(jobs=True)
    actor = Actor(owner.id, (owner,), True, False, Context(user_id=owner.id), "assist:text")
    sess, msg = Session(), rt.messages("en")

    async def command(raw, *, key=None, session=sess):
        return await rt.scheduler.handle_request(
            actor, msg, raw, words(raw), session=session, reference=key
        )

    with pytest.raises(Rejected, match="no_notify"):
        await command("Set a 2 minute pasta timer")

    async def phone(call):
        pass

    rt.settings["private_notify"] = "mobile_app_fixture"
    hass.services.async_register("notify", "mobile_app_fixture", phone)
    await command("Set a 2 minute pasta timer")
    first = sess.ids[0]
    await command("Setze einen Timer für 30 Sekunden")
    second = sess.ids[0]
    with pytest.raises(Rejected, match="name_job"):
        await command("Pause the timer", session=None)
    assert (await command("Pause the timer")).ask and sess.pending
    pending = sess.pending
    with pytest.raises(Rejected, match="no_job"):
        await rt.scheduler.resolve_choice(actor, msg, "nobody", "nobody", sess, pending)
    assert (await command("Wie viel Restzeit", key=second)).text
    await command("Pause it", key=second)
    await command("Shorten it by 4 seconds", key=second)
    assert 25 < rt.db.jobs[second]["left"] <= 26
    await command("Resume it", key=second)
    for raw, reason in [
        ("Resume it", "job_state"),
        ("Delete it?", "unsupported"),
        ("Extend it by 4 seconds and more", "unsupported"),
        ("Extend it 4 seconds", "duration"),
        ("Extend it by 31622400 seconds", "duration"),
        ("Surprise", "unsupported"),
    ]:
        with pytest.raises(Rejected, match=reason):
            await command(raw, key=second)
    with pytest.raises(Rejected, match="no_job"):
        await command("Pause the unknown timer")
    with pytest.raises(Rejected, match="job_name"):
        await command("Remind me in two hours to " + "x" * 257)
    monkeypatch.setitem(MAX_JOBS, "timer", 2)
    with pytest.raises(Rejected, match="capacity"):
        await command("Timer für 10 Sekunden")
    await command("Mach den Pasta Timer aus")
    await command("Set a 2 minute pasta timer")
    assert first not in rt.db.jobs
    with pytest.raises(Rejected, match="no_job"):
        await rt.scheduler.resolve_choice(actor, msg, "pasta", "pasta", sess, pending)


@pytest.mark.asyncio
async def test_due_job_remains_unclaimed_on_storage_failure(installed, monkeypatch):
    from time import time

    hass, entry, owner = installed
    rt = entry.runtime_data
    rt.settings.update(jobs=True, private_notify="mobile_app_fixture")
    sends = []

    async def phone(call):
        sends.append(call.service)

    hass.services.async_register("notify", "mobile_app_fixture", phone)
    actor = Actor(owner.id, (owner,), True, False, Context(user_id=owner.id), "assist:text")
    await rt.scheduler.handle_request(
        actor, rt.messages("en"), "Timer for 5 minutes", "timer for 5 minutes"
    )
    key, job = next(iter(rt.db.jobs.items()))
    async with rt.db.lock:
        await rt.db.commit(jobs={key: dict(job, due=time() - 5)})

    async def disk_error(**kwargs):
        raise OSError("unavailable")

    with monkeypatch.context() as patch:
        patch.setattr(rt.db, "commit", disk_error)
        await rt.scheduler.drain()
    assert rt.db.jobs[key]["status"] == "active" and not sends and rt.scheduler.retry_after > time()
    await rt.scheduler.drain()
    assert rt.db.jobs[key]["status"] == "submitted" and len(sends) == 1
