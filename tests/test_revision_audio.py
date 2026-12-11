"""Verify sample gain, native HA TTS options and single-use model startup."""

import io
import struct
import wave
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from homeassistant.components import conversation, tts
from homeassistant.core import Context
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.chat_session import async_get_chat_session
from test_history import payload
from test_household import create, say
from test_options import menu

from custom_components.friday_local.bindings import pin
from custom_components.friday_local.model import Rejected
from custom_components.friday_local.tts import attenuate


def wav_bytes(samples, width=2):
    out = io.BytesIO()
    with wave.open(out, "wb") as stream:
        stream.setparams((1, width, 22050, 0, "NONE", "not compressed"))
        stream.writeframes(struct.pack("<" + "h" * len(samples), *samples))
    return out.getvalue()


def samples(data):
    with wave.open(io.BytesIO(data), "rb") as stream:
        return struct.unpack("<" + "h" * stream.getnframes(), stream.readframes(stream.getnframes()))


def test_dynamic_quiet_pcm():
    data = wav_bytes([-30000, -1000, 0, 1000, 30000])
    assert samples(attenuate(data, 10)) == (-3000, -100, 0, 100, 3000)
    assert attenuate(data, 100) == data
    for invalid in (wav_bytes([100], 1), data[:-1], wav_bytes([])):
        with pytest.raises(ValueError):
            attenuate(invalid, 10)


async def test_quiet_tts_selected_via_ha_options_and_cache_keys(installed, monkeypatch):
    hass, entry, user = installed
    eid = create(hass, "tts", "local_voice", "Piper", platform="wyoming")
    other = create(hass, "tts", "other", "Other", platform="fixture")
    manager = hass.config_entries.options
    flow = await menu(hass, entry, "devices")
    invalid = await manager.async_configure(flow, {"source_tts": other})
    assert invalid["errors"] == {"base": "invalid_binding"}
    result = await manager.async_configure(flow, {"source_tts": eid, "reply_gain": 10})
    assert result["type"] == "create_entry"
    await hass.async_block_till_done()
    rt = entry.runtime_data
    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id("tts", "friday_local", entry.entry_id + "_quiet_speech")
    entity = tts.get_engine_instance(hass, entity_id)
    assert entity is not None
    data = wav_bytes([-16000, 0, 24000])
    provider = SimpleNamespace(
        default_language="de",
        supported_languages=["de"],
        async_get_supported_voices=lambda _: ["thorsten"],
        async_internal_get_tts_audio=AsyncMock(return_value=("wav", data)),
    )
    original = tts.get_engine_instance
    monkeypatch.setattr(tts, "get_engine_instance", lambda h, k: provider if k == eid else original(h, k))
    assert entity.default_language == "de" and entity.supported_languages == ["de"]
    assert entity.async_get_supported_voices("de") == ["thorsten"]
    rt.settings["presence_enabled"] = True
    rt.presence.rest = "awake"
    day = entity.default_options
    assert day["friday_gain"] == 100
    rt.presence.rest = "quiet"
    night = entity.default_options
    assert night != day and night["friday_gain"] == 10
    ext, quiet = await entity.async_get_tts_audio(
        "Im Flur sind es 21 Grad.", "de", {**day, "voice": "thorsten"}
    )
    assert ext == "wav" and samples(quiet) == (-1600, 0, 2400)
    provider.async_internal_get_tts_audio.assert_awaited_once_with(
        "Im Flur sind es 21 Grad.", "de", {"voice": "thorsten"}
    )
    rt.presence.rest = "unknown"
    assert entity.default_options == night
    rt.presence.rest = "awake"
    _, normal = await entity.async_get_tts_audio("Im Flur sind es 21 Grad.", "de", entity.default_options)
    assert normal == data

    async def utterances():
        yield "Das Modell startet. "
        rt.presence.rest = "quiet"
        yield "Die Antwort."

    assert entity.async_supports_streaming_input()
    stream = await entity.async_stream_tts_audio(tts.TTSAudioRequest("de", day, utterances()))
    parts = [part async for part in stream.data_gen]
    assert len(parts) == 3 and parts[0].startswith(b"RIFF")
    assert struct.unpack("<hhh", parts[1]) == (-16000, 0, 24000)
    assert struct.unpack("<hhh", parts[2]) == (-1600, 0, 2400)
    assert [call.args[0] for call in provider.async_internal_get_tts_audio.await_args_list[-2:]] == [
        "Das Modell startet.",
        "Die Antwort.",
    ]
    registry.async_remove(eid)
    assert entity.default_options["friday_source"] == "unavailable" and not entity.supported_languages
    with pytest.raises(HomeAssistantError):
        await entity.async_get_tts_audio("Wetter", "de", night)


