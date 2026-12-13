"""X22. Attribute individual slow callbacks, separate from the original timing gates.

Run with P07_LONG=1 P07_SUSTAINED=1 for the longer workload. Profiling always
adds overhead. The 10 ms reporting cutoff is diagnostic only and never filters
the measurements passed to the existing test.
"""

import asyncio
import cProfile
import json
from collections import Counter
from contextlib import contextmanager
from time import perf_counter, thread_time
from unittest.mock import patch

import probe_p07_022 as trial
from probe_profile_022 import aggregate


async def test_callback_sources(installed, monkeypatch):
    original = trial.observe_loop
    phases = []

    @contextmanager
    def observer(loop, intervals):
        counts = Counter()
        outliers = []
        with original(loop, intervals):
            run = asyncio.Handle._run

            def observe(handle):
                cb = handle._callback
                task = getattr(cb, "__self__", None)
                if isinstance(task, asyncio.Task):
                    cb = task.get_coro()
                name = getattr(cb, "__name__", "")
                if name not in ("light_reads", "async_run_hass_job", "events"):
                    return run(handle)
                counts[name] += 1
                profile = cProfile.Profile()
                start, cpu = perf_counter(), thread_time()
                profile.enable()
                try:
                    return run(handle)
                finally:
                    profile.disable()
                    dt, used = perf_counter() - start, thread_time() - cpu
                    if dt >= 0.010:
                        report = aggregate(profile)
                        outliers.append(
                            dict(
                                callback=name,
                                number=counts[name],
                                wall_ms=round(1000 * dt, 3),
                                thread_ms=round(1000 * used, 3),
                                groups=report["self_ms"],
                                top=report["functions"][:6],
                            )
                        )

            with patch.object(asyncio.Handle, "_run", observe):
                yield
        phases.append(dict(phase=len(phases) + 1, counts=counts, slow=outliers))
        print("CALLBACK15", json.dumps(phases[-1]), flush=True)

    monkeypatch.setattr(trial, "observe_loop", observer)
    await trial.test_extended_p07(installed, monkeypatch)
    assert len(phases) == 4 and all(p["counts"]["light_reads"] > 0 for p in phases)
