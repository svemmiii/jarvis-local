"""X02/X03/X11/X24. A missing unit can never redirect a private reminder."""

import asyncio
import json
from datetime import datetime
from time import monotonic, time
from unittest.mock import AsyncMock

import pytest
from homeassistant.helpers import entity_registry as er
from homeassistant.util.dt import get_default_time_zone
from test_v020 import fixture_device
from test_v021_homes import converse
from test_v022_delivery import expire
from test_v022_unit_dialog import session


async def inbox(installed, lang="de", trace=True):
    hass, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(
        everyday=True,
        jobs=True,
        adopt_existing=True,
        private_notify="mobile_app_topa",
        diagnostic_trace=trace,
        language=lang,
        local_url="http://127.0.0.1",
        local_model="demo",
    )
    _, ids = await fixture_device(hass, user.id, "Topa", "Phone", "63")
    await rt.catalog.rebuild()
    sent = []

    async def transport(call):
        sent.append((call.service, call.context.user_id, dict(call.data)))

    hass.services.async_register("notify", "mobile_app_topa", transport)
    rt.provider.request = AsyncMock(side_effect=AssertionError("private message in model"))

    async def ask(text, cid="private"):
        return await converse(hass, entry, user, lang, text, cid)

    return rt, sent, ask, ids[0]


@pytest.mark.parametrize(
    "language,request_text,reply,body,delay",
    [
        ("de", "Erinnere mich bitte in 22 Minnuten an die Wäsche", "Minuten", "die Wäsche", 1320),
        ("de", "Bitte erinnere mich in neun an die rote Mappe", "neun Minuten", "die rote Mappe", 540),
        ("de", "Erinnere mich in vier Sek unden an Öl & Käse", "Sekunden", "Öl & Käse", 4),
        ("en", "Remind me in thirteen seocnds to collect Blue Cards", "seconds", "collect Blue Cards", 13),
        ("en", "Please remind me in 4 to call Delta", "4 hours", "call Delta", 14400),
    ],
)
@pytest.mark.parametrize("trace", [True, False])
async def test_exact_body_single_delivery(installed, language, request_text, reply, body, delay, trace):
    h, entry, user = installed
    rt, sent, ask, _ = await inbox(installed, language, trace)
    prompt = await ask(request_text)
    slot = session(installed, "private").pending
    assert slot.get("type") == "unit" and slot.get("op") == "reminder", prompt
    assert body not in prompt and request_text not in repr(slot) and not rt.db.jobs
    assert "Einheit" in prompt if language == "de" else "unit" in prompt
    await ask("Ja" if language == "de" else "Yes")
    assert session(installed, "private").pending is slot and not rt.db.jobs and not sent
    assert body not in json.dumps(rt.report(), ensure_ascii=False)
    before = time()
    answer = await ask(reply)
    assert len(rt.db.jobs) == 1 and not sent, answer
    ((key, job),) = rt.db.jobs.items()
    assert job["owner"] == user.id and job["name"] == body and job["kind"] == "reminder"
    assert before + delay <= job["due"] <= time() + delay
    assert datetime.fromtimestamp(job["due"], get_default_time_zone()).strftime("%H:%M") in answer
    assert ("erinnerung" if language == "de" else "reminder") in answer.lower()
    assert not session(installed, "private").pending
    assert body not in json.dumps(rt.report(), ensure_ascii=False)
    if trace:
        assert rt.traces[-1][1]["slot_reason"] == "answered"
        assert rt.traces[-1][1]["persisted"] is True
    await expire(rt)
    assert len(sent) == 1 and sent[0][:2] == ("mobile_app_topa", user.id)
    assert body in sent[0][2]["message"] and sent[0][2]["data"]["tag"] == "friday-" + key
    assert body not in json.dumps(rt.report(), ensure_ascii=False)
    assert not rt.planner.tasks
    rt.provider.request.assert_not_awaited()


@pytest.mark.parametrize(
    "change",
    [
        "service",
        "registration",
        "identity",
        "expire",
        "cancel",
        "number",
        "negative",
        "question",
        "different",
        "topic",
        "withdraw",
    ],
)
async def test_do_not_resume_after_change(installed, change):
    h, entry, user = installed
    rt, sent, ask, eid = await inbox(installed)
    first = "Erinnere mich in 18 Minutne an das Geheimwort Blaublatt"
    await ask(first)
    slot = session(installed, "private").pending
    assert slot.get("op") == "reminder"
    if change == "service":
        h.services.async_remove("notify", "mobile_app_topa")
    elif change == "registration":
        reg = er.async_get(h).async_get(eid)
        mobile = h.config_entries.async_get_entry(reg.config_entry_id)
        h.config_entries.async_update_entry(mobile, data={**mobile.data, "webhook_id": "changed"})
    elif change == "identity":
        other = await h.auth.async_create_user("Else")
        # Core can reject the foreign conversation before FRIDAY sees it.
        reply = await converse(h, entry, other, "de", "Minuten", "private")
        assert "Blaublatt" not in reply and not rt.db.jobs and not sent
        await ask("Abbrechen")
    elif change == "expire":
        slot["expires"] = monotonic() - 1
    elif change == "withdraw":
        rt.settings["owner_reminder"] = False
    elif change == "different":
        await ask("Minuten", "separate")
        assert not rt.db.jobs
        await ask("Abbrechen")
    else:
        await ask(
            {
                "cancel": "Nein",
                "number": "19 Minuten",
                "negative": "Nicht Minuten",
                "question": "Minuten?",
                "topic": "Was ist 4 plus 7?",
            }[change]
        )
    await ask("Minuten")
    assert not rt.db.jobs and not sent and not rt.planner.tasks
    assert not session(installed, "private").pending
    assert "Blaublatt" not in json.dumps(rt.report())


