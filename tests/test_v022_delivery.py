"""X24/X25. Inspect actual HA service dispatch and persisted receipts, never a real phone."""

import asyncio
import json
from time import time

import pytest
from homeassistant.auth.const import GROUP_ID_USER
from homeassistant.core import Context
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from test_household import create, grant, say
from test_v020 import fixture_device
from test_v021_sources import dialogue, edit

from custom_components.friday_local import console, delivery, notification, storage
from custom_components.friday_local.access import identify


async def actor_for(rt, user):
    return await identify(rt, Context(user_id=user.id), None, None)


async def expire(rt):
    async with rt.db.lock:
        await rt.db.commit(
            jobs={
                k: {**j, "due": time() - 180} if j["status"] == "active" else j
                for k, j in rt.db.jobs.items()
            }
        )
    await asyncio.gather(rt.scheduler.drain(), rt.scheduler.drain())
    await rt.scheduler.drain()


async def test_personal_delivery_pinned_replaced_then_receipt(installed):
    hass, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(everyday=True, adopt_existing=True, diagnostic_trace=True)
    phone, ids = await fixture_device(hass, user.id, "Lumen", "Phone", "60")
    await fixture_device(hass, user.id, "Topaz", "Tablet", "39")
    await rt.catalog.rebuild()
    sent = []

    async def transport(call):
        sent.append((call.service, call.context.user_id, dict(call.data)))

    for service in ("mobile_app_lumen", "mobile_app_topaz"):
        hass.services.async_register("notify", service, transport)
    actor = await actor_for(rt, user)
    ask = dialogue(installed)
    info = delivery.job_rights(rt, actor)
    assert (
        info["timer"]
        and info["reminder"]
        and not info["timer_delivery"]
        and info["timer_reason"] == "choose_target"
    )
    line = await ask("Erinnere mich in 10 Minuten an das Paket")
    assert "bevorzugtes" in line and not rt.db.jobs and not sent, line
    dashboard = await edit(rt, user, "get", {})
    row = next(d for d in dashboard["devices"] if d["device"] == phone.id)
    await edit(
        rt,
        user,
        "personal_device",
        dict(identity=row["identity"], kind="phone", primary=True, notify=True),
        phone.id,
    )
    assert "gespeichert" in await ask("Erinnere mich in 10 Minuten an das Paket")
    assert "gespeichert" in await ask("Stelle einen Timer für fünf Minuten")
    assert len(rt.db.jobs) == 2 and not sent
    assert rt.traces[-1][1]["delivery_allowed"] and rt.traces[-1][1]["delivery_result"] == "pending"
    assert all(len(j["destination_identity"]) == 64 for j in rt.db.jobs.values())
    await expire(rt)
    assert len(sent) == 2 and all(
        service == "mobile_app_lumen" and uid == user.id for service, uid, _ in sent
    )
    assert {data["data"]["tag"] for _, _, data in sent} == {"friday-" + key for key in rt.db.jobs}
    assert all("verspätet" in data["message"].lower() for _, _, data in sent)
    assert all(
        row["destination"] == "private" and row["overdue"] and row["status"] == "submitted"
        for row in console.reminder_rows(rt, actor)
    )
    assert rt.report()["delivery_results"] == {"submitted": 2}
    assert "gespeichert" in await ask("Stelle einen Timer für 8 Minuten")
    key = list(rt.db.jobs)[-1]
    mobile = hass.config_entries.async_get_entry(er.async_get(hass).async_get(ids[0]).config_entry_id)
    hass.config_entries.async_update_entry(
        mobile, data={**mobile.data, "webhook_id": "different-private-registration"}
    )
    # Retain exactly one available registration using the same service name.
    rt.settings["private_notify"] = "mobile_app_lumen"
    assert delivery.private_target(rt) == "mobile_app_lumen"
    await expire(rt)
    assert rt.db.jobs[key]["delivery_reason"] == "changed" and rt.db.jobs[key]["status"] == "undelivered"
    assert len(sent) == 2
    report = json.dumps(rt.report()).lower()
    for secret in (
        "lumen",
        "topaz",
        "paket",
        user.id,
        phone.id,
        ids[0],
        key,
        mobile.data["webhook_id"],
        row["identity"],
    ):
        assert secret.lower() not in report
    assert not rt.provider.calls


