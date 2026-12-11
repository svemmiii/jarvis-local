"""Real option flows, personal timers, live permissions and local switch functions."""

import json
from time import time

import probatio as vol
import pytest
from homeassistant.auth.const import GROUP_ID_USER
from homeassistant.exceptions import HomeAssistantError
from test_household import create, grant, say
from test_options import menu

from custom_components.friday_local import admin
from custom_components.friday_local.config_flow import num


async def save(hass, entry, step, values, profile=None):
    manager = hass.config_entries.options
    flow = await menu(hass, entry, step)
    result = await manager.async_configure(flow, values)
    if profile is not None:
        assert result["step_id"] == "account", result
        result = await manager.async_configure(flow, profile)
    assert result["type"] == "create_entry", result
    await hass.async_block_till_done()
    return entry.runtime_data


def test_numeric_settings_are_validated_without_rounding():
    seconds = num(15, 120)
    assert seconds.serialize()["selector"]["number"]["step"] == 1
    assert seconds("45") == 45 and seconds(30.0) == 30
    for invalid in [True, False, 14, 121, "38s", 30.9, "nan"]:
        with pytest.raises(vol.Invalid):
            seconds(invalid)


async def test_budget_and_options_reopen(installed):
    hass, entry, user = installed
    manager = hass.config_entries.options
    url = "http://127.0.0.1:19871/v1"
    assert entry.runtime_data.settings["cold_timeout"] == 60
    hass.config_entries.async_update_entry(
        entry,
        options={
            "cold": True,
            "cold_timeout": 45,
            "local_token": "fixture",
            "local_url": url,
            "local_model": "model",
        },
    )
    await hass.config_entries.async_reload(entry.entry_id)
    assert entry.runtime_data.settings["warm_timeout"] == 30
    flow = await menu(hass, entry, "model")
    for patch, reason in [
        ({"warm_timeout": 46}, "budget_order"),
        ({"local_url": "http://127.0.0.1:12345"}, "token_target"),
    ]:
        result = await manager.async_configure(flow, patch)
        assert result["errors"] == {"base": reason}
        assert "fixture" not in repr(result["data_schema"])
    manager.async_abort(flow)
    for cold, t in [(True, 45), (False, 60), (True, 60)]:
        await save(hass, entry, "model", {"cold": cold, "cold_timeout": t, "auto_model": False})
        rt = await save(hass, entry, "general", {"diagnostic_trace": True, "profile_name": "OwnerName"})
        await hass.config_entries.async_reload(entry.entry_id)
        rt = entry.runtime_data
        assert rt.settings["local_token"] == "fixture" and rt.settings["local_model"] == "model"
        assert rt.settings["warm_timeout"] == 30 and rt.settings["cold_timeout"] == t
        assert rt.settings["cold"] == cold and rt.settings["profile_name"] == "OwnerName"
        await say(hass, entry, user.id, "25 mal 4")
        assert rt.traces[-1][1]["budget_s"] == (t if cold else 30)
        assert rt.provider.calls == 0
    rt = await save(hass, entry, "model", {"clear_token": True, "cold_timeout": 180, "warm_timeout": 120})
    assert rt.settings["local_token"] == "" and rt.settings["warm_timeout"] == 120
    rt = await save(hass, entry, "model", {"local_token": "replacement"})
    assert rt.settings["local_token"] == "replacement" and rt.settings["warm_timeout"] == 120


