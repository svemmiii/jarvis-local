"""X05–X10. Service calls and live results, no real devices required."""

import asyncio
from unittest.mock import AsyncMock

import pytest
from homeassistant.components.media_player.const import MediaPlayerEntityFeature as Media
from homeassistant.helpers import entity_registry as er
from test_household import create, grant
from test_v014 import bind, lamp
from test_v021_devices import dialogue

from custom_components.friday_local import admin


async def test_relative_light_sequence_and_proven_off(installed):
    rt, eid, log, ask = await lamp(installed)
    await ask("Schalte das Fensterlicht ein")
    h = rt.hass
    h.states.async_set(
        eid,
        "on",
        {
            **h.states.get(eid).attributes,
            "brightness": 123,
            "color_mode": "color_temp",
            "color_temp_kelvin": 4000,
        },
    )
    for line, field, expected in [
        ("Mach 100%", "brightness_pct", 100),
        ("Mach so hell es geht", "brightness_pct", 100),
        ("Die blendet, mach was dunkler", "brightness_pct", 95),
        ("Stell sie auf die Hälfte", "brightness_pct", 50),
        ("Halbiere die Helligkeit von Fensterlicht", "brightness_pct", 25),
        ("Mach sie um 15 Prozent heller", "brightness_pct", 40),
        ("Kannst du ein wenig wärmer machen?", "color_temp_kelvin", 3835),
        ("Mach sie kälter", "color_temp_kelvin", 4165),
        ("Stell die Helligkeit vom Fensterlicht auf das Maximum", "brightness_pct", 100),
        ("Mach das Fensterlicht so hell wie möglich", "brightness_pct", 100),
        ("Wieder aus", None, None),
    ]:
        n = len(log)
        out = await ask(line)
        assert len(log) == n + 1 and log[-1][1] == eid, (line, out, log[-1:])
        if field:
            assert log[-1][3].get(field) == expected, (line, log[-1])
    assert log[-1][0] == "turn_off"
    n = len(log)
    for line in ("Nochmal aus", "Schalte das Fensterlicht aus", "Mach die bitte wieder aus"):
        assert "bereits" in await ask(line)
    assert len(log) == n and rt.provider.calls == 0


async def test_current_bounds_unsupported_and_unknown(installed):
    rt, eid, log, ask = await lamp(installed)
    h = rt.hass
    base = h.states.get(eid).attributes
    for status, attrs, line, answer in [
        ("off", {"brightness": 200}, "Mach Fensterlicht dunkler", "aus"),
        ("off", {"color_temp_kelvin": 4000}, "Fensterlicht wärmer", "aus"),
        ("on", {}, "Mach Fensterlicht heller", "Helligkeit"),
        ("on", {"brightness": 999}, "Mach Fensterlicht heller", "Helligkeit"),
        ("on", {}, "Mach Fensterlicht wärmer", "Kelvin"),
        ("on", {"color_temp_kelvin": 6000}, "Mach Fensterlicht kälter", "Kelvin"),
        ("on", {"supported_color_modes": ["brightness"]}, "Mach Fensterlicht kälter", "Farbtemperatur"),
        ("unavailable", {}, "Mach Fensterlicht dunkler", "verfügbar"),
    ]:
        h.states.async_set(eid, status, {**base, **attrs})
        out = await ask(line)
        assert not log and answer in out, (line, out)
    base = {**base, "color_mode": "color_temp"}
    for attrs, line, key, target in [
        ({"brightness": 3}, "Mach Fensterlicht dunkler", "brightness_pct", 1),
        ({"brightness": 245}, "Mach Fensterlicht heller", "brightness_pct", 100),
        ({"color_temp_kelvin": 2110}, "Mach Fensterlicht wärmer", "color_temp_kelvin", 2100),
        ({"color_temp_kelvin": 5390}, "Mach Fensterlicht kälter", "color_temp_kelvin", 5400),
        (
            {"color_temp_kelvin": 4000, "max_color_temp_kelvin": 5405},
            "Mach Fensterlicht kälter",
            "color_temp_kelvin",
            4331,
        ),
    ]:
        h.states.async_set(eid, "on", {**base, **attrs})
        n = len(log)
        out = await ask(line)
        assert len(log) == n + 1 and log[-1][0] == "turn_on" and log[-1][3][key] == target, (out, log[-1:])
    n = len(log)
    for line in (
        "Mach sie nicht heller",
        "Warum ist Licht an?",
        "Kannst du mir erklären, wie das Fensterlicht heller wird?",
        "Mach sie um 101 Prozent heller",
        "Mach sie -8%",
        "Mach sie 125%",
        "Ist sie wärmer?",
    ):
        await ask(line)
        assert len(log) == n, line
    assert not rt.provider.calls


