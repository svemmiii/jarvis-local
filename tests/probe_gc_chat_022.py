"""X22. Decompose a long native conversation without changing GC or chat contents.

Diagnostic only. Run each mode in a fresh pytest process with the same CPU set.
The direct route is an attribution control, never a substitute for the HA path.
"""

import asyncio
import gc
import json
from collections import Counter
from importlib.metadata import version
from time import perf_counter_ns, thread_time_ns
from unittest.mock import patch

import pytest
from homeassistant.components import conversation
from homeassistant.core import Context
from homeassistant.helpers import entity_registry as er
from probe_chat_cost_022 import ReplyOnly
from test_household import create, grant, say


@pytest.mark.parametrize("mode", ["fixed", "friday", "direct"])
async def test_history_attribution(installed, mode):
    hass, entry, owner = installed
    rt = entry.runtime_data
    light = create(hass, "light", "desk", "Bogenlampe", "Atelier", value="off")
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [light])
    prompt = "Ist die Bogenlampe an?"
    answer, _ = await say(hass, entry, owner.id, prompt, "warmup")
    assert "ausgeschaltet" in answer
    if mode == "fixed":
        assert await hass.config_entries.async_unload(entry.entry_id) and rt.closed
        aid = "conversation.fixed_reply"
        agent = ReplyOnly()
        agent.hass = hass
        agent.entity_id = aid
        agent.answer = answer
    else:
        aid = er.async_get(hass).async_get_entity_id("conversation", "friday_local", entry.entry_id)
        agent = conversation.async_get_agent(hass, aid)
        assert agent and agent.rt is rt
    await hass.async_block_till_done()
    original_view = conversation.ChatLog.as_dict
    original_handler = agent._async_handle_message
    cid = "attribution"
    phase = "other"
    windows = []
    gc_start = None
    thresholds = gc.get_threshold()
    status = gc.isenabled()

    def collect(event, info):
        nonlocal gc_start
        if event == "start":
            gc_start = perf_counter_ns(), phase
        elif gc_start is not None:
            pauses.append((gc_start[1], info["generation"], perf_counter_ns() - gc_start[0]))
            gc_start = None

    def snapshot(chat):
        nonlocal phase, messages, views, last_length, view_cpu
        if chat.conversation_id != cid:
            return original_view(chat)
        phase = "view"
        start = thread_time_ns()
        try:
            return original_view(chat)
        finally:
            view_cpu += thread_time_ns() - start
            last_length = len(chat.content)
            messages += last_length
            views += 1
            phase = "other"

    async def handler(user_input, chat_log):
        nonlocal phase, handler_cpu
        phase = "agent"
        start = thread_time_ns()
        try:
            return await original_handler(user_input, chat_log)
        finally:
            handler_cpu += thread_time_ns() - start
            phase = "other"

    with (
        patch.object(conversation.ChatLog, "as_dict", snapshot),
        patch.object(agent, "_async_handle_message", handler),
    ):
        pauses = []
        gc.callbacks.append(collect)
        try:
            for n in range(4):
                pauses.clear()
                messages = views = last_length = view_cpu = handler_cpu = 0
                wall = []
                started = thread_time_ns()
                for _ in range(500):
                    req = conversation.ConversationInput(
                        prompt, Context(user_id=owner.id), cid, None, None, "de", aid
                    )
                    tick = perf_counter_ns()
                    if mode == "direct":
                        phase = "agent"
                        start = thread_time_ns()
                        text, _ask = await rt.handle(req, cid)
                        handler_cpu += thread_time_ns() - start
                        phase = "other"
                    else:
                        result = await agent.async_process(req)
                        assert result.conversation_id == cid
                        text = result.response.speech["plain"]["speech"]
                    wall.append(perf_counter_ns() - tick)
                    assert text == answer
                    await asyncio.sleep(0)
                cpu = thread_time_ns() - started
                if mode != "direct":
                    assert views == 500 and last_length == (n + 1) * 1000 + 1
                else:
                    assert views == messages == 0
                observed = tuple(pauses)
                windows.append(
                    dict(
                        end=(n + 1) * 500,
                        views=views,
                        messages=messages,
                        final_length=last_length,
                        cpu_ms=round(cpu / 1e6, 3),
                        handler_ms=round(handler_cpu / 1e6, 3),
                        view_ms=round(view_cpu / 1e6, 3),
                        p95_ms=round(sorted(wall)[474] / 1e6, 4),
                        gc_by_generation=dict(Counter(gen for _, gen, _ in observed)),
                        gc_by_phase=dict(Counter(part for part, _, _ in observed)),
                        gc_ms={
                            label: round(sum(t for part, _, t in observed if part == label) / 1e6, 3)
                            for label in ("view", "agent", "other")
                        },
                        max_gc_ms=round(max((t for _, _, t in observed), default=0) / 1e6, 3),
                    )
                )
        finally:
            gc.callbacks.remove(collect)
    assert gc.get_threshold() == thresholds and gc.isenabled() == status
    assert not rt.provider.calls and not rt.requests and not rt.counts["rejected"]
    if mode != "fixed":
        session = rt.dialogs.sessions[(owner.id, "assist:text", cid)]
        assert session.sequence == 2000 and session.turns == 20 and session.usage() <= 65536
    print(
        "CHAT26",
        json.dumps(
            dict(
                ha=version("homeassistant"),
                mode=mode,
                threshold=thresholds,
                enabled=status,
                windows=windows,
            )
        ),
        flush=True,
    )
