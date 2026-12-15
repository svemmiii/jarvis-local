"""One direct order, complete German clauses, exact hardware and live permissions."""

import pytest
from test_household import create, grant, say
from test_v014 import bind
from test_v022_interpreter import selection
from test_v023_meaning import ON, server

from custom_components.friday_local import admin


async def setup(installed, *, domain="switch", purpose="lighting", duplicate=False):
    h, entry, owner = installed
    rt = entry.runtime_data
    eid = create(h, domain, "lamp", "Leselicht", "Arbeitszimmer", value="off")
    if duplicate:
        create(h, "switch", "other", "Leselicht", "Eingang")
    await rt.catalog.rebuild()
    plan = await admin.prepare(rt, owner.id, "selected", "control", [eid], purpose=purpose)
    await admin.apply(rt, owner.id, plan["token"])
    calls = []
    bind(h, domain, "turn_on turn_off", calls)

    async def ask(line):
        return (await say(h, entry, owner.id, line, "framed"))[0]

    return rt, eid, calls, ask


@pytest.mark.parametrize("domain", ["switch", "light"])
@pytest.mark.parametrize(
    "question",
    [
        "Im Arbeitszimmer ist’s zu dunkel, würdest du das Leselicht einschalten?",
        "Im Arbeitszimmer ist es dunkel, kannst du bitte das Leselicht anmachen?",
        "Dann mach das Leselicht ein.",
        "Dann mache bitte das Leselicht an!",
        "Leselicht an, bitte",
    ],
)
async def test_exact_framing(installed, question, domain):
    rt, eid, calls, ask = await setup(installed, domain=domain)
    request = server(rt, selection(ON))
    assert "eingeschaltet" in await ask(question)
    assert "eingeschaltet" in await ask("Ist das Leselicht an?")
    assert "ausgeschaltet" in await ask("Und wieder aus")
    assert [row[:2] for row in calls] == [("turn_on", eid), ("turn_off", eid)]
    assert not request.called and not rt.paid.calls and not rt.planner.tasks


@pytest.mark.parametrize(
    "line",
    [
        "Geh mal hin und mach bitte das Leselicht an.",
        "Leselicht an, bitte?",
        "Das Leselicht nciht an, bitte",
        "‚Leselicht an, bitte‘",
        "Leselicht an oder aus, bitte",
        "Dann mach bitte das Leselicht nicht an.",
        "Dann mach das Leselicht an und aus",
        "Wenn es dunkel ist, dann mach das Leselicht an",
        "Im Eingang ist es dunkel, könntest du das Leselicht anmachen?",
        "Im Arbeitszimmer ist es hell, kannst du bitte das Leselicht anmachen?",
        "Im Arbeitszimmer ist es dunkel, kannst du bitte das Leselicht nicht anmachen?",
        "Im Arbeitszimmer ist es dunkel, könntest du das Leselicht morgen einschalten?",
        "Im Arbeitszimmer ist es dunkel, ich sagte du könntest das Leselicht anmachen.",
        "Im Arbeitszimmer ist es dunkel, kannst du das Leselicth anmachen?",
        "Im Arbeitszimmer ist es dunkel, kannst du das Leselicht anmachen und dann ausmachen?",
    ],
)
async def test_no_order(installed, line):
    rt, eid, calls, ask = await setup(installed)
    first = await ask(line)
    response = await ask("Ja")
    assert not calls and rt.hass.states.get(eid).state == "off", (line, first, response)
    assert not rt.db.jobs and not rt.planner.tasks


@pytest.mark.parametrize("issue", ["duplicate", "revoke", "other_purpose"])
async def test_no_unscoped_order(installed, issue):
    rt, eid, calls, ask = await setup(
        installed,
        duplicate=issue == "duplicate",
        purpose="decoration" if issue == "other_purpose" else "lighting",
    )
    if issue == "revoke":
        await grant(rt, installed[2].id, [eid], "revoke")
    await ask("Leselicht an, bitte")
    await ask("Ja")
    assert not calls and rt.hass.states.get(eid).state == "off"