async def test_expired_while_database_busy(installed):
    rt, sent, ask, _ = await inbox(installed)
    await ask("Erinnere mich in acht Minutten an den Kurs")
    slot = session(installed, "private").pending
    assert slot.get("op") == "reminder"
    async with rt.db.lock:
        pending = asyncio.create_task(ask("Minuten"))
        async with asyncio.timeout(2):
            while not rt.db.lock._waiters and not pending.done():
                await asyncio.sleep(0.005)
        assert not pending.done()
        slot["expires"] = monotonic() - 1
    await pending
    assert not rt.db.jobs and not sent


async def test_channel_switch_aborts_incomplete_reminder(installed):
    from types import SimpleNamespace

    from homeassistant.core import Context

    h, entry, user = installed
    rt, sent, ask, _ = await inbox(installed)
    await ask("Erinnere mich in 13 Minut en an die Probe")
    assert session(installed, "private").pending.get("op") == "reminder"
    question = SimpleNamespace(
        context=Context(user_id=user.id),
        device_id="other-controller",
        satellite_id=None,
        language="de",
        text="Minuten",
    )
    await rt.handle(question, "private")
    await ask("Minuten")
    assert not rt.db.jobs and not sent and not session(installed, "private").pending


@pytest.mark.parametrize(
    "line",
    [
        "Erinnere mich in -5 Minutten an den Kurs",
        "Erinnere mich in 5 oder 7 Minutten an das Spiel",
        "Erinnere mich in 3 Minuten und 17 Seknud en an das Spiel",
        "Erinnere mich bitte nicht in 7 Minutten an die Tasche",
        "Erinnere mich in 2 Minutten an die Tasche wenn ich nach Hause komme",
        "Erinnere mich in 2 Minutten an die Tasche um 11 Uhr",
        "Erinnere mich in 2 Minutten an die Aufgabe in 3 Stunden",
        "Erinnere mich in 2 Minutten an den Termin?",
        "Erinnere mich in 2 Minutten an " + "ä" * 130,
        "Erinnere mich in 2 Minutten an die Milch und schalte das Licht ein",
        "Remind me in four minuttes to post the note tomorrow at 9",
    ],
)
async def test_ambiguous_request_is_not_a_unit_slot(installed, line):
    rt, sent, ask, _ = await inbox(installed)
    answer = await ask(line)
    assert session(installed, "private").pending.get("type") != "unit", answer
    await ask("Minuten")
    assert not rt.db.jobs and not sent and not rt.planner.tasks


async def test_storage_and_destination_fail_closed(installed, monkeypatch):
    h, entry, user = installed
    rt, sent, ask, _ = await inbox(installed)
    first = "Erinnere mich in 5 Minutten an die Klassenfahrt"
    await ask(first)
    fail = AsyncMock(side_effect=OSError("test write failure"))
    monkeypatch.setattr(rt.db, "commit", fail)
    answer = await ask("Minuten")
    fail.assert_awaited_once()
    assert "gespeichert" not in answer and not rt.db.jobs and not sent
    assert not session(installed, "private").pending
    h.services.async_remove("notify", "mobile_app_topa")
    answer = await ask(first)
    assert not session(installed, "private").pending and "gespeichert" not in answer
    assert not rt.db.jobs and not sent


async def test_same_timer_cannot_gain_private_output_on_resume(installed):
    from test_v014 import lamp

    h, entry, user = installed
    rt, eid, calls, ask = await lamp(installed)
    rt.settings.update(everyday=True, jobs=True)
    await ask("Timer für 15 Minnuten")
    assert session(installed).pending.get("op") == "timer"
    rt.settings["private_notify"] = "mobile_app_topa"
    await fixture_device(h, user.id, "Topa", "Phone", "63")
    h.services.async_register("notify", "mobile_app_topa", AsyncMock())
    await rt.catalog.rebuild()
    await ask("Minuten")
    assert not rt.db.jobs and not calls
