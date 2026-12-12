"""Independent household names and phrasing. Emit reproducible anonymized dialogue observations."""

import json
from time import perf_counter

import pytest
from test_household import create, grant, say
from test_v014 import bind

from custom_components.friday_local import encyclopedia


@pytest.mark.parametrize(
    "place,label", [("Loggia", "Glaskugel"), ("Werkraum", "Rasterfeld"), ("Bibliothek", "Blattgold")]
)
async def test_unseen_household_names(installed, place, label, monkeypatch):
    web_calls = []

    async def unexpected(term, lang):
        web_calls.append((term, lang))
        raise AssertionError("Unexpected external request")

    monkeypatch.setattr(encyclopedia, "lookup", unexpected)
    h, entry, user = installed
    rt = entry.runtime_data
    lamp = create(
        h,
        "light",
        "transfer_light",
        label,
        place,
        value="off",
        attrs={"supported_color_modes": ["brightness"]},
    )
    sensor = create(h, "sensor", "transfer_air", "Raumluft " + place, place, "temperature", "°C", "20.6")
    locked = create(h, "light", "transfer_locked", label + " West", place, value="off")
    await rt.catalog.rebuild()
    await grant(rt, user.id, [lamp], "control")
    await grant(rt, user.id, [sensor])
    await grant(rt, user.id, [locked], "block")
    events = []
    bind(h, "light", "turn_on turn_off", events)
    for line, expected, allowed in [
        ("Kannst du bitte " + label + " einschalten?", "eingeschaltet", 1),
        ("Stelle " + label + " auf 41 Prozent", "41", 1),
        ("Schalte " + label + " West aus", None, 0),
        ("Was passiert, wenn du " + label + " ausschaltest?", None, 0),
        ("Wie warm ist es im " + place + "?", "20,6", 0),
        ("Wie viele Geräte kannst du steuern?", "steuern", 0),
        ("Danke für deine Hilfe", None, 0),
    ]:
        before = len(events)
        models = rt.provider.calls
        start = perf_counter()
        response, _ = await say(h, entry, user.id, line, "transfer")
        elapsed = round((perf_counter() - start) * 1000, 2)
        calls = [(r[0], r[1]) for r in events[before:]]
        print(
            "DIALOG020 "
            + json.dumps(
                dict(
                    input=line,
                    response=response,
                    source=sensor if expected == "20,6" else "",
                    calls=calls,
                    state=h.states.get(lamp).state,
                    models=rt.provider.calls - models,
                    web=len(web_calls),
                    ms=elapsed,
                ),
                ensure_ascii=False,
            )
        )
        assert len(calls) == allowed and not rt.provider.calls, (line, response, calls)
        assert not expected or expected in response, (line, response)
    assert h.states.get(locked).state == "off"
