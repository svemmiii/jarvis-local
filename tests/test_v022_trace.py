"""X21/X25. A generated answer alone provides no proof that an operation succeeded."""

import json

import pytest
from test_v014 import lamp
from test_v022_personal import household

from custom_components.friday_local import trace_data


@pytest.mark.parametrize(
    ("outcome", "details", "status"),
    [
        ("local_answer", {}, "unverified"),
        ("model_answer", {"provider_error": "timeout"}, "unverified"),
        ("failed", {}, "unknown"),
        ("stop", {"persisted": True}, "interrupted"),
        ("rejected", {"sent": 1}, "rejected"),
        ("local_answer", {"plan_result": "cancelled"}, "cancelled"),
        ("local_answer", {"already": 1, "sent": 0}, "already_satisfied"),
        ("local_answer", {"failed": 1}, "failed"),
        ("local_answer", {"sent": 1, "confirmed": 0}, "unconfirmed"),
        ("local_answer", {"sent": 2, "confirmed": 1, "failed": 1}, "partial"),
        ("local_answer", {"sent": 2, "confirmed": 2}, "state_confirmed"),
        ("local_answer", {"stage": "relation", "confirmed": 1, "target_count": 2}, "partial"),
        ("local_answer", {"stage": "relation", "confirmed": 0, "target_count": 2}, "unconfirmed"),
        ("local_answer", {"stage": "relation", "confirmed": 2, "target_count": 2}, "state_confirmed"),
    ],
)
def test_proof_table(outcome, details, status):
    trace_data.finish(details, outcome)
    assert details["semantic_status"] == status


async def test_question_and_private_role(installed):
    rt, actor, phone, p, tablet, t, ask = await household(installed)
    query = "Welche Angaben kennst du zu meinem Mobilgerät?"
    await ask(query)
    detail = rt.traces[-1][1]
    assert detail["semantic_status"] == "clarification" and detail["response_question"]
    assert detail["slot_bound"] and detail["pending_slot"] == "intent_slot"
    assert "Basalt" in await ask("Tablet")
    assert rt.traces[-1][1]["previous_slot"] == "intent_slot"
    answer = await ask("Wie voll ist mein Handy?")
    detail = rt.traces[-1][1]
    assert "71" in answer and detail["metric"] == "battery" and detail["usable_sources"] == 1
    assert detail["technical_status"] == "reply_generated" and detail["semantic_status"] == "unverified"
    assert detail["source_type"] == "companion" and detail["pending_slot"] == "none"
    data = json.dumps(rt.report(), ensure_ascii=False)
    for secret in (query, phone.id, actor.key, tablet.id, "Quarz", "Basalt", answer, p[0], t[0]):
        assert secret not in data
    rt.settings.update(diagnostic_trace=False)
    assert await ask("Wie voll ist mein Handy?") == answer and rt.traces[-1][1] is detail


async def test_confirmed_is_based_on_state_not_response_text(installed):
    rt, eid, log, ask = await lamp(installed)
    rt.settings.update(diagnostic_trace=True)
    await ask("Schalte Fensterlicht an")
    t = rt.traces[-1][1]
    assert len(log) == 1 and t["confirmed"] == 1 and t["semantic_status"] == "state_confirmed"
    assert t["technical_status"] == "reply_generated" and t["result"] == "local_answer"
    await ask("Schalte Fensterlicht in fünf Minuten aus")
    t = rt.traces[-1][1]
    assert len(log) == 1 and t["semantic_status"] == "persisted" and t["operation"] == "create_plan"
