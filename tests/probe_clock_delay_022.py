"""X05. Repeat the original two-topic dialogue with a deliberate delay in one turn."""

import asyncio
import json
from time import perf_counter

import probe_interleaved_022 as dialogue


async def test_wall_time_during_two_threads(installed, monkeypatch):
    converse = dialogue.converse
    samples = []
    number = 0
    start = None

    async def observe(h, entry, owner, lang, raw, cid):
        nonlocal number, start
        if cid != "clock":
            return await converse(h, entry, owner, lang, raw, cid)
        number += 1
        if number == 18:
            await asyncio.sleep(0.625)
        response = await converse(h, entry, owner, lang, raw, cid)
        if number == 17:
            start = perf_counter()
        if 17 <= number <= 20:
            job = next(iter(entry.runtime_data.db.jobs.values()))
            samples.append(
                dict(
                    turn=number,
                    elapsed_ms=round((perf_counter() - start) * 1000, 3),
                    status=job["status"],
                    paused_left=job.get("left"),
                    reply=response if number > 17 else None,
                )
            )
        return response

    monkeypatch.setattr(dialogue, "converse", observe)
    try:
        # Keep the original calls, expected answers, ownership and device checks.
        await dialogue.test_two_threads(installed, monkeypatch, 5)
    finally:
        print("CLOCK24", json.dumps(samples, ensure_ascii=False), flush=True)
    assert len(samples) == 4 and samples[1]["elapsed_ms"] >= 625
