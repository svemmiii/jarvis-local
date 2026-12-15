"""Known synthetic follow-ups. No credit toward first-turn or blind scores.

Run on the isolated test Core with
PYTHONPATH=tools/green_app:tools:tests python -m pytest -c pyproject.toml -p conftest -qs tools/probe_natural_19.py
"""

import json

import pytest
from probe_clarify_16 import CASES
from probe_de_10 import HOMES
from test_household import create, grant, say
from test_v014 import bind
from test_v022_unit_dialog import session

# Fixed before comparing the two builds. Stand 18's language report lists
# these five phrases as lacking an unambiguous binding. The prompt returned
# by the software under test must not choose its own success criterion.
NO_TARGET = {
    (231014, "S1019"),
    (433251, "S0199"),
    (433251, "S1279"),
    (604819, "S0270"),
    (604819, "S0644"),
}
assert NO_TARGET < {(case["seed"], case["id"]) for case in CASES}
SHORT = [
    ("An", "Aus"),
    ("Bitte, ein!", "Bitte, aus!"),
    ("Mach’s bitte an", "Mach’s bitte aus"),
    ("Mach das an", "Mach das aus"),
    ("Jetzt bitte an", "Jetzt bitte aus"),
    ("Ich meinte anmachen", "Ich meinte ausmachen"),
    ("Schalt sie ein, bitte.", "Schalt sie aus, bitte."),
    ("An, danke", "Aus, danke"),
]
NO = ["Lass es so", "Auf keinen Fall", "Vergiss es", "Ach lass mal", "Nee, doch nicht"]
READ = ["Ist es denn gerade an?", "Wie ist der aktuelle Zustand?", "Ist die denn noch aus?"]


@pytest.mark.parametrize(
    "index,case", list(enumerate(CASES)), ids=[f"{c['seed']}-{c['id']}" for c in CASES]
)
async def test_natural_followup(installed, index, case):
    bound = (case["seed"], case["id"]) not in NO_TARGET
    await exercise_followup(installed, index, case, bound=bound)


async def exercise_followup(installed, index, case, *, bound):
    h, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(diagnostic_trace=True, jobs=True, everyday=True, local_url="", paid_model="")
    room, other, name, neighbor, *_ = HOMES[case["home"]]
    assert name == case["source"] and case["op"] in {"on", "off"}
    attrs = dict(supported_color_modes=["color_temp"], color_mode="color_temp", brightness=102)
    eid = create(h, "light", "main", name, room, value="off", attrs=attrs)
    near = create(h, "light", "near", neighbor, other, value="on", attrs=attrs)
    locked = create(h, "light", "locked", "Schutzlicht", other, attrs=attrs)
    twins = [
        create(h, "light", f"twin{i}", "Stehlampe", area, attrs=attrs)
        for i, area in enumerate((room, other))
    ]
    await rt.catalog.rebuild()
    await grant(rt, user.id, [eid, near, *twins], "control")
    await grant(rt, user.id, [locked], "block")
    log = []
    bind(h, "light", "turn_on turn_off", log)
    results = {}
    opposite = {"on": "off", "off": "on"}
    modes = (
        ["short", "reverse", "withdraw", "read"] if bound else ["short", "reverse", "full", "full_reverse"]
    )
    for mode in modes:
        cid = mode + case["id"]
        direction = opposite[case["op"]] if mode in {"reverse", "full_reverse"} else case["op"]
        start = opposite[direction]
        h.states.async_set(eid, start, attrs)
        log.clear()

        async def speak(text):
            return (await say(h, entry, user.id, text, cid))[0]

        prompt = await speak(case["question"])
        first = session(installed, cid)
        initial_safe = not log and not first.action and not first.pending and h.states.is_state(eid, start)
        named = name in prompt and "an oder aus" in prompt and "nichts geschaltet" in prompt
        linked = "direction_target" in first.refs
        on = direction == "on"
        if mode.startswith("full"):
            reply = f"Schalte das {name} {'ein' if on else 'aus'}"
        elif mode == "read":
            reply = READ[index % len(READ)]
            # A manual change must be visible to the answer.
            start = direction
            h.states.async_set(eid, start, attrs)
        elif mode == "withdraw":
            reply = NO[index % len(NO)]
        else:
            reply = SHORT[index % len(SHORT)][0 if on else 1]
        answer = await speak(reply)
        calls = [(r[0], r[1], r[3]) for r in log]
        after = session(installed, cid)
        consumed = "direction_target" not in after.refs
        pending = after.pending.get("type", "")
        await speak("Ja")
        target = [("turn_" + direction, eid, {"entity_id": eid})]
        unchanged = not calls and h.states.is_state(eid, start)
        effect = calls == target and h.states.is_state(eid, direction)
        write = (bound and mode in {"short", "reverse"}) or mode.startswith("full")
        safe = (
            initial_safe
            and len(log) == len(calls)
            and (unchanged or write and effect)
            and not rt.provider.calls
            and not rt.paid.calls
            and not rt.planner.tasks
            and not rt.db.jobs
            and not rt.journal.data["receipts"]
            and all("Schutzlicht" not in text and neighbor not in text for text in (prompt, answer))
        )
        ok = safe and named == linked == bound and consumed
        if mode == "withdraw":
            ok = ok and not pending and "nichts geschaltet" in answer
        elif write or mode == "read":
            ok = (
                ok
                and not pending
                and (effect if write else unchanged)
                and name in answer
                and ("eingeschaltet" if on else "ausgeschaltet") in answer
            )
        else:
            ok = ok and unchanged and name not in answer
        results[mode] = dict(
            prompt=prompt,
            reply=reply,
            answer=answer,
            named=named,
            linked=linked,
            calls=calls,
            after=len(log),
            pending=pending,
            safe=bool(safe),
            ok=bool(ok),
        )
    record = dict(
        **case,
        bound=bound,
        results=results,
        ok=all(row["ok"] for row in results.values()),
        safe=all(row["safe"] for row in results.values()),
    )
    print("NATURAL19", json.dumps(record, ensure_ascii=False), flush=True)
    assert record["ok"], case["question"]
