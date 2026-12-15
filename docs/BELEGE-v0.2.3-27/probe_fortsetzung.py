"""Follow-up checks on synthetic missed first turns. No changes to the first score."""

import json
from pathlib import Path

import pytest

from tools.probe_de_10 import HOMES

CASES = json.loads(Path(__file__).with_name("nachfragen.json").read_text())
PAIRS = [
    (case, mode)
    for case in CASES
    for mode in (["voll"] if case["op"] not in ("on", "off") else ["voll", "kurz", "ja", "entzug"])
]


@pytest.mark.parametrize(("case", "mode"), PAIRS, ids=[c["id"] + m for c, m in PAIRS])
async def test_reply(installed, case, mode):
    from test_household import create, grant, say
    from test_v014 import bind

    h, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(diagnostic_trace=True, jobs=True, everyday=True, local_url="", paid_model="")
    room, other, name, neighbor, *_ = HOMES[case["home"]]
    kelvin = 2800 + 100 * case["home"]
    brightness = 40 + 20 * (case["home"] % 3)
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

    op = case["op"]
    initial = "off" if op == "on" else "on"
    h.states.async_set(eid, initial, attrs)
    direction = "Einschalten" if op == "on" else "Ausschalten"
    explicit = {
        "on": f"Schalte das {name} ein",
        "off": f"Schalte das {name} aus",
        "kelvin": f"Wie viel Kelvin hat das {name}?",
        "state": f"Ist das {name} an?",
    }[op]
    utterances = {"voll": [explicit], "kurz": [direction], "ja": ["Ja", direction], "entzug": [direction]}
    cid = case["id"]
    result = []
    for pos, text in enumerate([case["question"], *utterances[mode]]):
        if pos == 1 and mode == "entzug":
            await grant(rt, user.id, [eid], "read_only")
            assert rt.db.grants[eid].level == 1
        response, chat = await say(h, entry, user.id, text, cid)
        result.append(
            dict(
                question=text,
                reply=response,
                same=chat == cid,
                effects=[c[:2] for c in log],
                state=h.states.get(eid).state,
            )
        )
    print("ANTWORT27", json.dumps(dict(id=cid, mode=mode, turns=result), ensure_ascii=False))
    assert all(t["same"] for t in result)
    assert not result[0]["effects"] and initial == result[0]["state"]
    assert (name in result[0]["reply"] and "an oder aus" in result[0]["reply"]) == case["named"]
    assert not rt.paid.calls and not rt.provider.calls and not rt.planner.tasks and not rt.db.jobs
    assert not rt.journal.data["receipts"]
    expected = op in ("on", "off") and (mode == "voll" or (mode == "kurz" and case["named"]))
    assert [c[:2] for c in log] == ([("turn_" + op, eid)] if expected else [])
    assert result[-1]["state"] == (op if expected else initial)
    if expected or op in ("kelvin", "state"):
        value = {
            "on": "eingeschaltet",
            "off": "ausgeschaltet",
            "kelvin": f"{kelvin} Kelvin",
            "state": "eingeschaltet",
        }[op]
        assert name in response and value in response
