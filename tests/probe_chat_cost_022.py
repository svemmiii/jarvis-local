"""X22. Measure native HA history work separately from the actual FRIDAY handler.

This comparison is diagnostic only. Both agents go through the same Core
ConversationEntity.async_process and keep the original HA log intact.
"""

import asyncio
import gc
import json
from importlib.metadata import version
from math import ceil
from statistics import median
from time import perf_counter_ns, thread_time_ns
from unittest.mock import patch

import pytest
from homeassistant.components import conversation
from homeassistant.core import Context
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import intent
from test_household import create, grant, say


class ReplyOnly(conversation.ConversationEntity):
    """Fixed reply, no FRIDAY entry active or database access during measurement."""

    _attr_supported_languages = ["de"]

    @property
    def supported_languages(self):
        return ["de"]

    async def _async_handle_message(self, user_input, chat_log):
        text = self.answer
        chat_log.async_add_assistant_content_without_tools(
            conversation.AssistantContent(agent_id=self.entity_id, content=text)
        )
        response = intent.IntentResponse(language=user_input.language)
        response.async_set_speech(text)
        return conversation.ConversationResult(response=response, conversation_id=chat_log.conversation_id)


def distribution_ns(values):
    return {
        "median_us": round(median(values) / 1000, 2),
        "p95_us": round(sorted(values)[ceil(len(values) * 0.95) - 1] / 1000, 2),
        "max_us": round(max(values) / 1000, 2),
    }


@pytest.mark.parametrize("run", range(1, 4))
@pytest.mark.parametrize("loaded", [False, True])
async def test_chat_cost(installed, loaded, run):
    h, entry, user = installed
    rt = entry.runtime_data
    light = create(h, "light", "shade", "Bogenlampe", "Atelier", value="on")
    await rt.catalog.rebuild()
    await grant(rt, user.id, [light])
    prompt = "Ist die Bogenlampe an?"
    answer, _ = await say(h, entry, user.id, prompt, "warmup")
    assert "eingeschaltet" in answer
    if loaded:
        aid = er.async_get(h).async_get_entity_id("conversation", "friday_local", entry.entry_id)
        agent = conversation.async_get_agent(h, aid)
        assert agent and agent.rt is rt
    else:
        assert await h.config_entries.async_unload(entry.entry_id)
        assert rt.closed
        aid = "conversation.fixed_reply"
        agent = ReplyOnly()
        agent.hass = h
        agent.entity_id = aid
        agent.answer = answer
    await h.async_block_till_done()
    original_chat = conversation.ChatLog.as_dict
    original_handle = agent._async_handle_message
    samples = []
    intervals = []
    phase = "idle"
    gc_start = None

    def collection(event, details):
        nonlocal gc_start
        if event == "start":
            gc_start = (perf_counter_ns(), phase)
        elif gc_start is not None:
            intervals.append((perf_counter_ns() - gc_start[0], gc_start[1], details["generation"]))
            gc_start = None

    def snapshot(chat):
        nonlocal phase
        if chat.conversation_id != "series":
            return original_chat(chat)
        phase = "chat_snapshot"
        start = thread_time_ns()
        try:
            return original_chat(chat)
        finally:
            sample["snapshot"] = thread_time_ns() - start
            sample["messages"] = len(chat.content)
            phase = "framework"

    async def handle(user_input, chat_log):
        nonlocal phase
        phase = "handler"
        start = thread_time_ns()
        try:
            return await original_handle(user_input, chat_log)
        finally:
            sample["handler"] = thread_time_ns() - start
            phase = "framework"

    with (
        patch.object(conversation.ChatLog, "as_dict", snapshot),
        patch.object(agent, "_async_handle_message", handle),
    ):
        gc.callbacks.append(collection)
        try:
            for n in range(400):
                sample = {"messages": 0, "snapshot": 0}
                request = conversation.ConversationInput(
                    prompt, Context(user_id=user.id), "series", None, None, "de", aid
                )
                phase = "framework"
                wall = perf_counter_ns()
                result = await agent.async_process(request)
                sample["wall"] = perf_counter_ns() - wall
                phase = "idle"
                assert result.response.speech["plain"]["speech"] == answer
                assert sample["handler"] > 0
                samples.append(sample)
                await asyncio.sleep(0)
        finally:
            gc.callbacks.remove(collection)
    if loaded:
        sess = rt.dialogs.sessions[(user.id, "assist:text", "series")]
        assert sess.sequence == 400 and sess.turns == 20 and sess.usage() <= 65536
        assert not rt.provider.calls and not rt.paid.calls
    data = {
        "run": run,
        "ha": version("homeassistant"),
        "loaded": loaded,
        "turns": len(samples),
        "snapshot_calls": sum(bool(v["snapshot"]) for v in samples),
        "final_messages": samples[-1]["messages"],
        "gc": [
            {"phase": phase_name, "gen": gen, "ms": round(dt / 1e6, 3)}
            for dt, phase_name, gen in intervals
            if dt >= 5_000_000
        ],
        "segments": [],
    }
    for lo, hi in [(10, 50), (180, 220), (360, 400)]:
        data["segments"].append(
            {
                "first": lo + 1,
                "last": hi,
                **{
                    k: distribution_ns([v[k] for v in samples[lo:hi]])
                    for k in ("handler", "snapshot", "wall")
                },
            }
        )
    print("CHAT15 " + json.dumps(data))
