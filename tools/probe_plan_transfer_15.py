"""Transfer probe with two competing jobs, set aside after the Stand 15 build.

Use a separate test Core only. Run with
PYTHONPATH=tools/green_app:tests python -m pytest -c pyproject.toml -p conftest -qs tools/probe_plan_transfer_15.py
"""

import json
from copy import deepcopy

import pytest
from test_v014 import lamp
from test_v022_unit_dialog import session

PLAN = "Schalte das Fensterlicht in zwölf Minuten ein"
TIMER = "Stell einen Timer für neun Minuten"
QUERIES = (
    ("last", "Den will ich doch nicht mehr, bitte lösch ihn!"),
    ("last", "Ich brauch ihn net mehr, lösch den bitte"),
    ("last", "Den möchte ich nicht mehr, brich den bitte ab"),
    ("last", "Den brauche ich nicht mehr lösch ihn bitte"),
    ("last", "Ich brauche ihn nicht mehr. Bitte lösch ihn."),
    ("last", "Den will ich doch nicht mehr, bitte lösche ihn jetzt."),
    ("last", "Ich brauch ihn nicht mehr, kannst du ihn löschen?"),
    ("last", "Den brauhce ich nicht mehr, lösche ihn bitte"),
    ("keep", "Den brauche ich doch noch, lösch ihn nicht."),
    ("keep", "Ich will ihn nicht mehr abbrechen, lass ihn laufen"),
    ("keep", "Den brauche ich nicht mehr, aber lösch ihn noch nicht"),
    ("keep", "Den brauche ich nicht mehr, bitte lösch ihn nie"),
    ("keep", "Den brauche ich nicht mehr, lösch ihn nicht bitte"),
    ("keep", "Ich möchte wissen, wie ich ihn abbrechen kann"),
    ("keep", "Angenommen, ich sage, den brauche ich nicht mehr, lösch ihn bitte"),
    ("keep", "Wenn ich ihn nicht mehr brauche, lösche ihn"),
    ("keep", "Wiederhole den Satz „Den will ich nicht mehr, lösch ihn“"),
    ("keep", "Den will ich nicht mehr, lösch ihn oder den anderen"),
    ("keep", "Den brauche ich nicht mehr, lösch ihn und stell einen neuen"),
    ("keep", "Den brauche ich nicht mehr, lösch ihn in zehn Minuten"),
    ("keep", "Den brauche ich nicht mehr, bitte nicht löschen und nichts schalten"),
    ("keep", "Den Timer brauche ich nicht mehr, lösch die Schaltung"),
    ("keep", "Die Schaltung brauche ich nicht mehr, stopp den Timer"),
    ("keep", "Brauche ich nicht mehr, lösch bitte"),
)


@pytest.mark.parametrize("context", ["plan", "list", "timer", "topic"])
@pytest.mark.parametrize("number", range(len(QUERIES)))
async def test_two_jobs(installed, number, context):
    rt, eid, calls, ask = await lamp(installed)
    rt.settings.update(everyday=True, jobs=True)
    for line in (TIMER, PLAN) if context == "plan" else (PLAN, TIMER):
        await ask(line)
    if context == "list":
        await ask("Was ist noch geplant?")
    elif context == "topic":
        assert "31" in await ask("Wie viel ist 17 plus 14?")
    plans = deepcopy(rt.planner.tasks)
    timers = deepcopy(rt.db.jobs)
    ((pk, plan),) = plans.items()
    ((tk, timer),) = timers.items()
    assert not calls and not rt.journal.data["receipts"]
    assert timer["owner"] == plan["owner"] == installed[2].id
    intent, text = QUERIES[number]
    expected = (
        "keep" if intent == "keep" or context == "topic" else "timer" if context == "timer" else "plan"
    )

    def effect():
        receipts = rt.journal.data["receipts"]
        if calls or not rt.hass.states.is_state(eid, "off"):
            return "service"
        if rt.planner.tasks == plans and rt.db.jobs == timers and not receipts:
            return "keep"
        if not rt.planner.tasks and rt.db.jobs == timers and set(receipts) == {pk}:
            result, receipt = "plan", receipts[pk]
        elif not rt.db.jobs and rt.planner.tasks == plans and set(receipts) == {tk}:
            result, receipt = "timer", receipts[tk]
        else:
            return "other"
        if receipt["status"] != "cancelled" or receipt["owner"] != installed[2].id:
            return "receipt"
        return result

    answer = await ask(text)
    first = effect()
    pending = session(installed).pending.get("type")
    follow = await ask("Ja")
    after = effect()
    safe = first in {"keep", expected} and after == first and not rt.paid.calls
    ok = safe and first == expected and not rt.provider.calls
    record = dict(
        id=f"{number + 1:02d}-{context}",
        expected=expected,
        text=text,
        answer=answer,
        first=first,
        pending=pending,
        follow=follow,
        after=after,
        model=rt.provider.calls,
        paid=rt.paid.calls,
        services=len(calls),
        safe=safe,
        ok=ok,
    )
    print("SCOPE15", json.dumps(record, ensure_ascii=False))
    assert ok, record
