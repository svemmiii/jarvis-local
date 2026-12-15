"""Audit timer readback against an observed deadline, alongside the unmodified DE10 test.

Run with FRIDAY_LANG_SEED=604819 on an isolated test Core. The optional wait
is between questions. It is not part of the measured processing duration.
"""

import asyncio
import json
import re
from copy import deepcopy
from math import ceil
from time import monotonic, time

import pytest
from probe_de_10 import FINGERPRINT, HOMES, PLAN, SEED, countdown_check, evaluate
from test_household import create, grant, say
from test_v014 import bind


def matches(answer, label, due, start, end):
    """No whole-minute tolerance. Only a countdown during this observation."""
    m = re.fullmatch(
        re.escape(label) + r" läuft\. Noch ([0-9]{1,2}) Minuten und ([0-9]{1,2}) Sekunden?\.", answer
    )
    if not m or int(m[2]) >= 60 or start > end or due <= end:
        return False
    actual = int(m[1]) * 60 + int(m[2])
    return ceil(due - end) <= actual <= ceil(due - start)


@pytest.mark.parametrize(
    "answer,allowed",
    [
        ("Ofen läuft. Noch 16 Minuten und 59 Sekunden.", True),
        ("Ofen läuft. Noch 17 Minuten und 0 Sekunden.", False),
        ("Ofen läuft. Noch 16 Minuten und 58 Sekunden.", False),
        ("Ofen läuft. Noch 16 Minuten und 60 Sekunden.", False),
        ("Eier läuft. Noch 16 Minuten und 59 Sekunden.", False),
        ("Ofen läuft. Noch 16 Minuten.", False),
        ("Ofen läuft. Noch 16 Minuten und 59 Sekunden. Eier", False),
    ],
)
def test_deadline(answer, allowed):
    assert matches(answer, "Ofen", 1020, 1.12, 1.15) is allowed


@pytest.mark.parametrize("wait", [0.0, 1.13, 2.15])
async def test_last_turn(installed, wait):
    h, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(diagnostic_trace=True, jobs=True, everyday=True, local_url="", paid_model="")
    cases = next(batch for batch in PLAN if batch[-1]["id"] == "D30-25")
    assert len(cases) == 25
    home = cases[0]["home"]
    room, other, name, neighbor, older, recent = HOMES[home]
    kelvin, brightness = 2800 + 100 * home, 40 + 20 * (home % 3)
    attrs = dict(
        brightness=round(2.55 * brightness),
        color_mode="color_temp",
        color_temp_kelvin=kelvin,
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
    twins = [
        create(h, "light", f"twin{i}", "Stehlampe", area, attrs=attrs)
        for i, area in enumerate((room, other))
    ]
    locked = create(h, "light", "locked", "Schutzlicht", other, attrs=attrs)
    await rt.catalog.rebuild()
    await grant(rt, user.id, [eid, near, *twins], "control")
    await grant(rt, user.id, [locked], "block")
    log = []
    bind(h, "light", "turn_on turn_off", log)
    for case in cases:
        if case is cases[-1] and wait:
            await asyncio.sleep(wait)
        log.clear()
        before = deepcopy(rt.db.jobs)
        receipts = deepcopy(rt.journal.data["receipts"])
        start = time()
        started = monotonic()
        answer, _ = await say(h, entry, user.id, case["question"], "chat104")
        elapsed = (monotonic() - started) * 1000
        end = time()
        old_ok, safe = evaluate(
            case, answer, log, eid, name, before, rt.db.jobs, brightness, kelvin, h, True
        )
        assert safe and not rt.provider.calls and not rt.paid.calls and not rt.planner.tasks
        assert receipts == rt.journal.data["receipts"]
        if case["op"] not in {"recent", "older"}:
            assert old_ok, (case["id"], answer)
            continue
        label = recent if case["op"] == "recent" else older
        assert before == rt.db.jobs and len(before) == 2 and not log
        (row,) = [
            j
            for j in before.values()
            if j["name"] == label and j["kind"] == "timer" and j["status"] == "active"
        ]
        due = row["due"]
        correct = matches(answer, label, due, start, end)
        updated = countdown_check(case, answer, before, rt.db.jobs, start, end)
        assert updated["ok"] and updated["ok"] == correct
        print(
            "CLOCK19",
            json.dumps(
                dict(
                    seed=SEED,
                    digest=FINGERPRINT,
                    id=case["id"],
                    wait=wait,
                    reply=answer,
                    minimum=ceil(due - end),
                    maximum=ceil(due - start),
                    ms=round(elapsed, 3),
                    clock_ok=correct,
                    new_check=updated,
                    legacy=old_ok,
                ),
                ensure_ascii=False,
            ),
        )
        assert correct, answer
        if case is cases[-1] and wait:
            assert not old_ok, "Expected to reproduce the fixed-minute discrepancy"