async def test_offline_start_script_and_native_progress(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data
    sid = create(hass, "script", "wake_local", "Lokalen Modellserver starten", value="off")
    base = "http://127.0.0.1:19871/v1"
    rt.settings.update(
        cold=True, local_url=base, local_model="local", wake_script=pin(rt, sid, "script"), wake_base=base
    )
    started = []

    async def wake(call):
        assert call.context.user_id == owner.id and call.data["entity_id"] == sid
        started.append(sid)

    hass.services.async_register("script", "turn_on", wake)

    async def state(url, token):
        assert url == base
        if not started:
            raise Rejected("offline")
        return "ready"

    rt.provider.cold_state = state
    rt.provider.health_supported = False
    rt.provider.request = AsyncMock(return_value=payload("Rund 8849 Meter."))
    aid = er.async_get(hass).async_get_entity_id("conversation", "friday_local", entry.entry_id)
    text = "Wie hoch ist der Mount Everest?"
    context = Context(user_id=owner.id)
    deltas = []
    with async_get_chat_session(hass, None, context=context) as session:
        inp = conversation.ConversationInput(text, context, session.conversation_id, None, None, "de", aid)
        with conversation.async_get_chat_log(
            hass, session, inp, chat_log_delta_listener=lambda _, d: deltas.append(d)
        ) as log:
            first = await conversation.async_converse(
                hass, text, session.conversation_id, context, "de", aid
            )
            assert first.response.speech["plain"]["speech"] == "Rund 8849 Meter."
            assert log.content[-1].native and log.content[-1].content.endswith("Rund 8849 Meter.")
    assert started == [sid] and rt.provider.calls == 1
    assert [v.get("thinking_content") for v in deltas] == [rt.messages("de").say("cold_notice")]
    assert not any(d.get("content") for d in deltas)
    assert log.content[-1].content == "Rund 8849 Meter."
    await say(hass, entry, owner.id, "Und in welchem Land liegt er?", first.conversation_id)
    messages = rt.provider.request.await_args.args[3]["messages"]
    assert [m["content"] for m in messages[1:-1]] == [text, "Rund 8849 Meter."]
    rt.provider.last_activity = None
    rt.provider.cold_state = AsyncMock(side_effect=Rejected("offline"))
    await say(hass, entry, owner.id, text)
    assert started == [sid] and rt.provider.calls == 2
    rt.provider.next_wake = 0
    er.async_get(hass).async_remove(sid)
    await say(hass, entry, owner.id, text)
    assert started == [sid] and rt.paid.calls == 0


async def test_owner_general_knowledge_handoff_and_guest_isolation(installed):
    from test_revision_timers import converse

    hass, entry, owner = installed
    rt = entry.runtime_data
    rt.settings.update(local_url="http://127.0.0.1", local_model="model", handoff=True)
    rt.provider.health_supported = False
    rt.provider.request = AsyncMock(return_value=payload("Rund 8849 Meter."))
    question = "Wie hoch ist der Mount Everest?"
    await converse(hass, entry, owner.id, question, device="mobile_a")
    follow = "Und in welchem Land liegt er?"
    guest = await hass.auth.async_create_user("Guest")
    await converse(hass, entry, guest.id, follow, device="mobile_b")
    assert rt.provider.request.await_count == 1
    await converse(hass, entry, owner.id, follow, device="mobile_b")
    assert rt.provider.request.await_count == 2
    msgs = rt.provider.request.await_args.args[3]["messages"]
    assert [m["content"] for m in msgs[1:]] == [question, "Rund 8849 Meter.", follow]


async def test_device_bindings_do_not_retarget_wake_or_output(installed):
    from homeassistant.auth.const import GROUP_ID_USER
    from homeassistant.helpers import device_registry as dr
    from test_revision_timers import satellite

    from custom_components.friday_local.bindings import device_options

    hass, entry, owner = installed
    rt = entry.runtime_data
    sid, device = satellite(hass, entry, "bedroom")
    extra, second = satellite(hass, entry, "kitchen")
    guest = await hass.auth.async_create_user("Room service", group_ids=[GROUP_ID_USER])
    player = create(hass, "media_player", "kitchen", "Kitchen audio")
    er.async_get(hass).async_update_entity(player, device_id=second)
    script = create(hass, "script", "wake", "Model startup")
    rt.settings.update(satellite=sid, satellite_device_id=device, guest_user=guest.id, shared_timers=True)
    data = {
        "extra_satellites": [extra],
        "extra_players": [player],
        "source_tts": "",
        "start_script": script,
        "room_timers": True,
        "voice_followup": True,
        "followup_seconds": 10,
        "reply_gain": 10,
        "handoff": False,
    }
    with pytest.raises(Rejected, match="wake_requires_local"):
        device_options(rt, data)
    rt.settings.update(cold=True, local_url="http://127.0.0.1:8080/v1")
    opts = device_options(rt, data)
    assert opts["extra_player_pins"][extra]["device"] == second
    assert opts["extra_satellite_pins"][extra] == pin(rt, extra, "assist_satellite")
    rt.settings.update(opts)
    rt.settings["local_url"] = "http://127.0.0.1:8081/v1"
    with pytest.raises(Rejected, match="wake_rebind"):
        device_options(rt, data)
    rt.settings["local_url"] = opts["wake_base"]
    for change in (
        {"extra_satellites": [sid]},
        {"extra_satellites": []},
        {"extra_players": [player, player]},
    ):
        with pytest.raises(Rejected, match="invalid_binding"):
            device_options(rt, {**data, **change})
    registry = er.async_get(hass)
    new_device = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id, identifiers={("fixture", "replacement-voice")}
    )
    registry.async_update_entity(extra, device_id=new_device.id)
    with pytest.raises(Rejected, match="invalid_binding"):
        device_options(rt, data)
