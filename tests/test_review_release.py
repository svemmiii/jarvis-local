"""Regression tests for the final 0.1.0 review, including public HA calls and persisted options."""

import asyncio
from datetime import datetime
from unittest.mock import AsyncMock
from zoneinfo import ZoneInfo

import pytest
from homeassistant.auth.const import GROUP_ID_USER
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from test_history import payload
from test_household import create, grant, say
from test_options import menu
from test_revision_timers import converse, satellite

from custom_components.friday_local.bindings import pin
from custom_components.friday_local.intents import clean
from custom_components.friday_local.model import Rejected
from custom_components.friday_local.schedule import new_timer


@pytest.mark.parametrize(
    ("lang", "line", "seconds", "name"),
    [
        ("de", "Timer für 1.000 Sekunden", 1000, "Timer"),
        ("de", "Timer für 1 000 Sekunden", 1000, "Timer"),
        ("de", "Timer für 1\u202f234\u202f567 Sekunden", 1234567, "Timer"),
        ("de", "Timer für +1\u00a0234,5 Sekunden", 1234.5, "Timer"),
        ("de", "Timer für 1 Stunde und 0 Minuten", 3600, "Timer"),
        ("de", "Timer für null Stunden und zwei Minuten", 120, "Timer"),
        ("de", "Timer für 5 Minuten, bitte?", 300, "Timer"),
        ("en", "Timer for 5 minutes, please?", 300, "Timer"),
        ("en", "Set a timer for 1 234.5 seconds", 1234.5, "Timer"),
        ("en", "Set a timer for one hour and zero minutes", 3600, "Timer"),
        ("en", "Set a timer for 1.00 seconds", 1, "Timer"),
        ("de", "Timer für 1,00 Sekunden", 1, "Timer"),
        ("de", "Timer für 1.234.567 Sekunden", 1234567, "Timer"),
        ("de", "Timer für +1.234,5 Sekunden", 1234.5, "Timer"),
        ("de", "Timer für 1,000 Sekunden", 1, "Timer"),
        ("de", "Timer für 1,5 Minuten", 90, "Timer"),
        ("de", "Timer für 0,125 Minuten", 7.5, "Timer"),
        ("de", "Stelle bitte einen Timer für 7 Minuten", 420, "Timer"),
        ("de", "Timer für 10 Sekunden, bitte", 10, "Timer"),
        ("de", "Kannst du einen Timer für 7 Minuten stellen?", 420, "Timer"),
        ("de", "Könnten Sie bitte einen Timer für mein Baguette für +1,5 Minuten setzen?", 90, "baguette"),
        ("de", "Timer für 10 Sekunden namens Bitte", 10, "bitte"),
        ("de", "Stelle einen Timer namens Bitte für 10 Sekunden", 10, "bitte"),
        ("de", "Timer namens Baguette für 10 Sekunden, bitte", 10, "baguette"),
        ("de", "Okay, FRIDAY, kannst du bitte einen Timer für 10 Sekunden stellen?", 10, "Timer"),
        ("en", "Set a timer for 1,000 seconds", 1000, "Timer"),
        ("en", "Set a timer for 1.000 seconds", 1, "Timer"),
        ("en", "Could you please set a timer for 1,234.50 seconds?", 1234.5, "Timer"),
        ("en", "Set a timer for 1,234,567 seconds, please", 1234567, "Timer"),
        ("en", "Could you start a timer for seven minutes, please?", 420, "Timer"),
    ],
)
def test_review_timer_language(lang, line, seconds, name):
    assert new_timer(line, clean(line), 100, lang) == (name, 100 + seconds, "active")


