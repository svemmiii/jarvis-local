"""Optional per-turn evidence for the original 8,000-grant responsiveness check."""

import json
from importlib.metadata import version
from time import thread_time

import pytest
import test_responsiveness as reference
from p07_attribution import ms, observe_collections

from custom_components.friday_local import router


@pytest.mark.asyncio
async def test_large_turns(installed, monkeypatch):
    """Reuse the full original case including its CPU assertion, even if it fails."""
    measure = reference.measure_turn
    select = router.scoped_items
    samples = []
    selections = []

    async def observe_selection(*args, **kwargs):
        begin = thread_time()
        items, scope = await select(*args, **kwargs)
        selections.append(dict(scope=scope, candidates=len(items), thread_ms=ms(thread_time() - begin)))
        return items, scope

    async def observe_turn(loop, conversation):
        selections.clear()
        with observe_collections(loop.time) as collector:
            result = await measure(loop, conversation)
        _, elapsed, wall, cpu = result
        longest = max(collector.samples, key=lambda row: row[1] - row[0], default=None)
        samples.append(
            dict(
                case="light" if len(samples) < 9 else "model",
                warmup=len(samples) in (0, 9),
                turn_ms=ms(elapsed),
                longest_wall_ms=ms(wall),
                longest_thread_cpu_ms=ms(cpu),
                selections=list(selections),
                collections_ge_1ms=len(collector.samples),
                dropped=collector.dropped,
                longest_gc_ms=ms(longest[1] - longest[0]) if longest else None,
                gc_generation=longest[2] if longest else None,
            )
        )
        return result

    with monkeypatch.context() as patch:
        patch.setattr(reference, "measure_turn", observe_turn)
        patch.setattr(router, "scoped_items", observe_selection)
        try:
            await reference.test_large_registry_lookup(installed)
            assert len(samples) == 18
        finally:
            print(
                "GRANTS28",
                json.dumps(dict(ha=version("homeassistant"), targets=8000, turns=samples)),
                flush=True,
            )
