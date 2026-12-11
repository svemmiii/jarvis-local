"""The exact review utterances through the parser and the public Home Assistant entry point."""

from time import time

import pytest
from homeassistant.auth.const import GROUP_ID_USER
from homeassistant.components import conversation
from homeassistant.core import Context
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from test_household import create, grant, say

from custom_components.friday_local.bindings import pin
from custom_components.friday_local.delivery import deliver
from custom_components.friday_local.intents import clean
from custom_components.friday_local.model import Rejected
from custom_components.friday_local.schedule import new_timer


@pytest.mark.parametrize(
    ("line", "name", "duration"),
    [
        ("Stelle einen Timer für mein Baguette für 7 Minuten", "baguette", 420),
        ("Stelle einen Baguette-Timer für sieben Minuten.", "baguette", 420),
        ("Stelle einen Timer für 40 Sekunden", "Timer", 40),
        ("Stelle einen Timer für zwanzig Minuten", "Timer", 1200),
        ("Stelle einen Timer für eine halbe Stunde", "Timer", 1800),
        ("Timer für anderthalb Stunden", "Timer", 5400),
        ("Timer für 1,5 Minuten", "Timer", 90),
        ("Timer für zwei Stunden und dreißig Minuten", "Timer", 9000),
        ("Timer für drei Minuten und dreißig Sekunden", "Timer", 210),
        ("Timer für vierundzwanzig Minuten", "Timer", 1440),
        ("Timer für einhundertfünf Sekunden", "Timer", 105),
        ("Set a timer for my baguette for seven minutes", "baguette", 420),
        ("Set a timer for half an hour", "Timer", 1800),
        ("Set a timer for two and a half hours", "Timer", 9000),
        ("Set a timer for twenty-one minutes and forty seconds", "Timer", 1300),
        ("Set a timer for an hour and a half", "Timer", 5400),
        ("Set a timer for a quarter of an hour", "Timer", 900),
        ("Timer für eine Viertelstunde", "Timer", 900),
        ("Timer für zweieinhalb Stunden", "Timer", 9000),
        ("Timer für 1/2 Stunde", "Timer", 1800),
        ("Timer für eine Dreiviertelstunde", "Timer", 2700),
        ("Timer für zwei Komma fünf Minuten", "Timer", 150),
        ("Set a timer for one point five minutes", "Timer", 90),
    ],
)
def test_review_durations(line, name, duration):
    assert new_timer(line, clean(line), 100) == (name, 100 + duration, "active")


@pytest.mark.parametrize(
    "line",
    [
        "Stelle einen Timer für −5 Minuten",
        "Timer für minus fünf Minuten",
        "Timer für - 3 Minuten",
        "Timer für drei Minuten oder vier Stunden",
        "Timer für 367 Tage",
        "Timer für zwei Minuten und lösche den Timer",
        "Timer für 2 Minuten und −1 Sekunde",
        "Set a timer for zero seconds",
    ],
)
def test_invalid_timer_does_not_create_a_job(line):
    with pytest.raises(Rejected):
        new_timer(line, clean(line), 0)


async def test_exact_baguette_dialog_through_assist(installed):
    hass, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(jobs=True, private_notify="mobile_app_review")

    async def phone(call):
        raise AssertionError("this future timer should not expire")

    hass.services.async_register("notify", "mobile_app_review", phone)
    reply, cid = await say(hass, entry, user.id, "Stelle einen Timer für mein Baguette für 7 Minuten")
    assert "gespeichert" in reply
    key, job = next(iter(rt.db.jobs.items()))
    assert job["name"] == "Baguette" and abs(job["due"] - job["created"] - 420) < 1
    await say(hass, entry, user.id, "Stelle einen Reis-Timer für zwanzig Minuten.", cid)
    reply, cid = await say(hass, entry, user.id, "Wie lange braucht mein Baguette noch?", cid)
    assert "Baguette" in reply and "7 Minuten" in reply
    reply, cid = await say(hass, entry, user.id, "Verlängere ihn um zwei Minuten.", cid)
    assert "aktualisiert" in reply and abs(rt.db.jobs[key]["due"] - job["due"] - 120) < 1
    reply, cid = await say(hass, entry, user.id, "Mach den Timer aus, FRIDAY.", cid)
    assert "aktualisiert" in reply and [j["name"] for j in rt.db.jobs.values()] == ["Reis"]
    assert rt.provider.calls == 0


