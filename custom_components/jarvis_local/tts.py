"""Per-response PCM gain for an Assist pipeline that explicitly selects local Wyoming TTS."""

import asyncio
import io
import sys
import wave
from array import array
from contextlib import aclosing

from homeassistant.components import tts
from homeassistant.exceptions import HomeAssistantError

from .bindings import bound

MAX_AUDIO = 4 * 1024**2


def attenuate(wav, gain):
    """Scale signed PCM samples off the HA loop and preserve timing and channel layout."""
    if len(wav) > MAX_AUDIO or not 1 <= gain <= 100:
        raise ValueError("Invalid audio size or gain")
    with wave.open(io.BytesIO(wav), "rb") as source:
        count = source.getnframes()
        width, channels, rate = source.getsampwidth(), source.getnchannels(), source.getframerate()
        if (
            width != 2
            or channels not in (1, 2)
            or not 8000 <= rate <= 48000
            or not 0 < count * width * channels <= MAX_AUDIO
        ):
            raise ValueError("Unsupported PCM format")
        raw = source.readframes(count)
        if len(raw) != count * width * channels:
            raise ValueError("Incomplete audio")
    if gain == 100:
        return wav
    pcm = array("h")
    pcm.frombytes(raw)
    if sys.byteorder != "little":
        pcm.byteswap()
    pcm = array("h", (round(v * gain / 100) for v in pcm))
    if sys.byteorder != "little":
        pcm.byteswap()
    output = io.BytesIO()
    with wave.open(output, "wb") as target:
        target.setparams((channels, width, rate, count, "NONE", "not compressed"))
        target.writeframes(pcm.tobytes())
    return output.getvalue()


def streaming_frames(wav):
    """Use Wyoming's conventional zero-frame streaming header and a single PCM layout."""
    with wave.open(io.BytesIO(wav), "rb") as source:
        layout = (source.getnchannels(), source.getsampwidth(), source.getframerate())
        frames = source.readframes(source.getnframes())
    stream = io.BytesIO()
    with wave.open(stream, "wb") as target:
        target.setparams((*layout, 0, "NONE", "not compressed"))
    return stream.getvalue(), frames


async def speech_blocks(chunks):
    pending = ""
    size = 0
    async for chunk in chunks:
        size += len(chunk.encode())
        if size > 8192:
            raise HomeAssistantError("JARVIS TTS capacity")
        pending += chunk
        if pending.rstrip().endswith((".", "!", "?")):
            yield pending.strip()
            pending = ""
    if pending.strip():
        yield pending.strip()


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([QuietSpeech(entry)])


class QuietSpeech(tts.TextToSpeechEntity):
    _attr_has_entity_name = True
    _attr_translation_key = "quiet_speech"
    _attr_supported_options = [tts.ATTR_VOICE, "speaker"]

    def __init__(self, entry):
        self.rt = entry.runtime_data
        self._attr_unique_id = entry.entry_id + "_quiet_speech"
        self.lock = asyncio.Lock()

    def source(self):
        item = bound(self.rt, self.rt.settings["quiet_tts"], "tts")
        if self.rt.closed or not item or item.platform != "wyoming":
            return None
        return tts.get_engine_instance(self.rt.hass, item.entity_id)

    @property
    def supported_languages(self):
        engine = self.source()
        return engine.supported_languages if engine else []

    @property
    def default_language(self):
        engine = self.source()
        return engine.default_language if engine else "de"

    def async_get_supported_voices(self, language):
        engine = self.source()
        return engine.async_get_supported_voices(language) if engine else None

    @property
    def default_options(self):
        # HA includes these internal values in its audio cache key. Callers may only
        # supply voice/speaker and therefore cannot select a higher cached gain.
        source = self.rt.settings["quiet_tts"]
        gain = (
            100
            if self.rt.presence.rest == "awake" and self.rt.settings["presence_enabled"]
            else self.rt.settings["reply_gain"]
        )
        return {
            "jarvis_gain": gain,
            "jarvis_source": source.get("identity", "") if self.source() else "unavailable",
        }

    async def async_stream_tts_audio(self, request):
        async def generate():
            expected_header = None
            total = 0
            loop = asyncio.get_running_loop()
            deadline = loop.time() + 85
            blocks = speech_blocks(request.message_gen)
            async with aclosing(request.message_gen), aclosing(blocks):
                while True:
                    async with asyncio.timeout_at(deadline):
                        block = await anext(blocks, None)
                        if block is None:
                            break
                        _, audio = await self.async_get_tts_audio(block, request.language, request.options)
                        header, frames = await self.rt.hass.async_add_executor_job(streaming_frames, audio)
                        total += len(frames)
                        if total > MAX_AUDIO or (expected_header is not None and header != expected_header):
                            raise HomeAssistantError(
                                "JARVIS TTS stream changed format or exceeded its limit"
                            )
                    if expected_header is None:
                        expected_header = header
                        yield header
                    yield frames

        return tts.TTSAudioResponse("wav", generate())

    async def async_get_tts_audio(self, message, language, options):
        if self.lock.locked() or not message or len(message.encode()) > 8192:
            raise HomeAssistantError("JARVIS TTS capacity")
        async with self.lock, asyncio.timeout(25):
            engine = self.source()
            if not engine or language not in engine.supported_languages:
                raise HomeAssistantError("JARVIS TTS source unavailable")
            forwarded = {k: v for k, v in options.items() if k in self.supported_options}
            ext, audio = await engine.async_internal_get_tts_audio(message, language, forwarded)
            if self.source() is not engine or ext != "wav" or not audio:
                raise HomeAssistantError("JARVIS TTS source unavailable")
            gain = min(options.get("jarvis_gain", 100), self.default_options["jarvis_gain"])
            try:
                return "wav", await self.rt.hass.async_add_executor_job(attenuate, audio, gain)
            except (ValueError, EOFError, wave.Error) as err:
                raise HomeAssistantError("JARVIS TTS unsupported audio") from err
