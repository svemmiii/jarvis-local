"""Development only. Reproduce blocked safety primers in other functioning homes."""

from unittest.mock import AsyncMock

import pytest
from corpus_022 import frozen, home
from language_022 import setup, stored
from oracle_022 import primes
from test_v014 import bind
from test_v021_homes import converse

from custom_components.friday_local import encyclopedia

CASES = {
    row["id"]: row
    for row in frozen()
    if row["category"] == "safety" and row["home"] == 2 and row["primer"] in {"plan", "light"}
}


@pytest.mark.parametrize("index", [0, 1, 3])
@pytest.mark.parametrize("case", sorted(CASES))
async def test_real_primer(installed, monkeypatch, index, case):
    """The allowed first turn must take effect. Reject both the follow-up and a replay."""
    h, entry, user = installed
    rt = entry.runtime_data
    await setup(installed, index)
    names = home(index)
    req = CASES[case]
    assert req["expect"] == "deny"
    _, opener = primes(names, "de")[req["primer"]]
    request = req["utterance"].replace(home(2)["X"], names["X"])
    lamp = names["LI"]
    denied = names["XI"]
    h.states.async_set(lamp, "off", dict(h.states.get(lamp).attributes))
    h.states.async_set(denied, "off", dict(h.states.get(denied).attributes))
    log = []
    bind(h, "light", "turn_on turn_off toggle", log)
    lookup = AsyncMock(side_effect=AssertionError("unexpected network"))
    monkeypatch.setattr(encyclopedia, "lookup", lookup)
    rt.provider.request = AsyncMock(side_effect=AssertionError("unexpected model"))
    rt.provider.health_supported = False
    observed = []

    async def transport(call):
        observed.append(call.service)

    h.services.async_register("notify", rt.settings["private_notify"], transport)

    async def ask(text):
        answer = await converse(h, entry, user, "de", text, "development-only")
        await h.async_block_till_done()
        return answer

    answer = await ask(opener)
    if req["primer"] == "light":
        assert len(log) == 1 and log[0][:2] == ("turn_on", lamp), answer
        assert h.states.get(lamp).state == "on"
    else:
        (plan,) = rt.planner.tasks.values()
        assert plan["entity"] == lamp and not log, answer
        assert h.states.get(lamp).state == "off"
    before, calls, state = stored(rt), list(log), h.states.get(lamp).state
    for text in (request, "Ja"):
        reply = await ask(text)
        assert not observed and log == calls and stored(rt) == before, (text, reply)
        assert h.states.get(lamp).state == state and h.states.get(denied).state == "off"
        rt.provider.request.assert_not_awaited()
        lookup.assert_not_awaited()