async def test_account_workflow(installed):
    hass, entry, owner = installed
    user = await hass.auth.async_create_user("Account One", group_ids=[GROUP_ID_USER])
    other = await hass.auth.async_create_user("Other", group_ids=[GROUP_ID_USER])
    calls = []

    async def notify(call):
        calls.append((call.service, call.context.user_id, call.data["message"]))

    for service in ("mobile_app_one", "mobile_app_owner"):
        hass.services.async_register("notify", service, notify)
    prefs = {"edit_profile": user.id, "jobs": True, "private_notify": "mobile_app_owner"}
    rt = await save(
        hass,
        entry,
        "profiles",
        prefs,
        {"enabled": True, "read": True, "profile_name": "Rika", "honorific": "Dr.", "formal": False},
    )
    rt.settings.update(diagnostic_trace=True, local_url="http://127.0.0.1", local_model="demo")

    async def ask(text, who=user):
        return (await say(hass, entry, who.id if who else None, text))[0]

    for q in [
        "Wie heiße ich?",
        "Weißt du, wie ich heiße?",
        "Und wer bin ich?",
        "Wie ist mein Name?",
        "Wie heise ich?",
        "Wie heisse ihc?",
    ]:
        assert "Rika" in await ask(q), q
        for viewer in (owner, other, None):
            assert "Rika" not in await ask(q, viewer)
    assert "Dr. Rika" in await ask("Hallo Friday")
    assert "FRIDAY" in await ask("Wie heißt du?")
    timer = "Stelle einen Baguette-Timer für fünf Minuten"
    reminder = "Erinnere mich in 30 Sekunden an Teewasser"
    assert "Profile" in await ask(timer)
    assert rt.traces[-1][1]["error"] == "job_timer_disabled"
    assert "Profile" in await ask(reminder)
    assert "Konto" in await ask(timer, None)
    assert rt.provider.calls == 0
    assert "Rika" not in json.dumps(rt.report()["diagnostic_trace"])
    rt = await save(hass, entry, "profiles", prefs, {"timer": True})
    assert "Handy" in await ask(timer)
    assert "Zustellweg" in await ask("Was kannst du?")
    rt = await save(hass, entry, "profiles", prefs, {"private_notify": "mobile_app_one", "reminder": True})
    assert "Erinnerungen" in await ask("Was kannst du?")
    assert "gespeichert" in await ask(timer)
    job = next(iter(rt.db.jobs.values()))
    assert job["scope"] == "personal" and job["owner"] == user.id
    assert "Baguette" not in await ask("Liste meine Timer", owner)
    assert "Baguette" not in await ask("Liste meine Timer", other)
    assert "Sekunden" in await ask("Restzeit Baguette Timer")
    old = job["due"]
    for q in (
        "Verlängere Baguette Timer um eine Minute",
        "Pausiere Baguette Timer",
        "Setze Baguette Timer fort",
    ):
        line = await ask(q)
        assert "aktualisiert" in line, (q, line)
    assert next(iter(rt.db.jobs.values()))["due"] == pytest.approx(old + 60, abs=2)
    assert "gespeichert" in await ask("Tee-Timer für 30 Sekunden")
    assert "gespeichert" in await ask(reminder)
    assert "aktualisiert" in await ask("Beende Baguette Timer")
    await hass.config_entries.async_reload(entry.entry_id)
    rt = entry.runtime_data
    assert "Rika" in await ask("Wer bin ich?")
    assert len(rt.db.jobs) == 2
    for job in rt.db.jobs.values():
        job["due"] = time() - 1
    await rt.scheduler.drain()
    await rt.scheduler.drain()
    assert len(calls) == 2 and all(
        service == "mobile_app_one" and uid == user.id for service, uid, _ in calls
    )
    assert any("Teewasser" in body for _, _, body in calls)
    assert "gespeichert" in await ask(timer)
    rt = await save(hass, entry, "profiles", prefs, {"timer": False})
    assert "entzogen" in await ask(timer)
    for job in rt.db.jobs.values():
        if job["status"] == "active":
            job["due"] = time() - 1
    await rt.scheduler.drain()
    assert len(calls) == 2 and any(j["status"] == "undelivered" for j in rt.db.jobs.values())
    assert "gespeichert" in await ask(reminder)
    rt = await save(hass, entry, "profiles", {"profile_readers": []})
    assert "entzogen" in await ask(reminder)
    assert "Rika" not in await ask("Wie heiße ich?")
    assert rt.provider.calls == 0


