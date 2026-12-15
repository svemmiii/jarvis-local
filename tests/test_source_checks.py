"""Exercise data quality, ambiguity, contextual room changes and provider failure paths."""

from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock

import pytest
from homeassistant.core import Context, SupportsResponse
from homeassistant.exceptions import HomeAssistantError
from test_household import create, grant, say
from test_semantic import proposal

from custom_components.friday_local.access import identify
from custom_components.friday_local.model import Rejected
from custom_components.friday_local.readings import local_day, measure


async def test_live_unit_conversion_ranges_and_staleness(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data
    values = [
        ("temperature", "K", "294.15", 21),
        ("temperature", "°C", "90", "implausible"),
        ("temperature", "volt", "5", "unit"),
        ("humidity", "%", "120", "implausible"),
        ("carbon_dioxide", "ppm", "0", "implausible"),
        ("carbon_dioxide", "g", "12", "unit"),
        ("power", "kW", "0.3", 300),
    ]
    ids = [
        create(hass, "sensor", f"probe_{n}", f"Probe {n}", "Salon", role, unit, value)
        for n, (role, unit, value, _) in enumerate(values)
    ]
    await rt.catalog.rebuild()
    await grant(rt, owner.id, ids)
    actor = await identify(rt, Context(user_id=owner.id), None, None)
    for eid, (role, _, _, expected) in zip(ids, values, strict=True):
        item = rt.catalog.items[eid]
        if isinstance(expected, str):
            with pytest.raises(Rejected, match=expected):
                measure(rt, actor, item, role, datetime.now(timezone.utc))
        else:
            assert measure(rt, actor, item, role, datetime.now(timezone.utc)).value == pytest.approx(
                expected
            )
            future = datetime.now(timezone.utc) + timedelta(days=1)
            assert measure(rt, actor, item, role, future).stale
    with pytest.raises(Rejected, match="unit"):
        measure(rt, actor, rt.catalog.items[ids[0]], "humidity", datetime.now(timezone.utc))
    assert local_day(None, timezone.utc) is None and local_day("not a date", timezone.utc) is None


async def test_weather_fallbacks_and_invalid_service_response(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data

    async def ask(line):
        return (await say(hass, entry, owner.id, line))[0]

    msg = rt.messages("de")
    assert await ask("Regnet es morgen?") == msg.say("no_weather")
    eid = create(hass, "weather", "weather_test", "Wetterstation", value="sunny")
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [eid])
    assert await ask("Regnet es morgen?") == msg.say("no_forecast")
    hass.states.async_set(eid, "unknown")
    assert await ask("Regnet es morgen?") == msg.say("no_weather")
    hass.states.async_set(eid, "sunny", {"supported_features": 1})
    assert await ask("Regnet es am Wochenende?") == msg.say("no_forecast")
    for result in (None, {eid: {"forecast": "sunny"}}, {eid: {"forecast": [None, {"datetime": 45}]}}):

        async def forecast(call):
            return result

        hass.services.async_register(
            "weather", "get_forecasts", forecast, supports_response=SupportsResponse.ONLY
        )
        assert await ask("Regnet es morgen?") == msg.say("no_forecast")

    async def unavailable(call):
        raise HomeAssistantError("temporarily unavailable")

    hass.services.async_register(
        "weather", "get_forecasts", unavailable, supports_response=SupportsResponse.ONLY
    )
    assert await ask("Regnet es morgen?") == msg.say("no_forecast")


async def test_rooms_for_status_and_controls(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data
    ids = [
        create(hass, "light", f"lamp_{n}", f"Lampe {place}", place)
        for n, place in enumerate(("Küche", "Flur"))
    ]
    await rt.catalog.rebuild()
    await grant(rt, owner.id, ids, "control")
    calls = []

    async def device(call):
        calls.append(call.data["entity_id"])
        hass.states.async_set(call.data["entity_id"], "on")

    hass.services.async_register("light", "turn_on", device)
    reply, cid = await say(hass, entry, owner.id, "Ist das Licht im Flur an?")
    assert "Flur" in reply
    assert "Küche" in (await say(hass, entry, owner.id, "Und jetzt die Küche", cid))[0]
    assert not calls
    _, cid = await say(hass, entry, owner.id, "Schalte das Licht im Flur ein", cid)
    assert "Küche" in (await say(hass, entry, owner.id, "Und jetzt die Küche", cid))[0]
    assert calls == [ids[1]]
    assert "Küche" in (await say(hass, entry, owner.id, "Ebenfalls einschalten", cid))[0]
    assert calls == list(reversed(ids))


async def test_ambiguous_semantic_read_prefers_local_clarification(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data
    ids = [
        create(hass, "sensor", f"chair_{n}", "Sofa", area, "temperature", "°C", str(20 + n))
        for n, area in enumerate(("Salon", "Atelier"))
    ]
    await rt.catalog.rebuild()
    await grant(rt, owner.id, ids)
    rt.settings.update(local_model="fixture", local_url="http://127.0.0.1")
    rt.provider.health_supported = False
    rt.provider.request = AsyncMock(return_value=proposal("clarify", []))
    text, cid = await say(hass, entry, owner.id, "Was meldet der Messfühler neben dem Sofa?")
    assert "Salon" in text and "Atelier" in text
    assert "21 °C" in (await say(hass, entry, owner.id, "Atelier", cid))[0]
    rt.provider.request.assert_not_awaited()
    await grant(rt, owner.id, [ids[1]], "revoke")
    msg = rt.messages("de").for_actor(True)
    for prediction in (proposal("clarify", []), proposal("read", ["missing"])):
        rt.provider.request = AsyncMock(return_value=prediction)
        text, _ = await say(hass, entry, owner.id, "Was meldet der Messfühler neben dem Sofa?")
        assert text == msg.say("which_source") and rt.provider.request.await_count == 1
    rt.provider.request = AsyncMock(side_effect=Rejected("offline"))
    assert (await say(hass, entry, owner.id, "Was meldet der Messfühler neben dem Sofa?"))[0] == msg.say(
        "offline"
    )


async def test_paid_consent_revalidated_and_no_personal_fallback(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data
    rt.settings.update(
        paid_model="priced-model",
        paid_token="fixture-token",
        paid_input_price=1,
        paid_output_price=2,
        paid_budget=0.1,
    )
    rt.paid.request = AsyncMock(side_effect=AssertionError("unexpected external request"))
    msg = rt.messages("de").for_actor(True)

    async def ask(line, cid=None):
        return await say(hass, entry, owner.id, line, cid)

    assert (await ask("Wie heißt der Vater von Julia?"))[0] == msg.say("cloud_private")
    assert (await ask("Und in welchem Land liegt er?"))[0] == msg.say("general_topic")
    for adjustment, expected in (("cost", "paid_disabled"), ("expires", "denied")):
        _, cid = await ask("Wie hoch ist der Mount Everest?")
        sess = next(s for k, s in rt.dialogs.sessions.items() if k[-1] == cid)
        sess.pending[adjustment] = 0
        assert (await ask("Ja", cid))[0] == msg.say(expected)
    rt.paid.request.assert_not_awaited()


async def test_local_refusals_do_not_call_providers(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data
    msg = rt.messages("de").for_actor(True)
    cases = (
        ("Bitte", "unsupported"),
        ("Danke", "stop"),
        ("Und in ppm?", "which_source"),
        ("Ist das Licht im Atelier an?", "no_sensor"),
        ("Wie ist die Feuchte im Atelier?", "no_sensor"),
        ("Warum ist das Licht an?", "no_cause"),
        ("Wie hoch war der Wert gestern?", "historical"),
        ("Was kosten Aktien heute?", "no_source"),
        ("Ändere deinen Code", "unsupported"),
        ("Kaufe Brot", "unsupported"),
        ("Zeige meine Einkaufsliste", "no_source"),
        ("Setze Brot auf die Einkaufsliste?", "unsupported"),
        ("Timer bitte nicht starten", "unsupported"),
        ("Bin ich zu Hause?", "presence_help_disabled"),
        ("Ich bin abwesend", "denied"),
        ("Schalte nichts an", "unsupported"),
    )
    for line, expected in cases:
        speech, _ = await say(hass, entry, owner.id, line)
        assert speech == msg.say(expected), line
    assert rt.provider.calls == rt.paid.calls == 0


async def test_presence_controls_through_assist(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data
    rt.settings["presence_enabled"] = True
    msg = rt.messages("de").for_actor(True)
    for line, expected in (("Ich bin zu Hause", "present"), ("Ich bin abwesend", "away")):
        assert (await say(hass, entry, owner.id, line))[0] == msg.say("presence_saved")
        assert rt.db.override["state"] == expected
        assert (await say(hass, entry, owner.id, "Bin ich zu Hause?"))[0] == msg.say(
            "assessment", value=msg.say("state_" + expected)
        )
    assert (await say(hass, entry, owner.id, "Anwesenheitskorrektur löschen"))[0] == msg.say(
        "presence_saved"
    )
    assert not rt.db.override


async def test_target_bounds_and_partial_group(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data
    msg = rt.messages("de").for_actor(True)
    ids = [create(hass, "light", f"unit_{n}", f"Lampe {n}", "Flur") for n in range(25)]
    await rt.catalog.rebuild()
    await grant(rt, owner.id, ids, "control")
    for line in ("Schalte alle Lichter im Flur ein", "Schalte Licht im Flur ein"):
        assert (await say(hass, entry, owner.id, line))[0] == msg.say("too_many")
    await grant(rt, owner.id, ids[2:], "revoke")

    async def device(call):
        if call.data["entity_id"] == ids[1]:
            raise HomeAssistantError("test lamp disconnected")
        hass.states.async_set(call.data["entity_id"], "on")

    hass.services.async_register("light", "turn_on", device)
    answer, cid = await say(hass, entry, owner.id, "Schalte alle Lichter im Flur ein")
    assert answer == msg.say("partial", success=1, count=2)
    assert (await say(hass, entry, owner.id, "Wieder aus", cid))[0] == msg.say("which_target")


async def test_todo_invalid_inputs_never_write(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data
    msg = rt.messages("de").for_actor(True)
    eid = create(hass, "todo", "tasks", "Liste")
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [eid])
    await grant(rt, owner.id, [eid], "role", role="todo")
    rt.settings["todo_write"] = True

    async def unexpected(call):
        pytest.fail("unexpected write")

    hass.services.async_register("todo", "add_item", unexpected)
    assert (await say(hass, entry, owner.id, "Setze " + ("A" * 201) + " auf die Einkaufsliste"))[
        0
    ] == msg.say("too_long")
    assert (await say(hass, entry, owner.id, "Setze Brot und Milch auf die Einkaufsliste"))[0] == msg.say(
        "unsupported"
    )
