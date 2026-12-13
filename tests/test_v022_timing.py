"""F15. Phase attribution includes failed requests and never doubles subphases."""

import asyncio
import json

import pytest
from test_history import payload
from test_v014 import lamp

from custom_components.friday_local import trace_data
from custom_components.friday_local.model import Rejected


def test_elapsed_is_opt_in_and_counts_errors(monkeypatch):
    stamps = iter((1, 1.012, 1.05, 1.073))
    monkeypatch.setattr(trace_data, "monotonic", lambda: next(stamps))
    with trace_data.measure("ignored"):
        pass
    d = {}
    tok = trace_data.current.set(d)
    try:
        with trace_data.measure("format_ms"):
            pass
        with pytest.raises(Rejected, match="busy"), trace_data.measure("format_ms"):
            raise Rejected("busy")
    finally:
        trace_data.current.reset(tok)
    assert d == {"format_ms": 35}
    assert (
        trace_data.local_ms(
            100,
            dict(
                model_queue_ms=5,
                readiness_ms=10,
                model_wait_ms=18,
                model_gate_ms=2,
                route_ms=95,
                api_ms=20,
                dispatch_ms=20,
                service_ms=17,
                confirmation_ms=3,
                web_ms=11,
                recorder_ms=4,
            ),
        )
        == 25
    )
    assert trace_data.local_ms(100, dict(model_queue_ms=5, readiness_ms=30)) == 65
    assert trace_data.local_ms(0.1, dict(model_queue_ms=0.11)) == 0


async def test_probe_queue_and_generation_are_distinct(installed):
    rt, eid, log, ask = await lamp(installed)
    rt.settings.update(
        diagnostic_trace=True,
        local_url="http://127.0.0.1",
        local_model="fixture",
        cold=True,
        auto_model=True,
    )

    async def server(base, path, token, body=None, timeout=None):
        await asyncio.sleep(0.018)
        if path == "/health?metrics=true":
            return {"status": "ok", "model": "fixture", "is_idle_unloaded": False}
        assert path == "/chat/completions"
        return payload("Sprache ist vielfältig.")

    p = rt.provider
    p.request = server
    async with p.slot:
        task = asyncio.create_task(ask("Wie entsteht ein Regenbogen?"))
        async with asyncio.timeout(1):
            while not p.waiting:
                await asyncio.sleep(0.001)
        await asyncio.sleep(0.018)
    assert "vielfältig" in await task
    d = rt.traces[-1][1]
    assert all(d[k] >= 12 for k in ("model_queue_ms", "readiness_ms", "api_ms"))
    assert d["route_ms"] >= d["api_ms"] + d["model_queue_ms"] + d["readiness_ms"] - 1
    assert d["duration_ms"] - d["local_ms"] >= 36
    assert not log and not rt.paid.calls

    async def offline(*args, **kwargs):
        await asyncio.sleep(0.02)
        raise Rejected("offline")

    p.request = offline
    await ask("Was sind die Alpen?")
    d = rt.traces[-1][1]
    assert d["readiness_ms"] >= 15 and d["api_ms"] == 0 and d["model_calls"] == 0
    assert d["local_ms"] <= d["duration_ms"] - 12
    assert not log and p.running == p.waiting == 0
    assert "Regenbogen" not in json.dumps(rt.report())


async def test_observed_state_and_device_action_times(installed):
    rt, eid, log, ask = await lamp(installed)
    rt.settings.update(diagnostic_trace=True)
    for text in ("Schalte das Fensterlicht ein", "Stell das Fensterlicht auf 45 Prozent"):
        await ask(text)
        d = rt.traces[-1][1]
        assert d["semantic_status"] == "state_confirmed", d
        assert d["dispatch_ms"] + 0.2 >= d["service_ms"] + d["confirmation_ms"]
        assert d["route_ms"] + 0.2 >= d["dispatch_ms"] and d["format_ms"] >= 0
        assert "model_queue_ms" not in d and "readiness_ms" not in d
    assert len(log) == 2