def satellite(hass, entry, room):
    dev = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id, identifiers={("fixture", room)}
    )
    sid = create(hass, "assist_satellite", room, room, room, value="idle", attrs={"supported_features": 1})
    er.async_get(hass).async_update_entity(sid, device_id=dev.id)
    return sid, dev.id


async def converse(hass, entry, uid, line, *, cid=None, device=None, sat=None):
    eid = er.async_get(hass).async_get_entity_id("conversation", "friday_local", entry.entry_id)
    return await conversation.async_converse(
        hass, line, cid, Context(user_id=uid), "de", eid, device_id=device, satellite_id=sat
    )


async def test_room_scope_timer_and_followup_limits(installed, monkeypatch):
    hass, entry, owner = installed
    rt = entry.runtime_data
    guest = await hass.auth.async_create_user("Room service", group_ids=[GROUP_ID_USER])
    a, da = satellite(hass, entry, "kitchen")
    b, db = satellite(hass, entry, "bath")
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [a])
    await grant(rt, owner.id, [b])
    rt.settings.update(
        guest_user=guest.id,
        satellite=a,
        satellite_identity=pin(rt, a, "assist_satellite")["identity"],
        satellite_device_id=da,
        extra_satellite_pins={b: pin(rt, b, "assist_satellite")},
        shared_timers=True,
        room_timers=True,
        voice_delivery=True,
        voice_followup=True,
        private_notify="mobile_app_review",
    )
    heard = []

    async def record(call):
        heard.append((call.domain, call.data))

    hass.services.async_register("assist_satellite", "announce", record)
    hass.services.async_register("notify", "mobile_app_review", record)
    ans = await converse(
        hass, entry, None, "Stelle einen Timer für mein Baguette für 7 Minuten", device=da, sat=a
    )
    assert ans.continue_conversation, (ans.response.speech, rt.last_error, rt.counts)
    key, job = next(iter(rt.db.jobs.items()))
    assert job["origin"] == "sat:" + a and job["room_group"]
    # A guest on another configured device may manage this group timer without gaining owner rights.
    ans = await converse(hass, entry, guest.id, "Wie lange braucht mein Baguette noch?", device=db, sat=b)
    assert "7 Minuten" in ans.response.speech["plain"]["speech"]
    rt.settings["room_timers"] = False
    ans = await converse(hass, entry, guest.id, "Wie lange braucht mein Baguette noch?", device=db, sat=b)
    assert "7 Minuten" not in ans.response.speech["plain"]["speech"]
    rt.settings["room_timers"] = True
    monkeypatch.setattr(rt.presence, "update", lambda: None)
    for presence, reason, rest, age, route in [
        ("probably_present", "router", "awake", 3600, "assist_satellite"),
        ("unknown", "no_evidence", "unknown", 420, "assist_satellite"),
        ("unknown", "no_evidence", "awake", 1900, "notify"),
        ("unknown", "conflict", "awake", 420, "notify"),
        ("probably_away", "router", "awake", 420, "notify"),
        ("away", "manual", "awake", 420, "notify"),
        ("present", "gps", "asleep", 420, "notify"),
    ]:
        rt.presence.state, rt.presence.reason, rt.presence.rest = presence, reason, rest
        assert await deliver(rt, key, {**job, "created": time() - age}) == "submitted"
        assert heard[-1][0] == route
        if route == "assist_satellite":
            assert heard[-1][1]["entity_id"] == a and "baguette" not in heard[-1][1]["message"].casefold()
    for k in range(10):
        ans = await converse(
            hass, entry, guest.id, "Hey FRIDAY", device=db, sat=b, cid=ans.conversation_id if k else None
        )
        assert ans.continue_conversation == (k < 9)
    ans = await converse(hass, entry, guest.id, "Danke", device=da, sat=a)
    assert not ans.continue_conversation
    reply = await converse(
        hass, entry, guest.id, "Mach den Timer im Kitchen aus, FRIDAY.", device=db, sat=b
    )
    assert "aktualisiert" in reply.response.speech["plain"]["speech"] and key not in rt.db.jobs