async def player(installed, feature, level=0.36):
    h, entry, user = installed
    rt = entry.runtime_data
    log = []
    eid = create(
        h,
        "media_player",
        "screen_east",
        "Fernseher",
        "Studio",
        "tv",
        value="playing",
        attrs={"supported_features": feature, "volume_level": level},
    )
    er.async_get(h).async_update_entity(eid, aliases={"Leinwand"})
    await rt.catalog.rebuild()
    p = await admin.prepare(rt, user.id, "selected", "control", [eid], purpose="media")
    await admin.apply(rt, user.id, p["token"])
    bind(h, "media_player", "volume_up volume_down volume_set turn_on volume_mute select_source", log)
    return rt, eid, log, dialogue(installed)


async def test_step_exact_id_polite_and_owner_alias(installed):
    rt, eid, log, ask = await player(installed, Media.VOLUME_STEP | Media.VOLUME_SET)
    for phrase, service, target in [
        ("Mach den Fernseher ein wenig leiser", "volume_down", None),
        ("Kannst du den Fernseher leiser machen?", "volume_down", None),
        ("Noch leiser", "volume_down", None),
        ("Mach media_player.screen_east lauter", "volume_up", None),
        ("Könntest du die Leinwand etwas leiser machen?", "volume_down", None),
        ("Stelle die Lautstärke vom Fernseher auf 38 %", "volume_set", 0.38),
        ("Turn the TV down", "volume_down", None),
        ("Could you make it a little louder?", "volume_up", None),
    ]:
        n = len(log)
        line = await ask(phrase)
        assert len(log) == n + 1 and log[-1][:2] == (service, eid), (phrase, line, log)
        assert log[-1][-1].get("volume_level") == target
    n = len(log)
    for phrase in (
        "Mach media_player.does_not_exist leiser",
        "Mach den Fernseher nicht leiser",
        "Ist der Fernseher leiser?",
        "Mach den Fernseher lauter oder leiser",
        "Erkläre mir, wie ich den Fernseher leiser machen kann",
        "Stell den Fernseher auf 141 %",
    ):
        await ask(phrase)
        assert len(log) == n, phrase
    assert not rt.provider.calls


@pytest.mark.parametrize(
    "level,target", [(0.328, 0.278), (0.023, 0.0), (0, None), (None, None), (1.2, None)]
)
async def test_volume_fallback_bounds(installed, level, target):
    rt, eid, log, ask = await player(installed, Media.VOLUME_SET, level)
    line = await ask("Mach den Fernseher ein bisschen leiser")
    if target is None:
        assert not log and "Lautstärke" in line, line
    else:
        assert len(log) == 1 and log[0][:2] == ("volume_set", eid)
        assert log[0][-1]["volume_level"] == pytest.approx(target)
    assert not rt.provider.calls


