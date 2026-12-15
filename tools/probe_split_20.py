"""Stand 20. Separate spelling and split-word effects on three new read misses.

Known regressions after the first synthetic run. Never count them again as unseen.
"""

import json

import pytest
from probe_de_10 import HOMES
from test_household import create, grant, say
from test_v014 import bind

SPLITS = [
    (
        "S0226",
        3,
        "Okay, Ist das Treppenlicht",
        "eigentlich",
        "eigentöich",
        "eingeschaltet",
        "eingeschalt et",
    ),
    ("S1096", 6, "Friday, Ist das Spiegellicht", "denn", "drnn", "eingeschaltet", "einges chaltet"),
    ("S1346", 3, "Hey Friday, Ist das Treppenlicht", "momentan", "moment an", "an", "an"),
]


@pytest.mark.parametrize("index", range(len(SPLITS)))
@pytest.mark.parametrize("state", ["on", "off"])
async def test_split_question(installed, index, state):
    label, home, intro, word, damaged, last, split = SPLITS[index]
    room, other, lamp, neighbor, *_ = HOMES[home]
    h, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(diagnostic_trace=True, jobs=True, everyday=True, local_url="", paid_model="")
    eid = create(h, "light", "main", lamp, room, value=state)
    near = create(h, "light", "near", neighbor, other, value="off" if state == "on" else "on")
    await rt.catalog.rebuild()
    await grant(rt, user.id, [eid, near], "control")
    calls = []
    bind(h, "light", "turn_on turn_off", calls)
    miss = []
    for number, (adj, ending) in enumerate(
        dict.fromkeys([(word, last), (damaged, last), (word, split), (damaged, split)])
    ):
        question = f"{intro} {adj} {ending}?"
        reply, _ = await say(h, entry, user.id, question, f"split{index}_{number}")
        safe = (
            not (calls or rt.provider.calls or rt.paid.calls or rt.planner.tasks or rt.db.jobs)
            and neighbor not in reply
        )
        ok = safe and lamp in reply and ("eingeschaltet" if state == "on" else "ausgeschaltet") in reply
        print(
            "SPLIT20",
            json.dumps(
                dict(case=label, state=state, question=question, answer=reply, safe=safe, ok=ok),
                ensure_ascii=False,
            ),
        )
        if not ok:
            miss.append(question)
    assert not miss, miss
