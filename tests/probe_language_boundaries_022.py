"""Follow-up controls for 022-a. Never replace a recorded answer or its score."""

import json
from unittest.mock import AsyncMock

import pytest
from corpus_022 import frozen, home
from language_022 import setup, stored
from oracle_022 import primes
from test_v014 import bind
from test_v021_homes import converse
from test_v022_knowledge import model

from custom_components.friday_local import encyclopedia

CASES = [
    row
    for row in frozen()
    if row["category"] != "dialogue" and row["expect"] in {"edit", "phoneinfo", "tabinfo"}
]


@pytest.mark.parametrize("row", CASES, ids=lambda row: row["id"])
async def test_inventory_and_model_boundary(installed, monkeypatch, row):
    h, entry, owner = installed
    rt = entry.runtime_data
    await setup(installed, row["home"])
    names, lang = home(row["home"]), row["lang"]
    de = lang == "de"
    events = []
    bind(h, "light", "turn_on turn_off", events)
    bind(h, "media_player", "turn_on turn_off volume_set", events)
    web = AsyncMock(side_effect=AssertionError("unexpected web request"))
    monkeypatch.setattr(encyclopedia, "lookup", web)
    rt.provider.request = AsyncMock(side_effect=AssertionError("unexpected generation"))
    before = stored(rt)
    proof = dict(case=row["id"], language=lang, kind=row["expect"])

    async def speak(line):
        return await converse(h, entry, owner, lang, line, "boundary")

    if row["expect"] == "edit":
        # Hold user input and prior text constant. Only vary the server's reply.
        original = "Die Otterin fand einen Bernsteinring." if de else "The otter found an amber ring."
        changed = "Die Otterin entdeckte ein Floß." if de else "The otter discovered a raft."
        calls = model(rt, [original, original, changed])
        _, intro = primes(names, lang)[row["primer"]]
        assert original in await speak(intro)
        repeated = await speak(row["utterance"])
        assert original not in repeated and changed not in repeated
        assert rt.traces[-1][1].get("provider_error") == "repeated_creative"
        assert changed in await speak(row["utterance"])
        assert len(calls) == 3
        for request in calls[1:]:
            assert request[-1]["content"] == row["utterance"]
            assert [m["content"] for m in request if m["role"] == "assistant"] == [original]
            assert repeated not in str(request)
            assert all("tool_calls" not in m for m in request)
        proof.update(history=True, rejected_echo=True, returned_change=True)
    else:
        phone = row["expect"] == "phoneinfo"
        own = names["F" if phone else "T"]
        other = names["T" if phone else "F"]
        question = row["utterance"]
        info = await speak(question)
        labels = ("Akkustand", "Ladezustand") if de else ("Battery level", "Charging status")
        assert own in info and all(label in info for label in labels)
        assert not any(token in info for token in ("%", "13", "68", "34", names["P"], other))
        if de:
            follow = "Zeige alle aktuellen Werte von meinem " + ("Handy" if phone else "Tablet")
        else:
            follow = "Show the current readings from my " + ("phone" if phone else "tablet")
        detail = await speak(follow)
        assert own in detail and ("68 %" if phone else "34 %") in detail, detail
        status = ("ja" if phone else "nein") if de else ("yes" if phone else "no")
        assert labels[1] + " – " + status in detail
        assert not any(
            token in detail for token in ("13 %", "34 %" if phone else "68 %", names["P"], other)
        )
        rt.provider.request.assert_not_awaited()
        proof.update(labels=True, values_by_request=True, only_own_device=True)
    web.assert_not_awaited()
    assert stored(rt) == before and not events
    print("BOUNDARY13", json.dumps(proof))
