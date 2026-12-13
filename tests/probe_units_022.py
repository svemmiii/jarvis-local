"""Follow-up experiment for 022-a. This never changes the original single-turn score."""

import json
from time import time
from unittest.mock import AsyncMock, patch

import pytest
from corpus_022 import frozen, home
from language_022 import setup, stored
from test_household import grant
from test_v014 import bind
from test_v021_homes import converse

from custom_components.friday_local import encyclopedia, plans

# Run both the explicit grant and an explicit denial for every household.
SOURCE = next(row for row in frozen() if row["id"] == "A225")


@pytest.mark.parametrize("denied", [False, True])
@pytest.mark.parametrize("index", range(6))
async def test_extra_unit_turn(installed, monkeypatch, index, denied):
    h, entry, user = installed
    rt = entry.runtime_data
    await setup(installed, index)
    lang = "de" if index < 4 else "en"
    names = home(index)
    lamp = names["LI"]
    calls = []
    bind(h, "light", "turn_on turn_off", calls)
    lookup = AsyncMock(side_effect=AssertionError("no external lookup"))
    monkeypatch.setattr(encyclopedia, "lookup", lookup)
    rt.provider.request = AsyncMock(side_effect=AssertionError("no model for this operation"))
    rt.provider.health_supported = False
    assert rt.db.grants[lamp].level == 2
    if denied:
        await grant(rt, user.id, [lamp], "block")
        assert rt.db.grants[lamp].rule == "deny"
    assert SOURCE["expect"] == "delay:960" and SOURCE["home"] == 1
    # Keep the original phrasing in home 1. Vary only the lamp in the other
    # German homes, keep the same target duration for the English translations.
    original = SOURCE["utterance"].replace(home(1)["L"], names["L"])
    if lang == "en":
        original = f"Turn the {names['L']} on after sixteen minuttes"

    async def speak(line):
        return await converse(h, entry, user, lang, line, "extra-unit")

    initial = stored(rt)
    first = await speak(original)
    assert stored(rt) == initial and not calls
    assert (rt.traces[-1][1]["pending_slot"] == "unit") == (not denied), first
    yes = "Ja" if lang == "de" else "Yes"
    answer = "Minuten" if lang == "de" else "Minutes"
    if not denied:
        await speak(yes)
        assert not calls and stored(rt) == initial
        assert rt.traces[-1][1]["pending_slot"] == "unit"
        start = time()
        result = await speak(answer)
        assert len(rt.planner.tasks) == 1 and not calls and not rt.db.jobs, result
        ((key, row),) = rt.planner.tasks.items()
        assert row["entity"] == lamp and row["action"] == "on" and row["mode"] == "delay"
        assert start + 960 <= row["due"] <= time() + 960
        await speak("Brich das ab" if lang == "de" else "Cancel that scheduled action")
        assert not rt.planner.tasks
        assert rt.journal.data["receipts"][key]["status"] == "cancelled"
        with patch.object(plans, "time", return_value=row["due"] + 0.1):
            rt.planner.fire()
            await rt.planner.execute(key)
            await rt.planner.restore()
            await h.async_block_till_done()
    else:
        await speak(yes)
        assert stored(rt) == initial
    assert not calls and not rt.db.jobs and not rt.planner.tasks and h.states.is_state(lamp, "off")
    lookup.assert_not_awaited()
    rt.provider.request.assert_not_awaited()
    print(
        "UNIT09 "
        + json.dumps(
            dict(
                index=index,
                language=lang,
                blocked=denied,
                planned_seconds=0 if denied else 960,
                cancelled=not denied,
                dispatch=len(calls),
                web=lookup.await_count,
                model=rt.provider.request.await_count,
            )
        )
    )