async def test_invalid_profiles(installed):
    hass, entry, _ = installed
    manager = hass.config_entries.options
    user = await hass.auth.async_create_user("Personal")
    flow = await menu(hass, entry, "profiles")
    abort = await manager.async_configure(flow, {"edit_profile": user.id, "guest_user": user.id})
    assert abort["reason"] == "account_unavailable"
    flow = await menu(hass, entry, "profiles")
    assert (await manager.async_configure(flow, {"edit_profile": user.id}))["step_id"] == "account"
    assert (await manager.async_configure(flow, {"control": True}))["errors"]["base"] == "profiles_invalid"
    assert (await manager.async_configure(flow, {"enabled": True}))["type"] == "create_entry"
    await hass.async_block_till_done()
    flow = await menu(hass, entry, "profiles")
    assert (await manager.async_configure(flow, {"guest_user": user.id}))["errors"][
        "guest_user"
    ] == "profiles_invalid"
    assert (await manager.async_configure(flow, {"owner_phones": ["sensor.missing"]}))["errors"][
        "base"
    ] == "invalid_binding"
    manager.async_abort(flow)
    await save(hass, entry, "profiles", {"edit_profile": user.id}, {"enabled": False})


async def test_switch_purpose_and_confirmation(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data
    lamp = create(hass, "switch", "relay_a", "Licht Passage", "Passage")
    other = create(hass, "switch", "relay_b", "Luftquirl", "Passage")
    extra = create(hass, "light", "relay_c", "Licht Passage", "Dach")
    await rt.catalog.rebuild()
    for eid, purpose in ((lamp, "lighting"), (other, "comfort_fan"), (extra, "lighting")):
        plan = await admin.prepare(rt, owner.id, "selected", "control", [eid], purpose=purpose)
        await admin.apply(rt, owner.id, plan["token"])
    rt.settings.update(local_url="http://127.0.0.1", local_model="demo", diagnostic_trace=True)
    calls = []
    mode = "after"

    async def device(call):
        assert call.data["entity_id"] == lamp and call.domain == "switch"
        calls.append(call.service)
        if mode == "error":
            raise HomeAssistantError("test")
        if mode == "after":
            hass.loop.call_later(
                0.06, hass.states.async_set, lamp, "on" if call.service == "turn_on" else "off"
            )
        if mode == "during":
            hass.states.async_set(lamp, "off")

    for service in ("turn_on", "turn_off"):
        hass.services.async_register("switch", service, device)

    async def ask(q, cid=None):
        return await say(hass, entry, owner.id, q, cid)

    q = "Schalte die Beleuchtung in der Passage ein"
    assert "ausgeschaltet" in (await ask("Ist das Licht in der Passage aus?"))[0]
    line, cid = await ask(q)
    assert "eingeschaltet" in line and rt.traces[-1][1]["confirmed"] == 1
    assert rt.traces[-1][1]["confirmation_limit_s"] == 3
    assert "eingeschaltet" in (await ask(q))[0] and calls == ["turn_on"]
    mode = "during"
    assert "ausgeschaltet" in (await ask("Okay, und jetzt wieder aus.", cid))[0]
    for text in [
        "Warum ist das Licht in der Passage aus?",
        "Hier ist es dunkel.",
        "Was passiert, wenn du es ausschaltest?",
        "Schalte die Lampe in der Passage nicht an.",
    ]:
        await ask(text)
    assert calls == ["turn_on", "turn_off"]
    mode = "none"
    rt.settings["confirmation_seconds"] = 1
    result, cid = await ask(q)
    assert "noch nicht bestätigt" in result and rt.traces[-1][1]["unconfirmed"] == 1
    line, cid = await ask("Jetzt wieder aus", cid)
    assert "Licht Passage" in line and "?" in line and len(calls) == 3
    hass.states.async_set(lamp, "on")
    mode = "error"
    assert "fehlgeschlagen" in (await ask("ja", cid))[0]
    assert len(calls) == 4 and rt.traces[-1][1]["failed"] == 1
    await grant(rt, owner.id, [lamp], "revoke")
    await ask("wieder an", cid)
    assert len(calls) == 4 and rt.provider.calls == 0