async def test_owner_topic_transfer_and_duplicate_dialogs(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data
    key = create(hass, "sensor", "co2", "CO2", "Wohnzimmer", "carbon_dioxide", "ppm", "733")
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [key])
    rt.settings["handoff"] = True

    def ask(text, device):
        return converse(hass, entry, owner.id, text, device=device)

    assert (
        "733"
        in (await ask("Wie hoch ist das CO2 im Wohnzimmer?", "mobile_a")).response.speech["plain"]["speech"]
    )
    assert "733" in (await ask("Und in ppm?", "mobile_b")).response.speech["plain"]["speech"]
    await ask("Wie hoch ist das CO2 im Wohnzimmer?", "mobile_c")
    assert "733" not in (await ask("Und in ppm?", "mobile_d")).response.speech["plain"]["speech"]
    await grant(rt, owner.id, [key], "revoke")
    assert "733" not in (await ask("Und in ppm?", "mobile_a")).response.speech["plain"]["speech"]


async def test_sensor_followup_expiry_and_stop_on_verified_voice(installed):
    from time import monotonic

    hass, entry, owner = installed
    rt = entry.runtime_data
    guest = await hass.auth.async_create_user("Voice", group_ids=[GROUP_ID_USER])
    sid, device = satellite(hass, entry, "hall")
    sensor = create(hass, "sensor", "co2", "CO2", "Wohnzimmer", "carbon_dioxide", "ppm", "789")
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [sensor])
    await grant(rt, owner.id, [sensor], "share_read")
    rt.settings.update(
        guest_user=guest.id,
        satellite=sid,
        satellite_device_id=device,
        satellite_identity=pin(rt, sid, "assist_satellite")["identity"],
        voice_followup=True,
    )
    first = await converse(hass, entry, None, "Wie hoch ist das CO2 im Wohnzimmer?", device=device, sat=sid)
    assert first.continue_conversation and "789" in first.response.speech["plain"]["speech"]
    cid = first.conversation_id
    sess = rt.dialogs.sessions[("sat:" + sid, "sat:" + sid, cid)]
    assert 8 <= sess.voice_until - monotonic() <= 10
    second = await converse(hass, entry, None, "Und in ppm?", cid=cid, device=device, sat=sid)
    assert "789" in second.response.speech["plain"]["speech"]
    sess.voice_until = monotonic() - 1
    late = await converse(hass, entry, None, "Und in ppm?", cid=cid, device=device, sat=sid)
    assert "789" not in late.response.speech["plain"]["speech"]
    sess.started = monotonic() - 121
    ended = await converse(hass, entry, None, "Hey Friday", cid=cid, device=device, sat=sid)
    assert not ended.continue_conversation
    end = await converse(hass, entry, None, "Das war alles", cid=cid, device=device, sat=sid)
    assert not end.continue_conversation


async def test_low_memory_reduces_optional_buffers_and_preserves_a_local_query(installed, monkeypatch):
    from custom_components.friday_local import resources

    hass, entry, owner = installed
    rt = entry.runtime_data
    rt.settings["resource_guard"] = True
    rt.traces.extend((0, {"duration_ms": 0}) for _ in range(25))
    sample = resources.Snapshot(200 * resources.MIB, 200_000_000, None)
    monkeypatch.setattr(resources, "read_headroom", lambda _: sample)
    assert (await say(hass, entry, owner.id, "Hey Friday"))[0]
    if rt.resources.pending:
        await rt.resources.pending
    assert len(rt.traces) <= 4 and rt.resources.report()["block_reasons"] == ["ram"]
    with pytest.raises(Rejected, match="resources_low"):
        await rt.resources.before_generate()
    assert rt.provider.calls == 0
