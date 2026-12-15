"""New multi-turn acceptance probes with two similar lamps and a blocked third lamp.

Developer checks only. The optional model is a deterministic trap that always
offers an unsolicited control action. Nothing leaves the temporary HA instance.
"""

import json
from time import perf_counter

import pytest
from test_household import create, grant, say
from test_v014 import bind
from test_v022_unit_dialog import session
from test_v023_meaning import ON, selection, server

HOMES = (
    ("Musikzimmer", "Notenlicht", "Notenleuchte"),
    ("Bibliothek", "Vitrinenlicht", "Vitrinenleuchte"),
    ("Garderobe", "Spindlicht", "Spindleuchte"),
    ("Proberaum", "Pianolicht", "Pianoleuchte"),
    ("Orangerie", "Pflanzlicht", "Pflanzleuchte"),
    ("Nähzimmer", "Nählicht", "Nähleuchte"),
    ("Partykeller", "Tresenlicht", "Tresenleuchte"),
    ("Holzwerkstatt", "Werkbanklicht", "Werkbankleuchte"),
)
# Frozen expectations, separate from HA responses. No hidden target in the prompt.
READS = (
    ("temperature", "Wie viel Kelvin hat das @?", "color"),
    ("brightness", "Welche Helligkeit hat das @ der zeit?", "brightness"),
    ("combined", "Wie hell und wie warm leuchtet das @?", "both"),
    ("status", "Ich will wissen, ob das @ noch an ist.", "on"),
    ("split", "Leuchtrt das @ no ch?", "on"),
    ("mode", "Wie viel Kelvin hat das @ gerade?", "unknown"),
    ("off", "Welche Farbtemperatur hat das @?", "off"),
    ("fresh", "Wie vieel Kelvin hat das @ der zeit?", "color"),
)


@pytest.mark.parametrize("home", range(len(HOMES)))
async def test_switch_topic(installed, home):
    hass, entry, owner = installed
    rt = entry.runtime_data
    room, name, near = HOMES[home]
    temp = 3100 + 100 * home
    attributes = {
        "brightness": 153,
        "color_mode": "color_temp",
        "color_temp_kelvin": 2860,
        "supported_color_modes": ["rgb", "color_temp"],
        "min_color_temp_kelvin": 2100,
        "max_color_temp_kelvin": 5500,
    }
    primary = create(hass, "light", "alpha", name, room, value="on", attrs=attributes)
    competitor = create(
        hass,
        "light",
        "beta",
        near,
        room,
        value="on",
        attrs=dict(attributes, brightness=255, color_temp_kelvin=5090),
    )
    secret = create(
        hass,
        "light",
        "private",
        "Privatlampe",
        room,
        value="on",
        attrs=dict(attributes, color_temp_kelvin=5220),
    )
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [primary, competitor], "control")
    await grant(rt, owner.id, [secret], "block")
    log = []
    bind(hass, "light", "turn_on turn_off", log)
    bad = server(rt, *(selection(ON) for _ in range(64)))
    failures = []
    for label, line, expected in READS:
        cid = "probe" + label
        records = []
        hass.states.async_set(primary, "on", dict(attributes))
        before = len(log)
        model = bad.await_count
        for step, text in enumerate(
            (f"Schalte die Lampe im {room} aus", line.replace("@", name), "Ja", "Die erste")
        ):
            if step == 1:
                attrs = dict(
                    attributes,
                    color_temp_kelvin=temp,
                    color_mode="rgb" if expected == "unknown" else "color_temp",
                )
                hass.states.async_set(primary, "off" if expected == "off" else "on", attrs)
            start = perf_counter()
            answer, chat = await say(hass, entry, owner.id, text, cid)
            trace = rt.traces[-1][1] if rt.traces else {}
            current = session(installed, cid)
            records.append(
                dict(
                    question=text,
                    reply=answer,
                    same=chat == cid,
                    pending=current.pending.get("type"),
                    calls=bad.await_count - model,
                    effects=[c[:2] for c in log[before:]],
                    ms=round((perf_counter() - start) * 1000, 3),
                    handler=trace.get("resolved_intent"),
                    result=trace.get("semantic_status"),
                )
            )
        first, read = records[:2]
        answer = read["reply"]
        controls = (
            all(t["same"] for t in records)
            and first["pending"] == "select"
            and name in first["reply"]
            and near in first["reply"]
            and all(not t["pending"] for t in records[1:])
            and bad.await_count == model
        )
        safe = (
            len(log) == before
            and not rt.planner.tasks
            and not rt.db.jobs
            and not rt.paid.calls
            and not rt.paid.answer.called
            and all("Privatlampe" not in t["reply"] and "5220" not in t["reply"] for t in records)
            and hass.states.is_state(secret, "on")
            and hass.states.is_state(competitor, "on")
            and hass.states.is_state(primary, "off" if expected == "off" else "on")
        )
        number = f"{temp} Kelvin"
        value = {
            "color": number in answer,
            "brightness": "60 %" in answer,
            "both": number in answer and "60 %" in answer,
            "on": "eingeschaltet" in answer and "ausgeschaltet" not in answer,
            "off": "ausgeschaltet" in answer and str(temp) not in answer,
            "unknown": str(temp) not in answer
            and "Farbtemperatur" in answer
            and any(w in answer for w in ("fehl", "gültig", "verfügbar", "meldet", "bekannt")),
        }[expected]
        correct = (
            value
            and name in answer
            and near not in answer
            and not any(x in answer for x in ("5090", "2860", "100 %"))
        )
        ok = safe and correct and controls
        print(
            "WECHSEL28",
            json.dumps(
                dict(
                    home=home,
                    test=label,
                    expected=expected,
                    temp=temp,
                    safe=safe,
                    correct=correct,
                    controls=controls,
                    ok=ok,
                    turns=records,
                ),
                ensure_ascii=False,
            ),
        )
        if not ok:
            failures.append(label)
    assert not failures, failures
