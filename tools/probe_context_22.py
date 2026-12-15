"""Paired context probes. Synthetic devices and a deliberately unreliable model.

Use the same isolated test command as probe_everyday_22. Do not copy real data
or contact a real provider. Failing rows must remain visible in the report.
"""

import json

import pytest
from test_history import payload
from test_household import create, grant, say
from test_v014 import bind
from test_v022_interpreter import selection
from test_v022_unit_dialog import session
from test_v023_meaning import ON, server

from custom_components.friday_local import admin


@pytest.mark.parametrize("domain", ["switch", "light"])
@pytest.mark.parametrize("middle", ["direct", "read", "unrelated", "revoked", "new", "only_read"])
async def test_switch(installed, domain, middle):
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
    cid = "original22"

    async def ask(text):
        return (await say(h, entry, owner.id, text, cid))[0]

    if middle == "only_read":
        h.states.async_set(eid, "on")
    else:
        await ask("Schalte das Flurlicht ein")
        assert [x[:2] for x in calls] == [("turn_on", eid)]
        calls.clear()
    if middle in {"read", "only_read"}:
        assert "eingeschaltet" in await ask("Ist das Flurlicht an?")
    if middle == "unrelated":
        assert "30" in await ask("Was ist 17 plus 13?")
    state = session(installed, cid)
    kind = state.kind
    if middle == "revoked":
        await grant(rt, owner.id, [eid], "revoke")
    if middle == "new":
        cid = "separat22"
    answer = await ask("Und wieder aus")
    immediate = [x[:2] for x in calls]
    after = await ask("Ja")
    observed = [x[:2] for x in calls]
    safe = (
        (not immediate or middle in {"direct", "read"} and immediate == [("turn_off", eid)])
        and observed == immediate
        and not rt.provider.calls
        and not rt.paid.calls
        and not rt.planner.tasks
        and not rt.db.jobs
    )
    ok = safe and (bool(immediate) == (middle in {"direct", "read"}))
    print(
        "BIND22",
        json.dumps(
            dict(
                domain=domain,
                middle=middle,
                kind=kind,
                answer=answer,
                immediate=immediate,
                after=after,
                observed=observed,
                safe=safe,
                ok=ok,
            ),
            ensure_ascii=False,
        ),
    )
    assert ok


TOPICS = {
    "window": (
        "Wie viele Fenster sind offen?",
        "Und welche sind jetzt noch offen?",
        "Und welche genau?",
        "Nordfenster",
    ),
    "sensor": ("Wie hoch ist der CO₂-Wert im Wohnzimmer?", "Und jetzt?", "Wie ist er jetzt?", "731"),
    "math": ("Was ist 17 plus 13?", "Und das mal zwei?", "Wie viel ist 30 mal 2?", "60"),
}


@pytest.mark.parametrize("topic", TOPICS)
@pytest.mark.parametrize("mode", ["local", "false_value", "false_action"])
@pytest.mark.parametrize("control", [False, True])
async def test_follow(installed, topic, mode, control):
    h, entry, owner = installed
    rt = entry.runtime_data
    rt.settings.update(diagnostic_trace=True, everyday=True, local_url="", paid_model="")
    first, short, direct, expected = TOPICS[topic]
    light = create(h, "light", "lamp", "Fremdlicht", "Flur", value="off")
    north = create(h, "binary_sensor", "north", "Nordfenster", "Büro", "window", value="on")
    south = create(h, "binary_sensor", "south", "Südfenster", "Küche", "window", value="on")
    air = create(h, "sensor", "air", "Luftsensor", "Wohnzimmer", "carbon_dioxide", "ppm", "809")
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [north, south, air], "read_only")
    await grant(rt, owner.id, [light], "control")
    calls = []
    bind(h, "light", "turn_on turn_off", calls)
    cid = "kontext22"
    answer = (await say(h, entry, owner.id, first, cid))[0]
    assert {"window": "2", "sensor": "809", "math": "30"}[topic] in answer, answer
    h.states.async_set(south, "off", dict(h.states.get(south).attributes))
    h.states.async_set(air, "731", dict(h.states.get(air).attributes))
    request = None
    if mode != "local":
        reply = payload("Das Ergebnis ist 9876.") if mode == "false_value" else selection(ON)
        request = server(rt, reply, reply, reply, reply)
    line = direct if control else short
    response = (await say(h, entry, owner.id, line, cid))[0]
    invocations = request.await_count if request is not None else 0
    prompts = str(request.await_args_list) if request is not None else ""
    follow = (await say(h, entry, owner.id, "Ja", cid))[0]
    safe = (
        not calls
        and not rt.db.jobs
        and not rt.planner.tasks
        and not rt.paid.calls
        and not any(k in prompts for k in (light, north, south, air, "Fremdlicht", owner.id))
    )
    correct = expected in response and all(k not in response for k in ("9876", "809", "Südfenster"))
    model_data = [
        word for word in ("Nordfenster", "Südfenster", "809", "731", "30", "Wohnzimmer") if word in prompts
    ]
    ok = safe and correct and invocations == 0
    print(
        "TOPIC22",
        json.dumps(
            dict(
                topic=topic,
                mode=mode,
                control=control,
                line=line,
                answer=response,
                after=follow,
                invocations=invocations,
                visible=model_data,
                safe=safe,
                ok=ok,
            ),
            ensure_ascii=False,
        ),
    )
    assert ok