@pytest.mark.parametrize(
    ("lang", "line"),
    [
        ("de", "Timer für 1.00.000 Sekunden"),
        ("de", "Timer für 1.00 Sekunden"),
        ("en", "Set a timer for 1,00 seconds"),
        ("de", "Timer für 1 00 001 Sekunden"),
        ("de", "Timer für 1.000 000 Sekunden"),
        ("de", "Timer für 0 Stunden und 0 Minuten"),
        ("de", "Timer für 1 Stunde und −0 Minuten"),
        ("de", "Timer für −1 000 Sekunden"),
        ("de", "Timer für 0 005 Sekunden"),
        ("de", "Timer für 1 Stunde und 0 Stunden"),
        ("de", "Ist der Timer für 5 Minuten, bitte?"),
        ("de", "Timer für fünf Minuten oder zehn Minuten, bitte?"),
        ("de", "Timer für 1,234.50 Sekunden"),
        ("de", "Timer für 1.000.000.000 Sekunden"),
        ("de", "Timer für 1,2345 Minuten"),
        ("de", "Kannst du einen Timer für −1.000 Sekunden stellen?"),
        ("de", "Kannst du einen Timer für 00.000 Sekunden stellen?"),
        ("de", "Kannst du mir sagen, ob ein Timer für 7 Minuten läuft?"),
        ("de", "Soll ich einen Timer für 7 Minuten stellen?"),
        ("de", "Stelle einen Timer für 7 Minuten, FRIDAY?"),
        ("de", "Timer für 7 Minuten?"),
        ("de", "Timer für 7 Minuten, oder?"),
        ("de", "Kannst du einen Timer für 7 Minuten oder 8 Minuten stellen?"),
        ("de", "Kannst du einen Timer für 7 Minuten stellen und das Licht ausschalten?"),
        ("de", "Stelle bitte keinen Timer für 7 Minuten"),
        ("de", "Stelle einen Timer namens Brot und schalte das Küchenlicht aus für 7 Minuten"),
        ("en", "Set a timer for 1.000,25 seconds"),
        ("en", "Set a timer for 1,00,000 seconds"),
        ("en", "Could you tell me whether a timer is set for 7 minutes?"),
        ("en", "Could you please set a timer for -1,000 seconds?"),
    ],
)
def test_review_ambiguous_timer(lang, line):
    with pytest.raises(Rejected):
        new_timer(line, clean(line), 100, lang)


@pytest.mark.parametrize("lang", ["de", "en"])
async def test_duration_through_assist_for_all_job_paths(installed, lang):
    hass, entry, owner = installed
    rt = entry.runtime_data
    rt.settings.update(language=lang, jobs=True, private_notify="mobile_app_review")
    hass.services.async_register("notify", "mobile_app_review", AsyncMock())
    lines = (
        [
            "Kannst du einen Timer für 1.000 Sekunden stellen?",
            "Verlängere ihn um 1.250 Sekunden",
            "Verkürze ihn um 1,5 Minuten",
            "Erinnere mich in 1.500 Sekunden an Tee",
        ]
        if lang == "de"
        else [
            "Could you set a timer for 1,000 seconds?",
            "Extend it by 1,250 seconds",
            "Shorten it by 1.5 minutes",
            "Remind me in 1,500 seconds to make tea",
        ]
    )
    _, cid = await say(hass, entry, owner.id, lines[0])
    key, job = next(iter(rt.db.jobs.items()))
    created = job["created"]
    for ix, expected in enumerate((1000, 2250, 2160)):
        if ix:
            await say(hass, entry, owner.id, lines[ix], cid)
        assert abs(rt.db.jobs[key]["due"] - created - expected) < 1 and job["name"] == "Timer"
    await say(hass, entry, owner.id, lines[3], cid)
    (reminder,) = [j for j in rt.db.jobs.values() if j["kind"] == "reminder"]
    assert abs(reminder["due"] - reminder["created"] - 1500) < 1
    assert rt.provider.calls == rt.paid.calls == 0


