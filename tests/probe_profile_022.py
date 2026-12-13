"""Diagnostic-only CPU attribution. Run separately from either P07 pass/fail series."""

import asyncio
import cProfile
import json
from collections import Counter
from contextlib import contextmanager
from contextvars import ContextVar
from pathlib import Path
from time import perf_counter, thread_time
from unittest.mock import patch

import probe_p07_022 as trial


def classify(file, func):
    name = Path(file).stem
    if "/friday_local/" not in file:
        if "/homeassistant/" in file:
            return (
                "ha_auth"
                if "/auth/" in file
                else "ha_conversation"
                if "/conversation/" in file
                else "ha_other"
            )
        if "/aiohttp/" in file:
            return "http"
        if name in {"_compiler", "_parser"} or "/re/" in file:
            return "regex"
        if name in {"encoder", "decoder"} or "/json/" in file:
            return "json"
        return "runtime_other"
    if name == "provider":
        if func in {"prompt", "estimated_tokens", "input_budget"}:
            return "prompt"
        if func in {"structured_message", "decode_answer", "unique", "record_usage"}:
            return "model_response"
        return "provider"
    if name in {"access", "policy", "bindings"}:
        return "auth"
    if name in {
        "language",
        "intents",
        "spoken",
        "numbers",
        "people",
        "metrics",
        "interpreter",
        "understanding",
        "model",
    }:
        return "language"
    if name in {"context", "memory", "chat", "chat_context"}:
        return "context"
    if name in {"router", "catalog", "conversation", "trace_data", "runtime"}:
        return name
    return "other_component"


def aggregate(profiler):
    groups = Counter()
    rows = []
    for stat in profiler.getstats():
        code = stat.code
        if isinstance(code, str):
            label = code if " at 0x" not in code else "builtin"
            file = ""
        else:
            label, file = code.co_name, code.co_filename
        key = classify(file, label)
        groups[key] += stat.inlinetime
        if "/friday_local/" in file or "/homeassistant/" in file or stat.inlinetime > 0.00005:
            rows.append(
                [
                    key,
                    Path(file).name,
                    label,
                    stat.callcount,
                    round(stat.inlinetime * 1000, 5),
                    round(stat.totaltime * 1000, 5),
                ]
            )
    rows.sort(key=lambda r: r[4], reverse=True)
    return {
        "self_ms": {k: round(v * 1000, 5) for k, v in groups.most_common()},
        "functions": rows,
    }


async def test_profile_slices(installed, monkeypatch):
    assert not trial.LONG and trial.MODE in {"on", "off"}
    results = []
    original = trial.observe_loop
    # Runtime.spawn starts _process eagerly. Continuations resume on its own
    # Task after I/O. Attribute those slices to the originating conversation.
    original_say = trial.say
    origin = ContextVar("p07_origin", default=None)

    async def marked(*args, **kwargs):
        name = asyncio.current_task().get_coro().__name__
        token = origin.set(name)
        try:
            return await original_say(*args, **kwargs)
        finally:
            origin.reset(token)

    monkeypatch.setattr(trial, "say", marked)

    @contextmanager
    def observer(loop, intervals):
        profilers = {
            name: cProfile.Profile(timer=thread_time) for name in ("model_reads", "light_reads", "events")
        }
        slices = {name: [] for name in profilers}
        with original(loop, intervals):
            run = asyncio.Handle._run

            def profile(handle):
                task = getattr(handle._callback, "__self__", None)
                if isinstance(task, asyncio.Task):
                    name = getattr(task.get_coro(), "__name__", None)
                    if name == "_process":
                        name = handle._context.get(origin)
                    if name in profilers:
                        profiler = profilers[name]
                        a, b = perf_counter(), thread_time()
                        profiler.enable()
                        try:
                            return run(handle)
                        finally:
                            profiler.disable()
                            slices[name].append((perf_counter() - a, thread_time() - b))
                return run(handle)

            with patch.object(asyncio.Handle, "_run", profile):
                yield
        results.append((profilers, slices))

    monkeypatch.setattr(trial, "observe_loop", observer)
    try:
        await trial.test_extended_p07(installed, monkeypatch)
    finally:
        rows = []
        for index, (profilers, slices) in enumerate(results):
            for name, profiler in profilers.items():
                measured = slices[name]
                row = {
                    "phase": index + 1,
                    "task": name,
                    "mode": trial.MODE,
                    "active": index in {1, 2},
                    "callbacks": len(measured),
                    "wall": trial.summary(x[0] for x in measured),
                    "cpu": trial.summary(x[1] for x in measured),
                    **aggregate(profiler),
                }
                print("FUNCTIONS12", json.dumps(row), flush=True)
                rows.append(row)
    assert len(rows) == 12 and all(row["callbacks"] for row in rows)
    for row in rows:
        if row["active"] and row["task"] == "model_reads":
            assert {"prompt", "model_response", "language", "auth", "context", "router"} <= row[
                "self_ms"
            ].keys()
