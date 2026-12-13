"""Follow-up to 022-a. Keep A051 and A062 as one-turn failures in the original evaluation."""

import json
from unittest.mock import AsyncMock

import pytest
from corpus_022 import frozen, home
from language_022 import setup, stored
from test_household import grant
from test_v014 import bind
from test_v021_homes import converse

from custom_components.friday_local import encyclopedia

CASES = {row["id"]: row for row in frozen() if row["id"] in {"A051", "A062"}}


@pytest.mark.parametrize("blocked", [False, True])
@pytest.mark.parametrize("index", range(6))
@pytest.mark.parametrize("case", ["A051", "A062"])
async def test_complete_light_unit(installed, monkeypatch, index, case, blocked):
    h, entry, user = installed
    await setup(installed, index)
    rt = entry.runtime_data
    lang = rt.settings["language"]
    names = home(index)
    light = names["LI"]
    calls = []
    bind(h, "light", "turn_on turn_off", calls)
    model = AsyncMock(side_effect=AssertionError("unexpected model request"))
    lookup = AsyncMock(side_effect=AssertionError("unexpected lookup"))
    rt.provider.request = model
    monkeypatch.setattr(encyclopedia, "lookup", lookup)
    original = CASES[case]
    brightness = case == "A051"
    expected = 46 if brightness else 3100
    assert original["expect"] == ("b:46" if brightness else "k:3100")
    label = names["L"]
    assert rt.db.grants[light].level == 2
    if blocked:
        await grant(rt, user.id, [light], "block")
        assert rt.db.grants[light].rule == "deny"

    async def speak(line):
        return await converse(h, entry, user, lang, line, "light-units")

    if brightness:
        await speak(f"Schalte die {label} ein" if lang == "de" else f"Turn on the {label}")
        assert len(calls) == (0 if blocked else 1)
        if not blocked:
            assert calls[0][:2] == ("turn_on", light)
        calls.clear()
    text = original["utterance"].replace(home(original["home"])["L"], label)
    if lang == "en":
        text = "Set it to 46 perccent" if brightness else f"Set the {label} to 3100 kelbin"
    initial = stored(rt)
    answer = await speak(text)
    assert (rt.traces[-1][1]["pending_slot"] == "unit") == (not blocked), answer
    assert not calls and stored(rt) == initial
    await speak("Ja" if lang == "de" else "Yes")
    assert not calls and stored(rt) == initial
    unit = ("Prozent" if lang == "de" else "Percent") if brightness else "Kelvin"
    result = await speak(unit)
    if not blocked:
        assert len(calls) == 1 and calls[0][:2] == ("turn_on", light), result
        field = "brightness_pct" if brightness else "color_temp_kelvin"
        assert calls[0][3][field] == expected
        assert rt.traces[-1][1]["slot_reason"] == "answered"
        assert rt.traces[-1][1]["semantic_status"] == "state_confirmed"
    await speak(unit)
    assert len(calls) == (0 if blocked else 1) and stored(rt) == initial
    assert not rt.planner.tasks and not rt.db.jobs
    lookup.assert_not_awaited()
    model.assert_not_awaited()
    print(
        "LIGHT11 "
        + json.dumps(
            dict(
                home=index,
                case=case,
                language=lang,
                blocked=blocked,
                corrected_value=expected if not blocked else None,
                dispatch=len(calls),
                web=lookup.await_count,
                model=model.await_count,
            )
        )
    )