async def test_volume_is_not_power_or_mute(installed):
    rt, eid, log, ask = await player(installed, Media.TURN_ON | Media.VOLUME_MUTE)
    assert "Lautstärke" in await ask("Mach den Fernseher leiser")
    rt.hass.states.async_set(eid, "standby", {"supported_features": Media.VOLUME_STEP})
    assert "Standby" in await ask("Mach den Fernseher lauter")
    # R23-09 supersedes the former suppression of native steps at 0/1.
    # A stale endpoint is no proof of a physical limit. The synthetic device
    # returns out-of-range data, which must not count as confirmation.
    assert not log
    rt.settings.update(confirmation_seconds=0.07)
    for value, word in ((1, "lauter"), (0, "leiser")):
        rt.hass.states.async_set(
            eid, "playing", {"supported_features": Media.VOLUME_STEP, "volume_level": value}
        )
        assert "nicht bestätigt" in await ask("Mach den Fernseher " + word)
    assert [row[:2] for row in log] == [("volume_up", eid), ("volume_down", eid)]


async def test_volume_timeout_and_revocation_while_queued(installed):
    h, entry, user = installed
    rt, eid, log, ask = await player(installed, Media.VOLUME_STEP)
    rt.settings.update(confirmation_seconds=0.1, diagnostic_trace=True)
    no_feedback = AsyncMock()
    h.services.async_remove("media_player", "volume_down")
    h.services.async_register("media_player", "volume_down", no_feedback)
    answer = await ask("Mach den Fernseher leiser")
    assert "nicht bestätigt" in answer and no_feedback.await_count == 1
    await ask("Ja")
    assert no_feedback.await_count == 1
    await grant(rt, user.id, [eid], "block")
    await ask("Mach media_player.screen_east leiser")
    assert no_feedback.await_count == 1 and not log
    p = await admin.prepare(rt, user.id, "selected", "control", [eid], purpose="media")
    await admin.apply(rt, user.id, p["token"])
    rt.settings["confirmation_seconds"] = 2
    gate = asyncio.Event()

    class Queue:
        async def __aenter__(self):
            gate.set()
            await released.wait()

        async def __aexit__(self, *args):
            pass

    released = asyncio.Event()
    rt.hardware_slots = Queue()
    task = asyncio.create_task(ask("Mach den Fernseher lauter"))
    await asyncio.wait_for(gate.wait(), 2)
    await grant(rt, user.id, [eid], "block")
    released.set()
    await task
    assert not log and rt.traces[-1][1]["sent"] == 0


async def test_fill_missing_target_once_and_after_abort(installed):
    rt, eid, log, ask = await lamp(installed)
    await ask("Mach das Licht im Salon an")
    await ask("Stopp")
    assert "Welches Gerät" in await ask("Mach die bitte wieder aus")
    await ask("Fensterlicht")
    assert [r[:2] for r in log] == [("turn_on", eid), ("turn_off", eid)]
    await ask("Stopp")
    await ask("Wieder an")
    await ask("Nein")
    await ask("Fensterlicht")
    assert len(log) == 2


async def test_registry_device_and_renamed_alias(installed):
    from homeassistant.helpers import device_registry as dr

    h, entry, user = installed
    rt = entry.runtime_data
    log = []
    bind(h, "media_player", "volume_up volume_down", log)
    device = dr.async_get(h).async_get_or_create(
        config_entry_id=entry.entry_id, identifiers={("fixture", "cinema")}, name="Projektor Nord"
    )
    eid = create(
        h,
        "media_player",
        "node_a",
        "Ausgabe",
        "Studio",
        "tv",
        value="paused",
        attrs={"supported_features": Media.VOLUME_STEP, "volume_level": 0.3},
    )
    er.async_get(h).async_update_entity(eid, device_id=device.id)
    await rt.catalog.rebuild()
    p = await admin.prepare(rt, user.id, "selected", "control", [eid], purpose="media")
    await admin.apply(rt, user.id, p["token"])
    ask = dialogue(installed)
    await ask("Mach den Projektor Nord leiser")
    assert [r[:2] for r in log] == [("volume_down", eid)]
    dr.async_get(h).async_update_device(device.id, name_by_user="Filmabend")
    await h.async_block_till_done()
    await rt.catalog.rebuild(incremental=True)
    await ask("Mach den Projektor Nord lauter")
    assert len(log) == 1
    await ask("Stopp")
    await ask("Mach Filmabend lauter")
    assert len(log) == 2 and log[1][:2] == ("volume_up", eid)
