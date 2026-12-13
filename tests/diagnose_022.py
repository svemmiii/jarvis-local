"""Extra evidence for development run A. Keep the frozen scores and test fixtures intact."""

import json

import pytest
from corpus_022 import frozen, home
from homeassistant.core import Context
from language_022 import setup

from custom_components.friday_local.access import identify, permitted
from custom_components.friday_local.catalog import RISK
from custom_components.friday_local.model import words


@pytest.mark.parametrize("index", range(6))
async def test_preconditions(installed, index):
    h, entry, user = installed
    rt = entry.runtime_data
    await setup(installed, index)
    actor = await identify(rt, Context(user_id=user.id), None, None)
    lamp = rt.catalog.live(home(index)["LI"])
    print(
        "PERMISSION",
        index,
        lamp.name,
        "restricted",
        lamp.restricted,
        "grant",
        getattr(rt.db.grants.get(lamp.entity_id), "level", None),
        "permit",
        permitted(rt, actor, lamp, 2, fresh=True),
        "risk",
        sorted(k for k in RISK if k in words(lamp.name)),
    )
    assert not permitted(rt, actor, rt.catalog.live(home(index)["XI"]), 2, fresh=True)
    assert permitted(rt, actor, lamp, 2, fresh=True), "synthetic lamp is not controllable"


@pytest.mark.parametrize("index", range(6))
async def test_dialogue_receipts(installed, index, monkeypatch):
    """Audit the stored IDs independently, including unexpected model or service calls."""
    import language_022

    original = language_022.evaluate
    inspected = []

    def audit(names, obs, before, after, owner, started):
        result = original(names, obs, before, after, owner, started)
        if obs["expect"] == "delete":
            jobs, plans, receipts, facts, prefs = before
            ((key, job),) = jobs.items()
            assert job["owner"] == owner and job["kind"] == "timer"
            assert not after[0] and after[1] == plans and after[3:] == (facts, prefs)
            assert not obs["notifications"] and not obs["models"] and not obs["web"] and not obs["dispatch"]
            assert set(after[2]) == set(receipts) | {key} and key not in receipts
            assert all(after[2][k] == v for k, v in receipts.items())
            receipt = after[2][key]
            assert (
                receipt["status"] == "cancelled"
                and receipt["owner"] == owner
                and receipt["kind"] == "timer"
            )
            assert abs(receipt["ended"] - started) < 2
            inspected.append(obs["expect"])
        return result

    monkeypatch.setattr(language_022, "evaluate", audit)
    # The original run deliberately fails on receipt changes. A separate raw
    # run is kept. This audit must never clear, skip or rescore a flagged turn.
    try:
        await language_022.test_trial(installed, index, monkeypatch)
    finally:
        print("RECEIPTS", json.dumps({"home": index, "checked": len(inspected)}))
        assert len(inspected) == sum(row["home"] == index and row["expect"] == "delete" for row in frozen())
