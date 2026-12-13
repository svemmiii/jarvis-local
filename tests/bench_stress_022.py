"""X22/X23. Run separately, without coverage, on an otherwise idle HA test machine."""

import asyncio
import json
from importlib.metadata import version
from math import ceil
from statistics import median
from time import perf_counter

import pytest
from homeassistant.auth.const import GROUP_ID_USER
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import entity_registry as er
from test_household import create, grant, say
from test_v014 import bind

from custom_components.friday_local.model import Rejected

QUESTION = "Wie entsteht ein Regenbogen?"


def stats(values):
    return {
        "n": len(values),
        "p50_ms": round(median(values), 3),
        "p95_ms": round(sorted(values)[ceil(len(values) * 0.95) - 1], 3),
        "max_ms": round(max(values), 3),
    }


@pytest.mark.parametrize("run", [1, 2, 3])
@pytest.mark.parametrize("tracing", [False, True])
async def test_local_during_provider_pressure(installed, run, tracing):
    h, entry, owner = installed
    rt = entry.runtime_data
    peer = await h.auth.async_create_user("Local Test", group_ids=[GROUP_ID_USER])
    rt.settings.update(
        local_url="http://127.0.0.1",
        local_model="fixture",
        diagnostic_trace=tracing,
        cold=True,
        auto_model=True,
        everyday=True,
        profile_readers=[peer.id],
    )
    lamp = create(h, "light", "express", "Nordstern", "Empore", value="off")
    co2 = create(h, "sensor", "probe", "Luftprobe", "Empore", "carbon_dioxide", "ppm", "867")
    other = [create(h, "switch", f"background_{i}", f"Kontakt {i}", f"Raum {i % 12}") for i in range(998)]
    await h.async_block_till_done()
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [co2, *other])
    await grant(rt, owner.id, [lamp], "control")
    assert len(rt.db.grants) == 1000
    dispatch = []
    bind(h, "light", "turn_on turn_off", dispatch)
    p = rt.provider
    entered = asyncio.Event()
    calls = []
    never = asyncio.Event()

    async def simulate(base, path, token, body=None, timeout=None):
        calls.append(path)
        if path == "/health?metrics=true":
            if mode == "offline":
                raise Rejected("offline")
            return {
                "status": "idle" if mode == "cold" else "ok",
                "is_idle_unloaded": mode == "cold",
                "model": "fixture",
            }
        assert path == "/chat/completions"
        entered.set()
        await never.wait()
        raise AssertionError("an intentionally held generation must be cancelled")

    async def ask(text, channel="local", user=owner):
        return (await say(h, entry, user.id, text, channel))[0]

    p.request = simulate
    report = {}
    for mode in ("cold", "saturated", "offline"):
        p.last_activity = None
        entered.clear()
        calls.clear()
        pending = []
        started = len(dispatch)
        trials = {"control": [], "area": [], "sensor": []}
        try:
            if mode == "offline":
                await ask(QUESTION, "offline")
                assert rt.last_error == "offline" and p.running == 0
            else:
                pending.append(asyncio.create_task(ask(QUESTION, "lead-" + mode)))
                await asyncio.wait_for(entered.wait(), 3)
                assert p.running == 1
                if mode == "saturated":
                    for i in range(4):
                        pending.append(asyncio.create_task(ask(QUESTION, f"wait-{i}")))
                    async with asyncio.timeout(1):
                        while p.waiting != 4:
                            await asyncio.sleep(0.001)
                    await ask(QUESTION, "overflow")
                    assert rt.last_error == "busy" and p.waiting == 4
            observed = list(calls)
            assert observed == ["/health?metrics=true"] + (
                [] if mode == "offline" else ["/chat/completions"]
            )
            for i in range(21):
                h.states.async_set(lamp, "off")
                for label, text, expected in (
                    ("control", "Schalte Nordstern ein", "eingeschaltet"),
                    ("area", "Ist das Licht in der Empore an?", "eingeschaltet"),
                    ("sensor", "Wie hoch ist der CO₂-Wert?", "867 ppm"),
                ):
                    t = perf_counter()
                    answer = await ask(text, label)
                    elapsed = 1000 * (perf_counter() - t)
                    assert expected in answer, (mode, label, answer)
                    if i:
                        trials[label].append(elapsed)
                    assert len(dispatch) == started + i + 1 and dispatch[-1][:2] == ("turn_on", lamp)
                    assert calls == observed and not rt.paid.calls
                if mode != "offline":
                    assert not any(t.done() for t in pending)
                    assert p.running == 1 and p.waiting == (4 if mode == "saturated" else 0)
            report[mode] = {k: stats(v) for k, v in trials.items()}
            assert all(len(v) == 20 and sorted(v)[18] < 250 for v in trials.values()), report
            assert bool(rt.traces) is tracing
            if mode == "saturated":
                # A non-owner is explicitly read-only. Revoke the grant while the
                # model and all four waiters are still active. The old reference dies.
                rt.settings["read_only"] = [peer.id]
                assert "eingeschaltet" in await ask("Ist Nordstern an?", "peer", peer)
                await ask("Schalte Nordstern aus", "peer", peer)
                assert len(dispatch) == started + 21
                await grant(rt, owner.id, [lamp], "block")
                for user in (owner, peer):
                    assert "eingeschaltet" not in await ask("Ist Nordstern an?", "after", user)
                    await ask("Schalte Nordstern aus", "after", user)
                assert len(dispatch) == started + 21 and h.states.is_state(lamp, "on")
                await grant(rt, owner.id, [lamp], "control")
                reg = er.async_get(h)
                for name, old in (("Vorraum", "Empore"), ("Empore", "Vorraum")):
                    dest = ar.async_get(h).async_get_or_create(name)
                    reg.async_update_entity(lamp, area_id=dest.id)
                    await asyncio.sleep(0)
                    await rt.catalog.rebuild(incremental=True)
                    assert "Nordstern" not in await ask(f"Ist das Licht im {old} an?", "move")
                    assert "eingeschaltet" in await ask(f"Ist das Licht im {name} an?", "move")
                assert not any(t.done() for t in pending) and p.waiting == 4
                assert calls == observed
        finally:
            # Remove waiters first so nobody can inherit the active slot on cancellation.
            for task in reversed(pending):
                task.cancel()
            outcomes = await asyncio.gather(*pending, return_exceptions=True)
            assert all(isinstance(exc, asyncio.CancelledError) for exc in outcomes), outcomes
            assert p.waiting == p.running == 0
        assert calls == observed and len(dispatch) == started + 21
    print(
        "STRESS022",
        json.dumps(
            {
                "core": version("homeassistant"),
                "run": run,
                "tracing": tracing,
                "grants": len(rt.db.grants),
                "dispatch": len(dispatch),
                "samples": report,
            }
        ),
    )