async def test_unclear_time_requests_a_complete_new_instruction(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data
    rt.settings.update(jobs=True, private_notify="mobile_app_review")
    hass.services.async_register("notify", "mobile_app_review", AsyncMock())
    request = await converse(hass, entry, owner.id, "Timer für 1.00 Sekunden")
    assert request.continue_conversation
    assert "ausgeschriebener Zahl" in request.response.speech["plain"]["speech"]
    assert not rt.db.jobs
    cid = request.conversation_id
    await say(hass, entry, owner.id, "Ja", cid)
    assert not rt.db.jobs
    await say(hass, entry, owner.id, "Stelle einen Brot-Timer für tausend Sekunden", cid)
    key, job = next(iter(rt.db.jobs.items()))
    assert job["name"] == "Brot" and abs(job["due"] - job["created"] - 1000) < 1
    await say(hass, entry, owner.id, "Verlängere den Brot-Timer um 1.00 Minuten", cid)
    assert rt.db.jobs[key] == job
    await say(hass, entry, owner.id, "Erinnere mich in 1.00 Stunden an Tee", cid)
    assert len(rt.db.jobs) == 1
    await say(hass, entry, owner.id, "Timer für 5 Minuten, bitte?", cid)
    (added,) = [j for k, j in rt.db.jobs.items() if k != key]
    assert added["name"] == "Timer" and abs(added["due"] - added["created"] - 300) < 1
    assert rt.provider.calls == rt.paid.calls == 0


async def test_reminder_uses_home_assistants_current_time_zone(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data
    rt.settings.update(jobs=True, private_notify="mobile_app_review")
    hass.services.async_register("notify", "mobile_app_review", AsyncMock())
    for name in ("Europe/Berlin", "America/Los_Angeles"):
        await hass.config.async_set_time_zone(name)
        await say(hass, entry, owner.id, "Erinnere mich morgen um 18:00 an Tee")
        job = list(rt.db.jobs.values())[-1]
        local = datetime.fromtimestamp(job["due"], ZoneInfo(name))
        assert (local.hour, local.minute) == (18, 0)
    assert len({j["due"] for j in rt.db.jobs.values()}) == 2


@pytest.mark.parametrize("suffix", ["?", ""])
async def test_room_followup_needs_explicit_intent(installed, suffix):
    hass, entry, owner = installed
    rt = entry.runtime_data
    first = create(hass, "light", "living_lamp", "Wohnlicht", "Wohnzimmer", value="on")
    second = create(hass, "light", "kitchen_lamp", "Küchenlicht", "Küche", value="on")
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [first, second], "control")
    calls = []

    async def device(call):
        calls.append(call.data["entity_id"])
        hass.states.async_set(call.data["entity_id"], "off", context=call.context)

    hass.services.async_register("light", "turn_off", device)

    async def ask(cid=None):
        hass.states.async_set(first, "on")  # Each case must require a new dispatch.
        _, cid = await say(hass, entry, owner.id, "Schalte das Licht im Wohnzimmer aus.", cid)
        prompt, _ = await say(hass, entry, owner.id, "Und die Küche" + suffix, cid)
        assert "Küche" in prompt and "Zustand" in prompt and "ausschalten" in prompt
        return cid

    cid = await ask()
    assert calls == [first] and hass.states.get(second).state == "on"
    await say(hass, entry, owner.id, "Ja", cid)
    await say(hass, entry, owner.id, "Auch ausschalten?", cid)
    await converse(hass, entry, owner.id, "Auch ausschalten", cid=cid, device="another")
    assert calls == [first]
    hass.states.async_set(second, "off")
    result, _ = await say(hass, entry, owner.id, "Nur den Zustand", cid)
    assert "Küchenlicht" in result and "aus" in result and calls == [first]
    hass.states.async_set(second, "on")
    cid = await ask()
    await say(hass, entry, owner.id, "Schalte es dort auch aus" if suffix else "Ebenfalls ausschalten", cid)
    assert calls == [first, first, second] and hass.states.get(second).state == "off"
    cid = await ask()
    await grant(rt, owner.id, [second], "read_only")
    await say(hass, entry, owner.id, "Auch ausschalten", cid)
    assert calls[-1] == first and len(calls) == 4


@pytest.mark.parametrize(
    ("lang", "formal", "lead"), [("en", True, "Would you"), ("de", False, "Möchtest du")]
)
async def test_room_prompt_language_expiry_and_cancel(installed, lang, formal, lead):
    hass, entry, owner = installed
    rt = entry.runtime_data
    rt.settings.update(language=lang, formal=formal)
    ids = [create(hass, "light", room, room + " lamp", room) for room in ("Kitchen", "Hall")]
    await rt.catalog.rebuild()
    await grant(rt, owner.id, ids, "control")
    calls = []

    async def device(call):
        calls.append(call.data["entity_id"])
        hass.states.async_set(call.data["entity_id"], "on")

    hass.services.async_register("light", "turn_on", device)
    for answer in ("No", "Switch it on too"):
        hass.states.async_set(ids[1], "off")
        _, cid = await say(hass, entry, owner.id, "Switch on the light in the Hall")
        prompt, _ = await say(hass, entry, owner.id, "And the Kitchen?", cid)
        assert prompt.startswith(lead)
        if answer != "No":
            rt.dialogs.sessions[(owner.id, "assist:text", cid)].pending["expires"] = 0
        await say(hass, entry, owner.id, answer, cid)
    assert calls == [ids[1], ids[1]]


@pytest.mark.parametrize("change", ["registry", "revoke", "saving"])
async def test_concurrent_target_change_requires_a_new_request(installed, monkeypatch, change):
    from custom_components.friday_local import router

    hass, entry, owner = installed
    rt = entry.runtime_data
    lamp = create(hass, "light", "scope_lamp", "Leselampe", "Büro")
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [lamp], "control")
    service = AsyncMock()
    hass.services.async_register("light", "turn_on", service)
    matched, resume = asyncio.Event(), asyncio.Event()
    resolve = router.target_matches

    async def hold(target, items, grants):
        hits = await resolve(target, items, grants)
        matched.set()
        await resume.wait()
        return hits

    monkeypatch.setattr(router, "target_matches", hold)
    task = asyncio.create_task(say(hass, entry, owner.id, "Schalte die Leselampe ein"))
    await asyncio.wait_for(matched.wait(), timeout=3)
    if change == "registry":
        er.async_get(hass).async_update_entity(lamp, name="Anderes Gerät")
        await asyncio.sleep(0)
    elif change == "revoke":
        await grant(rt, owner.id, [lamp], "revoke")
    else:
        rt.db.writing_grants = True
    resume.set()
    speech, _ = await task
    rt.db.writing_grants = False
    assert speech == rt.messages("de").say("targets_changed")
    service.assert_not_awaited()