async def test_phone_registry_conflict_and_local_only(installed):
    h, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(everyday=True, adopt_existing=True, diagnostic_trace=True)
    actor = await actor_for(rt, user)
    ask = dialogue(installed)
    other = await h.auth.async_create_user("Account B", group_ids=[GROUP_ID_USER])
    await fixture_device(h, other.id, "Cobalt", "Phone", "37")
    await rt.catalog.rebuild()
    h.services.async_register("notify", "mobile_app_cobalt", lambda _: pytest.fail("foreign route"))
    rt.settings.update(private_notify="mobile_app_cobalt")
    assert not delivery.private_target(rt)
    assert delivery.job_rights(rt, actor)["timer_reason"] == "verify_account"
    line = await ask("Timer für 15 Minuten")
    assert "lokal" in line and "ohne Benachrichtigung" in line and "Anmeldung" in line, line
    assert rt.traces[-1][1]["delivery_result"] == "local_only"
    await expire(rt)
    assert next(iter(rt.db.jobs.values()))["delivery_reason"] == "local_only"
    assert not console.reminder_rows(rt, await actor_for(rt, other))
    rt.settings.update(adopt_existing=False)
    assert not delivery.private_target(rt)
    assert notification.resolve(rt, user.id, "not-a-notification").reason == "notify_missing"
    assert notification.resolve(rt, user.id, "mobile_app_none").reason == "notify_missing"
    rt.settings.update(adopt_existing=True, private_notify="")
    await fixture_device(h, user.id, "Pearl", "Phone", "32")
    assert delivery.phone_route(rt).reason == "notify_missing"
    await fixture_device(h, other.id, "Pearl!", "Phone", "62")
    assert delivery.phone_route(rt).reason == "duplicate_target"
    await fixture_device(h, user.id, "Ocean", "Phone", "42")
    rt.settings.update(adopt_existing=False)
    assert delivery.phone_route(rt).reason == "choose_target"
    assert not rt.provider.calls


async def test_uncertain_phone_is_not_replayed_after_reload(installed):
    h, entry, user = installed
    calls = []

    async def lost(call):
        calls.append(call.data["data"]["tag"])
        raise OSError("unknown transport outcome")

    h.services.async_register("notify", "mobile_app_direct", lost)
    h.config_entries.async_update_entry(
        entry, options={"jobs": True, "private_notify": "mobile_app_direct"}
    )
    await h.config_entries.async_reload(entry.entry_id)
    line, _ = await say(h, entry, user.id, "Timer für 4 Minuten")
    assert "gespeichert" in line
    rt = entry.runtime_data
    key = next(iter(rt.db.jobs))
    await expire(rt)
    await h.config_entries.async_reload(entry.entry_id)
    rt = entry.runtime_data
    await rt.scheduler.drain()
    job = rt.db.jobs[key]
    assert (job["status"], job["delivery_via"], job["delivery_reason"]) == (
        "uncertain",
        "private",
        "unconfirmed",
    )
    assert calls == ["friday-" + key]
    assert "unklar" in (await say(h, entry, user.id, "Timer Quittungen"))[0]
    for changes in (
        {"delivery_via": "unknown"},
        {"delivery_via": "speaker"},
        {"delivery_reason": "fallback"},
        {"destination_identity": "invalid"},
        {"delivery_reason": []},
        {"delivery_via": None},
    ):
        with pytest.raises(ValueError):
            storage.validate_job(key, {**job, **changes})
    legacy = {k: v for k, v in job.items() if not k.startswith("delivery_") and k != "destination_identity"}
    storage.validate_job(key, legacy)


async def test_private_reminder_voice_fallback_and_bounded_dispatch(installed, monkeypatch):
    h, entry, user = installed
    rt = entry.runtime_data
    sid = create(
        h, "assist_satellite", "study", "Voice", "Study", value="idle", attrs={"supported_features": 1}
    )
    dev = dr.async_get(h).async_get_or_create(
        config_entry_id=entry.entry_id, identifiers={("fixture", "voice-room")}
    )
    er.async_get(h).async_update_entity(sid, device_id=dev.id)
    await rt.catalog.rebuild()
    await grant(rt, user.id, [sid])
    rt.settings.update(
        jobs=True,
        voice_delivery=True,
        private_voice=True,
        satellite=sid,
        satellite_identity=rt.catalog.live(sid).identity,
        satellite_device_id=dev.id,
        private_notify="mobile_app_direct",
    )
    monkeypatch.setattr(rt.presence, "update", lambda: None)
    events = []

    async def attempt(call):
        events.append((call.domain, call.data.get("message")))
        if call.domain == "assist_satellite":
            raise HomeAssistantError("possibly played")

    h.services.async_register("notify", "mobile_app_direct", attempt)
    h.services.async_register("assist_satellite", "announce", attempt)
    ask = dialogue(installed)
    actor = await actor_for(rt, user)
    rt.presence.state, rt.presence.rest = "unknown", "awake"
    q = "Erinnere mich in zwei Stunden an die Post"
    assert "gespeichert" in await ask(q)
    await expire(rt)
    assert len(events) == 1 and events[0][0] == "notify"
    row = console.reminder_rows(rt, actor)[0]
    assert row["reason"] == "fallback" and row["destination"] == "private"
    rt.presence.state = "present"
    assert "gespeichert" in await ask(q)
    await expire(rt)
    assert [e[0] for e in events] == ["notify", "assist_satellite"]
    assert console.reminder_rows(rt, actor)[-1]["status"] == "uncertain"
    rt.settings["private_notify"] = ""
    assert "Sprachgerät" in await ask(q)
    rt.presence.state = "unknown"
    await expire(rt)
    assert console.reminder_rows(rt, actor)[-1]["reason"] == "voice_unavailable" and len(events) == 2
    rt.settings["blocked_devices"] = [dev.id]
    assert not delivery.job_rights(rt, actor)["timer_delivery"]
    assert not rt.provider.calls
