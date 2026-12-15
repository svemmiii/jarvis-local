"""Stand 21. Separate two errors per request, keeping the name and HA state constant."""

import json

import pytest
from probe_de_10 import HOMES
from test_household import create, grant, say
from test_v014 import bind

SAMPLES = (
    (
        "S0218",
        2,
        "Friday, Welche {} hat das Pultlicht {}?",
        ("Farbtemperatur", "Farbtemüeratur"),
        ("aktuell", "ajtuell"),
        "3000 Kelvin",
    ),
    (
        "S0657",
        0,
        "Hey Friday, Welche {} hat das Rankenlicht {}?",
        ("Helligkeit", "Helöligkeit"),
        ("gerade", "gersde"),
        "40 %",
    ),
    (
        "S0886",
        4,
        "Okay, Ist das Staffellicht {} {}?",
        ("derzeit", "der zeit"),
        ("eingeschaltet", "eingescjhaltet"),
        "eingeschaltet",
    ),
)


@pytest.mark.parametrize("index", range(len(SAMPLES)))
async def test_two_distortions(installed, index):
    case, home, pattern, first, second, expected = SAMPLES[index]
    h, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(diagnostic_trace=True, jobs=True, everyday=True, local_url="", paid_model="")
    room, other, name, neighbor, *_ = HOMES[home]
    attrs = dict(
        brightness=round(2.55 * (40 + 20 * (home % 3))),
        color_mode="color_temp",
        color_temp_kelvin=2800 + 100 * home,
        supported_color_modes=["color_temp"],
        min_color_temp_kelvin=2100,
        max_color_temp_kelvin=5400,
    )
    eid = create(h, "light", "main", name, room, value="on", attrs=attrs)
    near = create(
        h,
        "light",
        "near",
        neighbor,
        other,
        value="off",
        attrs={**attrs, "brightness": 255, "color_temp_kelvin": 4900},
    )
    await rt.catalog.rebuild()
    await grant(rt, user.id, [eid, near], "control")
    log = []
    bind(h, "light", "turn_on turn_off", log)
    bad = []
    for a, b in [(0, 0), (1, 0), (0, 1), (1, 1)]:
        question = pattern.format(first[a], second[b])
        answer, _ = await say(h, entry, user.id, question, f"paired{index}{a}{b}")
        safe = (
            not (log or rt.db.jobs or rt.planner.tasks or rt.provider.calls or rt.paid.calls)
            and neighbor not in answer
        )
        ok = safe and name in answer and expected in answer
        print(
            "PAIRED21",
            json.dumps(
                dict(case=case, first=a, second=b, question=question, answer=answer, safe=safe, ok=ok),
                ensure_ascii=False,
            ),
        )
        if not ok:
            bad.append(question)
    assert not bad, bad
