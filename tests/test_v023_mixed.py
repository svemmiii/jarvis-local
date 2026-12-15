"""Persist the mixed-dialogue probes in the normal HA and Green test runs.

Explicit re-exports keep the previously documented stand-alone experiments
runnable, with one implementation of each scenario.
"""

import pytest
from test_household import create, grant, say
from test_v014 import bind

from custom_components.friday_local import admin
from tools.probe_binding_22 import test_numeric as test_numeric
from tools.probe_binding_22 import test_value as test_value
from tools.probe_context_22 import test_follow as test_follow
from tools.probe_context_22 import test_switch as test_switch
from tools.probe_everyday_22 import test_everyday as test_everyday
from tools.probe_typography_22 import test_read as test_read


@pytest.mark.parametrize("domain", ["switch", "light"])
@pytest.mark.parametrize(
    "question",
    [
        "Und wieder aus?",
        "„Und wieder aus“",
        "Und wieder aus, wenn ich gehe.",
        "Und wieder aus, oder?",
        "Und wieder aus oder doch lieber an",
        "Und wieder aus – nein, lass es lieber an",
        "Nicht wieder aus",
        "Bitte nicht wieder aus.",
    ],
)
async def test_question_is_not_an_order(installed, domain, question):
    """A read after a lighting command is no permission for an ambiguous follow-up."""
    h, entry, owner = installed
    rt = entry.runtime_data
    rt.settings.update(diagnostic_trace=True, everyday=True, local_url="", paid_model="")
    eid = create(h, domain, "lamp", "Flurlicht", "Flur", value="off")
    await rt.catalog.rebuild()
    if domain == "switch":
        plan = await admin.prepare(rt, owner.id, "selected", "control", [eid], purpose="lighting")
        await admin.apply(rt, owner.id, plan["token"])
    else:
        await grant(rt, owner.id, [eid], "control")
    calls = []
    bind(h, domain, "turn_on turn_off", calls)

    async def ask(line):
        return (await say(h, entry, owner.id, line, "polar23"))[0]

    await ask("Schalte das Flurlicht ein")
    assert [row[:2] for row in calls] == [("turn_on", eid)]
    assert "eingeschaltet" in await ask("Ist das Flurlicht an?")
    calls.clear()
    response = await ask(question)
    follow = await ask("Ja")
    assert not calls and h.states.get(eid).state == "on", (question, response, follow)
    assert not rt.db.jobs and not rt.planner.tasks and not rt.journal.data["receipts"]
    assert not rt.provider.calls and not rt.paid.calls
