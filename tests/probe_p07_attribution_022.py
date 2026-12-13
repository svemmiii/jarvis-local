"""Optional per-event diagnostics. Run each node in a fresh process, without coverage."""

import os
from contextlib import contextmanager, nullcontext
from time import process_time, thread_time

import pytest
import test_responsiveness as reference
from homeassistant.components import conversation
from p07_attribution import breakdown, ms, observe_collections
from p07_segments import observe_sections

from custom_components.friday_local import router, runtime
from custom_components.friday_local.conversation import FridayAgent


@pytest.mark.asyncio
@pytest.mark.parametrize("negative_control", [False, True], ids=["friday", "control"])
async def test_loop_attribution(installed, monkeypatch, negative_control):
    original_observer = reference.observe_loop
    original_summary = reference.phase_summary
    tracker = None
    budget = {}
    sections = None
    targets = (
        {
            "test.say": reference.say,
            "ha.converse": conversation.async_converse,
            "ha.process": conversation.ConversationEntity.async_process,
            "agent.process": FridayAgent.async_process,
            "agent.message": FridayAgent._async_handle_message,
            "runtime.handle": runtime.Runtime.handle,
            "runtime.process": runtime.Runtime._process,
            "access.identify": runtime.identify,
            "router.route": router.route,
            "router.scope": router.scoped_items,
        }
        if os.environ.get("FRIDAY_P07_SECTIONS") == "1"
        else {}
    )

    @contextmanager
    def observe(loop, intervals, *, detail):
        nonlocal tracker, sections
        watch = observe_sections(loop.time, targets) if targets else nullcontext()
        with (
            watch as sections,
            original_observer(loop, intervals, detail=detail),
            observe_collections(loop.time) as tracker,
        ):
            wall, process, thread = loop.time(), process_time(), thread_time()
            yield
            budget.update(
                wall_ms=ms(loop.time() - wall),
                process_ms=ms(process_time() - process),
                thread_ms=ms(thread_time() - thread),
            )

    def summary(mode, start, actions, intervals, collections):
        result = original_summary(mode, start, actions, intervals, collections)
        result["attribution"] = breakdown(start, actions, intervals, collections, tracker)
        result["attribution"]["phase"] = dict(budget)
        if sections is not None:
            result["attribution"]["line_probe"] = sections.report(start)
        assert len(result["attribution"]["slow"]) == result["automation_over_50ms"]
        return result

    with monkeypatch.context() as patch:
        patch.setenv("FRIDAY_LATENCY_DETAIL", "1")
        patch.setattr(reference, "observe_loop", observe)
        patch.setattr(reference, "phase_summary", summary)
        await reference.test_event_loop_responsiveness(installed, monkeypatch, negative_control)
