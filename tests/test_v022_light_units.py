"""X03–X07. Safe correction of a unit in follow-up and verb-final commands."""

from time import monotonic

import pytest
from homeassistant.helpers import entity_registry as er
from test_household import create, grant
from test_v014 import lamp
from test_v021_homes import converse
from test_v022_unit_dialog import session


@pytest.mark.parametrize(
    "lang, text, reply, field, value, prior",
    [
        ("de", "Mach die auf 38 Proozent", "Prozent", "brightness_pct", 38, True),
        ("de", "Mache sie bitte auf 64 Proznet", "64 %", "brightness_pct", 64, True),
        ("de", "Setz es auf 2750 Kelivn", "Kelvin", "color_temp_kelvin", 2750, True),
        ("de", "Das Fensterlicht auf 3300 Kelbin stellen", "3300 Kelvin", "color_temp_kelvin", 3300, False),
        ("de", "Fensterlicht bitte auf 17 Pro zent dimmen", "Prozent", "brightness_pct", 17, False),
        (
            "de",
            "Die Helligkeit vom Fensterlicht auf 31 Proznt setzen",
            "Prozent",
            "brightness_pct",
            31,
            False,
        ),
        (
            "de",
            "Stelle die Farbtemperatur von Fensterlicht auf 4150 Kelvn",
            "Kelvin",
            "color_temp_kelvin",
            4150,
            False,
        ),
        ("de", "Mach das Fensterlicht auf 58 Prozetn", "Prozent", "brightness_pct", 58, False),
        ("en", "Set it to 45 percnet", "percent", "brightness_pct", 45, True),
        ("en", "Set the brightness of Fensterlicht to 73 percnet", "percent", "brightness_pct", 73, False),
        (
            "en",
            "Set the color temperature of Fensterlicht to 2735 kelvn",
            "2735 Kelvin",
            "color_temp_kelvin",
            2735,
            False,
        ),
    ],
)
async def test_unit_only_then_one_exact_call(installed, lang, text, reply, field, value, prior):
    h, entry, user = installed
    rt, eid, calls, _ = await lamp(installed)
    rt.settings.update(language=lang, diagnostic_trace=True)

    async def speak(line):
        return await converse(h, entry, user, lang, line, "units11")

    if prior:
        await speak("Schalte das Fensterlicht ein" if lang == "de" else "Turn on Fensterlicht")
        assert len(calls) == 1
        calls.clear()
    response = await speak(text)
    slot = session(installed, "units11").pending
    assert slot.get("type") == "unit" and slot["value"] == value and slot["item"].entity_id == eid, response
    assert "Fensterlicht" in response and str(value) in response
    await speak("Ja" if lang == "de" else "Yes")
    assert session(installed, "units11").pending is slot and not calls
    done = await speak(reply)
    assert len(calls) == 1 and calls[0][1] == eid and calls[0][3][field] == value, done
    assert rt.traces[-1][1]["slot_reason"] == "answered"
    await speak(reply)
    assert not session(installed, "units11").pending and len(calls) == 1
    assert not rt.db.jobs and not rt.provider.calls


@pytest.mark.parametrize(
    "reason", ["alone", "session", "topic", "changed", "expiry", "collision", "blocked", "manual", "cancel"]
)
async def test_pronoun_never_picks_a_replacement(installed, reason):
    h, _, user = installed
    rt, eid, calls, ask = await lamp(installed)
    if reason != "alone":
        await ask("Schalte das Fensterlicht ein")
        assert calls
        calls.clear()
    if reason == "topic":
        await ask("Was ist 13 plus 11?")
    if reason == "collision":
        other = create(
            h, "light", "similar", "Die", "Atelier", attrs={"supported_color_modes": ["brightness"]}
        )
        await rt.catalog.rebuild()
        await grant(rt, user.id, [other], "control")
    cid = "other" if reason == "session" else "chat14"
    await ask("Mach die auf 37 Proozent", cid)
    slot = session(installed, cid).pending
    if reason in {"alone", "session", "topic", "collision"}:
        assert slot.get("type") != "unit"
    else:
        assert slot.get("type") == "unit"
        if reason == "changed":
            er.async_get(h).async_update_entity(eid, name="Blaue Lampe")
        elif reason == "expiry":
            slot["expires"] = monotonic() - 1
        elif reason == "blocked":
            await grant(rt, user.id, [eid], "block")
        elif reason == "manual":
            h.states.async_set(eid, "off", dict(h.states.get(eid).attributes))
        else:
            await ask("Nein", cid)
    await ask("Prozent", cid)
    assert not calls and not rt.planner.tasks


@pytest.mark.parametrize(
    "text",
    [
        "Das Fensterlicht nicht auf 30 Perzent stellen",
        "Das Fensterlicht auf -42 Prozetn setzen",
        "Das Fensterlicht auf 3,5 Prozetn stellen",
        "Das Fensterlicht auf 37 Prozetn stellen?",
        "Das Fensterlicht auf 23 Prozetn und 50 Prozent stellen",
        "Das Fensterlicht auf 38 Prozetn stellen wenn ich komme",
        "Die Farbtemperatur von Fensterlicht auf 26 Proznet stellen",
        "Stelle die Helligkeit von Fensterlicht auf 3320 Kevlin",
        "Das Fensterlicht auf 3300 Kelbin dimmen",
        "Das Fensterlicht auf 9000 Kelbin stellen",
        "Die Fensterlichtt auf 27 Proznet stellen",
        "Das Fensterlicht auf 30 Proznet stellen oder abschalten",
    ],
)
async def test_no_contradictory_or_compound_setting(installed, text):
    rt, eid, calls, ask = await lamp(installed)
    await ask(text)
    assert session(installed).pending.get("type") != "unit"
    await ask("Kelvin" if "Kel" in text or "Kev" in text else "Prozent")
    assert not calls and not rt.db.jobs and not rt.planner.tasks
