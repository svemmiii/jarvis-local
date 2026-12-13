"""X04–X11: read live state in the right conversation without repeating a command."""

import re
from copy import deepcopy

import pytest
from homeassistant.components.media_player.const import MediaPlayerEntityFeature as Media
from homeassistant.helpers import entity_registry as er
from test_household import create, grant
from test_v014 import bind, lamp
from test_v021_homes import converse
from test_v022_job_dialog import pair
from test_v022_unit_dialog import session


@pytest.mark.parametrize("lang", ["de", "en"])
async def test_live_light(installed, lang):
    rt, eid, log, ask = await lamp(installed)
    h, entry, user = installed
    rt.settings.update(language=lang, diagnostic_trace=True)
    await ask("Stelle das Fensterlicht auf 45 Prozent")
    assert len(log) == 1 and log[0][-1]["brightness_pct"] == 45

    async def read(de, en, expected):
        result = await converse(h, entry, user, lang, de if lang == "de" else en, "chat14")
        assert "Fensterlicht" in result and expected in result.replace(" ", "").lower(), result
        assert len(log) == 1 and not rt.provider.calls

    base = {
        **h.states.get(eid).attributes,
        "brightness": 153,
        "color_mode": "color_temp",
        "color_temp_kelvin": 3407,
    }
    h.states.async_set(eid, "on", base)
    await read("Wie viel Prozent sind das jetzt?", "What percentage is that now?", "60%")
    await read("Wie warm leuchtet sie?", "What is its color temperature?", "3407kelvin")
    h.states.async_set(eid, "on", {**base, "brightness": 1, "color_temp_kelvin": 4220})
    await read("Und auf wie viel Kelvin steht sie?", "What is its colour temperature now?", "4220kelvin")
    await read("Wie hell ist sie?", "How bright is it?", "1%")
    h.states.async_set(eid, "on", {**base, "brightness": 255})
    await read("Wie hoch ist ihre Helligkeit?", "What is its brightness?", "100%")
    await read("Wie viel Prozent sind das?", "What percentage is it?", "100%")
    h.states.async_set(eid, "off", base)
    await read(
        "Wie hell leuchtet die Lampe?",
        "How bright is the lamp?",
        "ausgeschaltet" if lang == "de" else "off",
    )
    assert not session(installed).pending


@pytest.mark.parametrize(
    "status,fields,line",
    [
        ("on", {"brightness": True}, "Wie hell ist sie?"),
        ("on", {"brightness": -2}, "Wie hell ist sie?"),
        ("on", {"brightness": 256}, "Wie hell ist sie?"),
        ("on", {"brightness": None}, "Wie hell ist sie?"),
        ("on", {"brightness": float("nan")}, "Wie hell ist sie?"),
        ("on", {"color_mode": "rgb"}, "Wie warm leuchtet sie?"),
        ("on", {"color_mode": None}, "Wie warm leuchtet sie?"),
        ("on", {"color_temp_kelvin": 6001}, "Welche Farbtemperatur hat sie?"),
        ("on", {"min_color_temp_kelvin": None}, "Wie warm leuchtet sie?"),
        ("on", {"supported_color_modes": ["brightness"]}, "Welche Farbtemperatur hat sie?"),
        ("unavailable", {}, "Wie hell ist sie?"),
        ("unknown", {}, "Wie warm leuchtet sie?"),
        ("off", {}, "Wie hell ist sie?"),
    ],
)
async def test_invalid_stale_or_inactive(installed, status, fields, line):
    rt, eid, log, ask = await lamp(installed)
    h = rt.hass
    await ask("Schalte das Fensterlicht ein")
    h.states.async_set(
        eid,
        status,
        {
            **h.states.get(eid).attributes,
            "brightness": 191,
            "color_mode": "color_temp",
            "color_temp_kelvin": 3890,
            **fields,
        },
    )
    out = await ask(line)
    assert not re.search(r"\d|%|°C", out), out
    assert len(log) == 1 and not rt.provider.calls
    assert (
        "ausgeschaltet" in out
        if status == "off"
        else any(s in out for s in ("verfügbar", "nicht", "unterstützt"))
    )


