"""An incomplete command must not absorb a subsequent ambiguous question."""

import pytest
from test_household import grant
from test_v014 import lamp
from test_v022_unit_dialog import session


@pytest.mark.parametrize("old,reply", [("Einschalten", "Ausschalten"), ("Ausschalten", "Einschalten")])
@pytest.mark.parametrize(
    "guard", ["fresh", "expired", "yes", "blocked", "changed_chat", "unknown", "negative", "stop"]
)
async def test_new_question_replaces_action(installed, old, reply, guard):
    action = "on" if reply == "Einschalten" else "off"
    rt, eid, calls, ask = await lamp(installed)
    if action == "off":
        rt.hass.states.async_set(eid, "on", dict(rt.hass.states.get(eid).attributes))
    await ask(old)
    chat = session(installed)
    assert chat.pending.get("needs_name") and chat.pending["op"] != action
    q = "Könntest du das Fensterlicht bi tte einnschalten?"
    if guard == "unknown":
        q = q.replace("Fensterlicht", "Fernsterlicht")
    if guard == "negative":
        q = q.replace("bi tte", "nicht")
    prompt = await ask(q)
    assert not calls and not chat.pending, prompt
    if guard not in ("unknown", "negative"):
        assert "an oder aus" in prompt and "Fensterlicht" in prompt
    else:
        assert "direction_target" not in chat.refs
    if guard == "expired":
        issued, ref = chat.refs["direction_target"]
        chat.refs["direction_target"] = (issued - 31, ref)
    elif guard == "blocked":
        await grant(rt, installed[2].id, [eid], "block")
    elif guard == "stop":
        await ask("Stopp")
    output = await ask("Ja" if guard == "yes" else reply, "other" if guard == "changed_chat" else "chat14")
    await ask("Ja")
    assert [r[:2] for r in calls] == ([("turn_" + action, eid)] if guard == "fresh" else []), output
    assert not rt.paid.calls and not rt.provider.calls and not rt.planner.tasks and not rt.db.jobs
