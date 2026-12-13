"""X23 and T28. Exercise HA's real entry lifecycle with an active inference on every reload."""

import asyncio
import json
from importlib.metadata import version

from homeassistant.const import EVENT_HOMEASSISTANT_STOP
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import entity_registry as er
from test_household import create, grant, say
from test_v014 import bind


async def test_ten_reloads_while_generating(installed):
    hass, entry, owner = installed
    lamp = create(hass, "light", "vault", "Morgenstern", "Foyer", value="off")
    await entry.runtime_data.catalog.rebuild()
    await grant(entry.runtime_data, owner.id, [lamp], "control")
    dispatch = []
    bind(hass, "light", "turn_on turn_off", dispatch)
    cancelled = []
    counts = []

    async def talk(text, cid):
        return (await say(hass, entry, owner.id, text, cid))[0]

    for cycle in range(10):
        old = entry.runtime_data
        old.settings.update(
            local_url="http://127.0.0.1",
            local_model="fixture",
            cold=False,
            auto_model=False,
            diagnostic_trace=True,
        )
        started = asyncio.Event()

        async def hold(base, path, token, body=None, timeout=None, *, number=cycle, signal=started):
            assert path == "/chat/completions"
            signal.set()
            try:
                await asyncio.Event().wait()
            except asyncio.CancelledError:
                cancelled.append(number)
                raise

        old.provider.request = hold
        leader = asyncio.create_task(talk("Wie entsteht ein Regenbogen?", f"story-{cycle}"))
        try:
            await asyncio.wait_for(started.wait(), 3)
            assert old.provider.running == 1
            for turn in range(5):
                state = "on" if turn % 2 == 0 else "off"
                verb = "ein" if state == "on" else "aus"
                hass.states.async_set(lamp, "off" if state == "on" else "on")
                expected = "eingeschaltet" if state == "on" else "ausgeschaltet"
                assert expected in await talk(f"Schalte Morgenstern {verb}", "control")
                assert expected in await talk("Ist das Licht im Foyer an?", "read")
                assert dispatch[-1][:2] == (f"turn_{state}", lamp) and len(dispatch) == cycle * 5 + turn + 1
                assert not leader.done()
            assert old.pruner and not old.pruner.cancelled()
            assert await hass.config_entries.async_reload(entry.entry_id)
            await asyncio.wait_for(asyncio.gather(leader, return_exceptions=True), 3)
            await hass.async_block_till_done()
        finally:
            leader.cancel()
            await asyncio.gather(leader, return_exceptions=True)
        assert cancelled == list(range(cycle + 1))
        assert not old.tasks and not old.requests and old.closed
        assert old.provider.running == old.provider.waiting == old.paid.calls == 0
        assert not old.catalog.listener_count and not old.presence.listener_count
        assert not old.planner.listeners and not old.listeners
        assert old.pruner.cancelled() and not old.dialogs.sessions
        assert old.scheduler.handle is None and (not old.catalog._timer or old.catalog._timer.cancelled())
        current = entry.runtime_data
        assert current is not old and not current.closed
        assert (
            len(current.db.grants) == 1
            and current.catalog.live(lamp).identity == current.db.grants[lamp].identity
        )
        assert len(dispatch) == 5 * (cycle + 1)
        listeners = hass.bus.async_listeners()
        counts.append(
            [
                listeners.get(topic, 0)
                for topic in (
                    EVENT_HOMEASSISTANT_STOP,
                    er.EVENT_ENTITY_REGISTRY_UPDATED,
                    ar.EVENT_AREA_REGISTRY_UPDATED,
                )
            ]
            + [
                current.catalog.listener_count,
                current.presence.listener_count,
                len(current.listeners),
                len(current.tasks),
            ]
        )
        assert counts[-1] == counts[0]
    assert len(dispatch) == 50 and len(cancelled) == 10
    print(
        "RELOAD022",
        json.dumps(
            {
                "core": version("homeassistant"),
                "reloads": len(counts),
                "cancellations": len(cancelled),
                "control": len(dispatch),
                "reads": 50,
                "samples": counts,
            }
        ),
    )