@pytest.mark.parametrize("change", ["revoke", "identity", "conversation", "group", "topic", "language"])
async def test_bound_light_only(installed, change):
    rt, eid, log, ask = await lamp(installed)
    h, _, user = installed
    await ask("Stelle das Fensterlicht auf 45 Prozent")
    if change == "revoke":
        await grant(rt, user.id, [eid], "revoke")
    elif change == "identity":
        er.async_get(h).async_update_entity(eid, new_unique_id="different-light")
    elif change == "group":
        session(installed).ids *= 2
    elif change == "language":
        rt.settings.update(language="en")
    elif change == "topic":
        assert "11" in await ask("Was ist 8 plus 3?")
    r = await ask("Wie hell ist sie?", "other" if change == "conversation" else "chat14")
    assert "45" not in r and "Fensterlicht" not in r and len(log) == 1, r
    assert not rt.provider.calls


@pytest.mark.parametrize("flags", [Media.VOLUME_STEP, Media.VOLUME_SET])
@pytest.mark.parametrize("lang", ["de", "en"])
async def test_volume_and_step(installed, flags, lang):
    h, entry, user = installed
    rt = entry.runtime_data
    tv = create(
        h,
        "media_player",
        "movie",
        "Fernseher",
        "Kino",
        "tv",
        value="paused",
        attrs={"supported_features": flags, "volume_level": 0.2},
    )
    await rt.catalog.rebuild()
    await grant(rt, user.id, [tv], "control")
    log = []
    bind(h, "media_player", "volume_set volume_up volume_down", log)

    async def ask(text):
        rt.settings.update(language=lang)
        return await converse(h, entry, user, lang, text, "chat14")

    out = await ask("Mach den Fernseher lauter")
    assert len(log) == 1, out
    h.states.async_set(tv, "playing", {"volume_level": 0.375, "supported_features": flags})
    if lang == "de":
        assert "37,5 %" in await ask("Wie laut ist er gerade?")
    else:
        assert "37.5%" in await ask("What is its volume now?")
    h.states.async_set(tv, "playing", {"volume_level": 0, "supported_features": flags})
    assert "0%" in (
        await ask("Wie viel Prozent sind das?" if lang == "de" else "What percentage is it?")
    ).replace(" ", "")
    h.states.async_set(tv, "playing", {"volume_level": 1.1, "supported_features": flags})
    assert "%" not in await ask("Wie hoch ist die Lautstärke?")
    assert len(log) == 1 and not rt.provider.calls


async def test_time_left_only_changes_the_context(installed):
    rt, log, ask = await pair(installed)
    h, entry, user = installed
    original = deepcopy(rt.db.jobs)
    for line in (
        "Wie viel Zeit bleibt mir?",
        "Wieviel Zeit bleibt uns noch?",
        "Wie lange habe ich noch?",
        "Wie lang läuft er noch?",
    ):
        reply = await ask(line)
        assert "Reis" in reply and "Minut" in reply and "Brot" not in reply, reply
    rt.settings.update(language="en")
    assert "Reis" in await converse(
        h, entry, user, "en", "How much time is left on the Reis timer?", "chat14"
    )
    for line in ("What time is left?", "How much time do we have left?"):
        reply = await converse(h, entry, user, "en", line, "chat14")
        assert "Reis" in reply and "minute" in reply and "Brot" not in reply, reply
    rt.settings.update(language="de")
    for line in (
        "Wie lang ist der Timer noch?",
        "Wie viel Zeit bleibt mir noch auf dem Timer?",
        "How long is left on the timer?",
    ):
        reply = await ask(line)
        assert "Brot" in reply and "Reis" in reply, reply
        assert session(installed).pending["type"] == "job_choice"
        reply = await ask("Nummer 1")
        assert "Brot" in reply and "Reis" not in reply and "Minut" in reply, reply
    assert rt.db.jobs == original and not log and not rt.provider.calls


async def test_timer_scope_after_pause(installed):
    rt, _, log, ask = await lamp(installed)
    rt.settings.update(everyday=True, jobs=True)
    await ask("Stelle einen Timer namens Mais für acht Minuten")
    await ask("Pausiere ihn")
    before = deepcopy(rt.db.jobs)
    text = await ask("Wie lang ist der Timer noch?")
    assert "Mais" in text and "pausiert" in text and "Minut" in text, text
    assert "Mais" not in await ask("Wie viel Zeit bleibt mir?", "new")
    rt.settings.update(owner_timer=False)
    assert "Mais" not in await ask("Wie viel Zeit bleibt mir?")
    assert before == rt.db.jobs and not log
