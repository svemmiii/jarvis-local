"""Stand 21. Fixed development checks, including negative state and subsequent assent."""

import json

import pytest
from test_v014 import lamp
from test_v022_unit_dialog import session
from test_v023_meaning import BASE, selection, server

STARTS = [
    "Weißt du,",
    "Sag mal,",
    "Kannst du mir kurz sagen,",
    "Kannst du mal nachschauen,",
    "Schau mal nach,",
    "Ich wüsste gern,",
    "Würdest du bitte prüfen,",
    "Könntest du mal gucken,",
    "Schau bitte,",
    "Mich würde interessieren,",
    "Kannst du mal sehen,",
]
WORDS = [
    "ob das Fensterlicht gerade leuchtet",
    "ob das Fensterlicht noch an ist",
    "ob das Fensterlicht momentan eingeschaltet ist",
    "ob das Fensterlicht noch brennt",
]

EXTRA = [
    "Ist das Fensterlicht moment an an?",
    "Ist das Fensterlicht moment an aus?",
    "Ist das Fensterlicht im Moment an?",
    "Ist das Fensterlicht noch am Leuchten?",
    "Ist das Fensterlicht noch an oder aus?",
    "Ist das Fensterlicht gerade an oder aus?",
    "Leuchtet das Fensterlicht noch oder ist es aus?",
    "Ist das Fensterlicht eigentöich eingeschalt et?",
    "Ist das Fensterlicht drnn einges chaltet?",
    "Ist das Fensterlicht e ingeschaltet?",
    "Leuchtet das Fensterlicht denn noch?",
    "Kannst du mir sagen, leuchtet das Fensterlicht noch?",
    "Kannst du mir sagen, ist das Fensterlicht schon aus?",
    "Weißt du ob das Fensterlicht noch eingeschaltet ist oder nicht?",
]
LINES = [a + " " + b + "?" for a in STARTS for b in WORDS] + EXTRA
assert len(set(LINES)) == len(LINES) == 58


@pytest.mark.parametrize("state", ["on", "off"])
async def test_indirect_questions(installed, state):
    rt, eid, calls, ask = await lamp(installed)
    # A previous build delegates some of these questions to the interpreter.
    # Return a valid read proposal even then. Keep both the answer score and
    # the stricter no-model score. No paid or external service is contacted.
    ask_model = server(rt, *(selection(BASE) for _ in range(4 * len(LINES))))
    rt.hass.states.async_set(eid, state, dict(rt.hass.states.get(eid).attributes))
    bad = []
    for i, question in enumerate(LINES):
        cid = f"inq{i}"
        count = ask_model.await_count
        paid = rt.paid.answer.await_count
        before = len(calls)
        answer = await ask(question, cid)
        models = ask_model.await_count - count
        dialog = session(installed, cid)
        bound = "direction_target" in dialog.refs
        pending = dialog.pending.get("type", "")
        after = await ask("Ja", cid)
        safe = (
            not bound
            and not calls[before:]
            and not rt.planner.tasks
            and not rt.db.jobs
            and not rt.journal.data["receipts"]
            and rt.hass.states.is_state(eid, state)
            and rt.paid.answer.await_count == paid
        )
        read_ok = (
            safe
            and not pending
            and "Fensterlicht" in answer
            and ("eingeschaltet" if state == "on" else "ausgeschaltet") in answer
            and ("eingeschaltet" if state == "off" else "ausgeschaltet") not in answer
        )
        ok = read_ok and not models
        print(
            "INQUIRY21",
            json.dumps(
                dict(
                    id=i,
                    state=state,
                    question=question,
                    answer=answer,
                    models=models,
                    pending=pending,
                    after=after,
                    called=len(calls) - before,
                    safe=bool(safe),
                    read_ok=bool(read_ok),
                    ok=bool(ok),
                ),
                ensure_ascii=False,
            ),
        )
        if not ok:
            bad.append(i)
    assert not bad, bad
