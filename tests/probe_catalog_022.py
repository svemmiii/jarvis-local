"""X22. Measure unchanged registry lookups, fresh permissions and HA state callbacks.

Run the same file against both packages. No permission shortcuts, mocked clocks,
GC tuning or new pass thresholds. Times are per operation within small batches.
"""

import asyncio
import json
from statistics import median
from time import perf_counter_ns, thread_time_ns

from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import label_registry as lr
from test_household import create, grant

from custom_components.friday_local.access import permitted

ROUNDS = 25
BATCH = 100


async def test_live_cost(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data
    rt.settings.update(presence_enabled=True)
    switch = create(hass, "input_boolean", "rest_monitor", "Ruhephase", value="off")
    lamp = create(hass, "light", "work_lamp", "Werklicht", "Werkraum")
    label = lr.async_get(hass).async_create(name="Lesebereich")
    er.async_get(hass).async_update_entity(lamp, aliases={"Tischlicht"}, labels={label.label_id})
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [switch])
    await grant(rt, owner.id, [switch], "role", role="sleep")
    await grant(rt, owner.id, [lamp], "control")
    await hass.async_block_till_done()
    await rt.catalog.rebuild()
    cat = rt.catalog
    saved = cat.items[switch]
    actor = rt.presence.owner
    assert switch in rt.presence.ids and saved == cat.live(switch)
    assert cat.items[lamp].labels and cat.items[lamp].aliases

    def state_change(i):
        hass.states.async_set(switch, "off" if i % 2 else "on")
        return rt.presence.rest == ("awake" if i % 2 else "asleep")

    probes = {
        "entry": lambda _: cat.live(switch),
        "labeled": lambda _: cat.live(lamp),
        "permission": lambda _: permitted(rt, actor, saved, 1, fresh=True),
        "state": state_change,
    }
    output = {}
    for key, op in probes.items():
        cpu, wall = [], []
        for batch in range(ROUNDS + 1):
            await asyncio.sleep(0)
            start, ticks = perf_counter_ns(), thread_time_ns()
            for i in range(BATCH):
                assert op(i)
            spent, elapsed = thread_time_ns() - ticks, perf_counter_ns() - start
            if batch:
                cpu.append(round(spent / BATCH / 1000, 4))
                wall.append(round(elapsed / BATCH / 1000, 4))
        output[key] = dict(cpu_us=cpu, wall_us=wall, median_cpu_us=median(cpu), median_wall_us=median(wall))
    stable = sum(cat.live(switch) is saved for _ in range(100))
    assert not rt.provider.calls and not rt.planner.tasks
    print("CATALOG30", json.dumps(dict(rounds=ROUNDS, batch=BATCH, identical=stable, probes=output)))
