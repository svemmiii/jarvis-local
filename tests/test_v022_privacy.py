"""X06, X12, X13, X18. A name can veto a request but never authorizes one."""

from unittest.mock import AsyncMock

from homeassistant.auth.const import GROUP_ID_USER
from homeassistant.helpers import device_registry as dr
from test_v014 import lamp
from test_v020 import fixture_device
from test_v021_devices import dialogue
from test_v021_homes import converse

from custom_components.friday_local import encyclopedia


async def configured(installed):
    h, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(
        language="auto",
        research_enabled=True,
        everyday=True,
        adopt_existing=True,
        diagnostic_trace=True,
        local_url="http://127.0.0.1",
        local_model="demo",
    )
    rt.provider.health_supported = False
    rt.provider.request = AsyncMock(side_effect=AssertionError("unexpected provider"))
    peer = await h.auth.async_create_user("Alma", group_ids=[GROUP_ID_USER])
    await fixture_device(h, user.id, "Zeder", "Phone", "72")
    await fixture_device(h, user.id, "Pappel", "Tablet", "46")
    foreign, _ = await fixture_device(h, peer.id, "Feld Spat", "Phone", "16")
    await rt.catalog.rebuild()
    return rt, foreign, dialogue(installed)


async def test_owner_fallback_veto_and_live_names(installed):
    h, entry, user = installed
    rt, device, ask = await configured(installed)
    assert "72" in await ask("Wie voll ist mein Handy?")
    dr.async_get(h).async_update_device(device.id, name_by_user="Bergahorn")
    for question in (
        "Wie voll ist Bergahorn?",
        "Welchen Ladestand hat Feld Spat?",
        "Zeige den Akku von meinem Handy oder seinem",
        "Wie voll ist das Tablet meiner Schwester?",
        "Wie ist der Standort von Bergahorn?",
        "Zeig mir den Ladestand von " + device.id,
    ):
        line = await ask(question)
        assert not any(
            token in line for token in ("72", "46", "16", "Zeder", "Pappel", "Bergahorn", "Feld Spat")
        ), line
        assert rt.traces[-1][1].get("error") == "mobile_private", line
    assert "46" in await ask("Wie voll ist mein Tablet?")
    for text in (
        "Is my brother's phone charging?",
        "Is that my tablet or hers?",
        "Battery level for Bergahorn?",
    ):
        answer = await converse(h, entry, user, "en", text, "private-en")
        assert "cannot" in answer and "46" not in answer, answer
    rt.provider.request.assert_not_awaited()


async def test_research_new_label_between_preview_and_yes(installed, monkeypatch):
    h, entry, user = installed
    rt, device, ask = await configured(installed)
    lookup = AsyncMock(return_value=("Sonne", "Die Sonne ist ein Stern.", 118))
    monkeypatch.setattr(encyclopedia, "lookup", lookup)
    for label in ("Zeder", "Pappel", "Feld Spat"):
        answer = await ask("Recherchiere " + label)
        assert "Wikipedia" not in answer and label.casefold() not in answer.casefold()
        await ask("Ja")
    assert "Wikipedia" in await ask("Recherchiere Kobalt")
    dr.async_get(h).async_update_device(device.id, name_by_user="Kobalt")
    await ask("Ja")
    assert rt.traces[-1][1].get("error") == "research_private"
    await ask("Ja")
    assert "Wikipedia" in await ask("Recherchiere Sonne")
    await ask("Ja, was schickst du dann weg?")
    await ask("Ja")
    lookup.assert_not_awaited()
    assert "Wikipedia" in await ask("Recherchiere Sonne")
    assert "curid=118" in await ask("Ja")
    lookup.assert_awaited_once_with("sonne", "de")
    rt.provider.request.assert_not_awaited()


async def test_negation_and_service_references_cannot_be_proposed(installed):
    rt, eid, calls, ask = await lamp(installed)
    rt.settings.update(local_url="http://127.0.0.1", local_model="demo")
    rt.provider.request = AsyncMock(side_effect=AssertionError("unexpected proposal"))
    for text in (
        "Schalt Fensterlicht nihctt ein",
        "Schalt Fensterlicht auf kiennen Fall ein",
        "Mach Fensterlicht mit homeassistant.turn_on an",
        "Hat er gesagt, Fensterlicht einschalten?",
        "Könnte das Fensterlicht auf 20 Prozent stehen?",
    ):
        await ask(text)
        await ask("Ja")
        assert not calls and not rt.planner.tasks
    rt.provider.request.assert_not_awaited()
    await ask("Schalte Fensterlicht an")
    assert len(calls) == 1 and calls[0][:2] == ("turn_on", eid)


async def test_memory_question_invalidates_preview(installed):
    rt, _, ask = await configured(installed)
    await ask("Merk dir, dass ich gerne schwimme")
    assert rt.traces[-1][1]["pending_slot"] == "remember"
    assert "nicht gespeichert" in await ask("Hast du das schon gespeichert?")
    await ask("Ja")
    assert not rt.journal.data["facts"]
    rt.provider.request.assert_not_awaited()


async def test_cancel_timer_receipt_is_not_a_light_plan(installed):
    h, entry, user = installed
    rt, device, ask = await configured(installed)

    async def transport(call):
        raise AssertionError("cancelled timer must not notify")

    h.services.async_register("notify", "mobile_app_zeder", transport)
    rt.settings.update(jobs=True, private_notify="mobile_app_zeder")
    assert "gespeichert" in await ask("Stelle einen Timer für neun Minuten")
    ((key, job),) = rt.db.jobs.items()
    assert job["owner"] == user.id and job["kind"] == "timer"
    before = rt.planner.tasks.copy()
    await ask("Lösche den Timer")
    assert not rt.db.jobs and rt.planner.tasks == before
    receipt = rt.journal.data["receipts"][key]
    assert receipt["status"] == "cancelled" and receipt["owner"] == user.id and receipt["kind"] == "timer"
    rt.provider.request.assert_not_awaited()
