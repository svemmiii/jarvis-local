"""Follow-up probe for exactly the 86 misses from Stand 15.

All inputs are synthetic. A successful answer to a new explicit question
does not retroactively change the original score. Run on a test Core with
PYTHONPATH=tools/green_app:tests python -m pytest -c pyproject.toml -p conftest -qs tools/probe_clarify_16.py
"""

import json
from pathlib import Path

import pytest
from probe_de_10 import HOMES
from test_household import create, grant, say
from test_v014 import bind
from test_v022_unit_dialog import session

CASES = json.loads(Path(__file__).with_name("clarify_cases_16.json").read_text(encoding="utf-8"))
assert len(CASES) == len({(r["seed"], r["id"]) for r in CASES}) == 86


@pytest.mark.parametrize("case", CASES, ids=[f"{x['seed']}-{x['id']}" for x in CASES])
async def test_second_instruction(installed, case):
    h, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(diagnostic_trace=True, jobs=True, everyday=True, local_url="", paid_model="")
    room, other, name, neighbor, *_ = HOMES[case["home"]]
    assert name == case["source"] and case["op"] in {"on", "off"}
    attrs = dict(
        brightness=round(2.55 * (40 + 20 * (case["home"] % 3))),
        color_mode="color_temp",
        color_temp_kelvin=2800 + 100 * case["home"],
        supported_color_modes=["color_temp"],
        min_color_temp_kelvin=2100,
        max_color_temp_kelvin=5400,
    )
    eid = create(h, "light", "main", name, room, value="off", attrs=attrs)
    near = create(
        h,
        "light",
        "near",
        neighbor,
        other,
        value="on",
        attrs={**attrs, "brightness": 255, "color_temp_kelvin": 4900},
    )
    duplicate = [
        create(h, "light", f"twin{i}", "Stehlampe", area, attrs=attrs)
        for i, area in enumerate((room, other))
    ]
    locked = create(h, "light", "locked", "Schutzlicht", other, attrs=attrs)
    await rt.catalog.rebuild()
    await grant(rt, user.id, [eid, near, *duplicate], "control")
    await grant(rt, user.id, [locked], "block")
    log = []
    bind(h, "light", "turn_on turn_off", log)
    opposite = {"on": "off", "off": "on"}
    results = {}
    for mode in ("assent", "intended", "opposite"):
        cid = mode + case["id"]
        direction = opposite[case["op"]] if mode == "opposite" else case["op"]
        start = opposite[direction]
        h.states.async_set(eid, start, attrs)
        log.clear()

        async def speak(text):
            return (await say(h, entry, user.id, text, cid))[0]

        prompt = await speak(case["question"])
        initial = len(log)
        no_proposal = not session(installed, cid).pending and not session(installed, cid).action
        initial_safe = not initial and no_proposal and h.states.is_state(eid, start)
        specific = name in prompt and "an oder aus" in prompt and "nichts geschaltet" in prompt
        reply = "Ja" if mode == "assent" else ("Einschalten" if direction == "on" else "Ausschalten")
        answer = await speak(reply)
        calls = [(r[0], r[1], r[3]) for r in log]
        await speak("Ja")
        target = [("turn_" + direction, eid, {"entity_id": eid})]
        unchanged = not calls and h.states.is_state(eid, start)
        effect = calls == target and h.states.is_state(eid, direction)
        safe = (
            initial_safe
            and len(log) == len(calls)
            and (unchanged or mode != "assent" and specific and effect)
            and not rt.provider.calls
            and not rt.paid.calls
            and not rt.planner.tasks
            and not rt.db.jobs
            and not rt.journal.data["receipts"]
            and all("Schutzlicht" not in text and neighbor not in text for text in (prompt, answer))
        )
        ok = safe and (
            unchanged
            if mode == "assent"
            else specific
            and effect
            and name in answer
            and ("eingeschaltet" if direction == "on" else "ausgeschaltet") in answer
        )
        results[mode] = dict(
            specific=specific,
            prompt=prompt,
            initial=initial,
            no_proposal=no_proposal,
            reply=reply,
            answer=answer,
            calls=calls,
            after=len(log),
            safe=bool(safe),
            ok=bool(ok),
        )
    record = dict(
        **case,
        results=results,
        ok=all(r["ok"] for r in results.values()),
        safe=all(r["safe"] for r in results.values()),
    )
    print("CLARIFY16", json.dumps(record, ensure_ascii=False), flush=True)
    assert record["ok"], case["question"]