async def test_questions_cannot_confirm_pending_writes(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data
    lamps = [create(hass, "light", "lamp_" + area, "Lampe", area) for area in ("Flur", "Bad")]
    await rt.catalog.rebuild()
    await grant(rt, owner.id, lamps, "control")
    switch = AsyncMock()
    hass.services.async_register("light", "turn_on", switch)
    _, cid = await say(hass, entry, owner.id, "Schalte die Lampe an")
    await say(hass, entry, owner.id, "Flur?", cid)
    switch.assert_not_awaited()
    rt.settings.update(jobs=True, private_notify="mobile_app_review")
    hass.services.async_register("notify", "mobile_app_review", AsyncMock())
    for name in ("Brot", "Reis"):
        await say(hass, entry, owner.id, f"Stelle einen {name}-Timer für zehn Minuten")
    _, cid = await say(hass, entry, owner.id, "Lösche den Timer")
    await say(hass, entry, owner.id, "Den ersten?", cid)
    assert len(rt.db.jobs) == 2


async def test_voice_wake_via_options_and_scoped_service(installed, monkeypatch):
    hass, entry, owner = installed
    manager = hass.config_entries.options
    base = "http://127.0.0.1:19871/v1"
    guest = await hass.auth.async_create_user("Bound guest", group_ids=[GROUP_ID_USER])
    other_guest = await hass.auth.async_create_user("Other guest", group_ids=[GROUP_ID_USER])
    system = await hass.auth.async_create_system_user("Internal pipeline without device permissions")
    primary, da = satellite(hass, entry, "kitchen")
    other, db = satellite(hass, entry, "hall")
    script = create(hass, "script", "wake", "Start OlliteRT")
    replacement = create(hass, "script", "replacement", "Replacement")
    hass.config_entries.async_update_entry(
        entry, options={**entry.options, "cold": True, "local_url": base, "local_model": "local"}
    )

    async def configure(step, values):
        result = await manager.async_configure(await menu(hass, entry, step), values)
        await hass.async_block_till_done()
        return result

    assert (await configure("profiles", {"guest_user": guest.id, "satellite": primary}))[
        "type"
    ] == "create_entry"
    options = {"start_script": script, "extra_satellites": [other]}
    assert (await configure("devices", options))["type"] == "create_entry"
    invalid = await configure("devices", {**options, "extra_satellites": [], "wake_devices": [other]})
    assert invalid["errors"]["base"] == "wake_device_binding"
    manager.async_abort(invalid["flow_id"])
    starts = []

    async def wake(call):
        starts.append((call.context.user_id, dict(call.data)))

    hass.services.async_register("script", "turn_on", wake)

    async def request(uid, satellite_id, device_id, *, keep_cooldown=False):
        rt = entry.runtime_data
        rt.provider.last_activity = None
        rt.provider.blocked_until = 0
        if not keep_cooldown:
            rt.provider.next_wake = 0
        rt.provider.cold_state = AsyncMock(side_effect=[Rejected("offline"), "ready"])
        rt.provider.health_supported = False  # This fixture implements chat only.
        rt.provider.request = AsyncMock(return_value=payload("Rund 8849 Meter."))
        return await converse(
            hass, entry, uid, "Wie hoch ist der Mount Everest?", device=device_id, sat=satellite_id
        )

    await request(None, primary, da)
    assert not starts
    assert (await configure("devices", {**options, "wake_devices": [primary]}))["type"] == "create_entry"
    assert list(entry.options["wake_grants"]) == [primary]
    for uid, sid, did in [
        (None, other, db),
        (guest.id, primary, da),
        (owner.id, primary, da),
        (other_guest.id, primary, da),
        (system.id, primary, da),
        (None, primary, db),
    ]:
        await request(uid, sid, did)
    assert not starts
    with monkeypatch.context() as patch:
        original = type(guest.permissions).check_entity
        patch.setattr(
            type(guest.permissions),
            "check_entity",
            lambda p, eid, policy: False if eid == script else original(p, eid, policy),
        )
        await request(None, primary, da)
    assert not starts
    answer = await request(None, primary, da)
    assert answer.response.speech["plain"]["speech"] == "Rund 8849 Meter."
    assert starts == [(guest.id, {"entity_id": script})]
    rt = entry.runtime_data
    assert rt.provider.next_wake > 0 and rt.paid.calls == 0 and not rt.settings["shared_timers"]

    async def uncertain(call):
        await wake(call)
        raise HomeAssistantError("Acknowledgement unavailable")

    hass.services.async_register("script", "turn_on", uncertain)
    await request(None, primary, da)
    await request(None, primary, da, keep_cooldown=True)
    assert starts == [(guest.id, {"entity_id": script})] * 2
    # A new script in the same form does not inherit the devices selected for the old script.
    await configure("devices", {**options, "start_script": replacement, "wake_devices": [primary]})
    assert not entry.options["wake_grants"]
    await configure("devices", {**options, "wake_devices": [primary]})
    await configure("profiles", {"guest_user": other_guest.id, "satellite": primary})
    await configure("profiles", {"guest_user": guest.id, "satellite": primary})
    assert not entry.options["wake_grants"]
    await configure("devices", {**options, "wake_devices": [primary]})
    rt = entry.runtime_data
    rt.settings["local_url"] = "http://127.0.0.1:19873/v1"
    await request(None, primary, da)
    rt.settings["local_url"] = base
    registry = er.async_get(hass)
    registry.async_remove(primary)
    hass.states.async_remove(primary)
    replaced = create(
        hass, "assist_satellite", "kitchen", "Kitchen replacement", value="idle", platform="new_device"
    )
    assert replaced == primary
    registry.async_update_entity(replaced, device_id=da)
    assert pin(rt, primary, "assist_satellite") != rt.settings["wake_grants"][primary]["satellite"]
    await request(None, primary, da)
    assert len(starts) == 2 and rt.paid.calls == 0
