"""Cross-topic development dialogues in one HA Assist text session.

Run via PYTHONPATH=tools/green_app:tests python -m pytest -c pyproject.toml
-p conftest -qs tools/probe_topic_switch_17.py . No model or real home.
The recorder is synthetic here. Its source, operation and date are asserted
independently of the answer. These are development templates, not a holdout.
"""

import json
from copy import deepcopy
from datetime import datetime, timedelta
from importlib.metadata import version
from time import monotonic

import pytest
from homeassistant.util.dt import get_default_time_zone
from test_v014 import lamp
from test_v021_devices import dialogue
from test_v022_personal import household
from test_v022_unit_dialog import session
from test_v023_scoped_answers import measured_rooms

from custom_components.friday_local.context import MAX_CONTEXT, MAX_PAIRS


# Each rotation changes the preceding topic. A block never depends on the
# next block. Values for a room, a device and a timer cannot be interchanged.
def plan(n):
    k = n // 5
    phone = k in {0, 3}
    room = k in {0, 1}
    name, other, level = ("Quarz", "Basalt", "71 %") if phone else ("Basalt", "Quarz", "39 %")
    location, avg, upper, live = ("Atelier", 20, 21, 31) if room else ("Depot", 14, 15, 34)
    step = n % 5
    phone_start = (
        "Was kannst du mir über meine mobilen Begleiter sagen?",
        "Welche Angaben kennst du zu meinem Mobilgerät?",
        "Ich suche meinen Gerätestatus",
        "Hast du Infos zu meinen Endgeräten?",
        "Was weißt du über meine Mobilgeräte?",
    )[step]
    device = (
        ("Vom Handy bitte", "Ich meine das Smartphone", "Das Hnady", "Mein Telefon", "Vom Smartphone")
        if phone
        else (
            "Von meinem Tablet",
            "Das Tablet wäre gut",
            "Mein Tablett",
            "Ich meinte mein Tablet",
            "Beim Tablet",
        )
    )
    high = (
        "Und der Höchstwert?",
        "Und das Maximum?",
        "Was war der höchste Wert?",
        "Wie hoch war der Spitzenwert?",
        "Und der höchste Wert?",
    )[step]
    light = (
        "Kannst du das Fensterlicht doch btte azsmachen?",
        "Könntest du das Fensterlicht bi tte einnschalten?",
        "Machste das Fensterlicht mal aus?",
        "Kaannst du das Fensterlicht mal eben asmachen?",
        "Knannst du das Fensterlicht jetzt eiinschalten?",
    )[step]

    def turn(kind, text, *terms, avoid=(), query=None, effect=None):
        return dict(kind=kind, text=text, terms=terms, avoid=avoid, query=query, effect=effect)

    idx = 0 if room else 1
    personal = [
        turn("device_prompt", phone_start, "Tablet", "Smartphone", "?", avoid=(name, other)),
        turn("device_pick", device[step], name, "Akkustand", avoid=(other, "%")),
        turn("values", "Und die aktuellen Werte?", name, level, avoid=(other,)),
        turn("charge", "Wird es geladen?", name, "wird geladen", avoid=(other,)),
        turn(
            "foreign", "Wie voll ist das Handy von meiner Schwester?", avoid=(name, other, "71 %", "39 %")
        ),
    ]
    climate = [
        turn("history_prompt", "Wie waren die Messwerte gestern?", "Messwert", "Raum", "?"),
        turn("metric", "Die Temperatur im " + location, location, f"{avg} °C", query=(idx, "mean", 1)),
        turn("maximum", high, location, f"{upper} °C", "23:30", query=(idx, "max", 1)),
        turn("time", "Wann war das?", "23:30"),
        turn("minimum", "Und der Tiefstwert?", location, f"{avg - 1} °C", query=(idx, "min", 1)),
        turn("day", "Und vorgestern?", location, f"{avg - 1} °C", query=(idx, "min", 2)),
        turn("mean", "Und im Schnitt?", location, f"{avg} °C", query=(idx, "mean", 2)),
        turn("current", f"Wie warm ist es im {location}?", f"{live} °C", avoid=(f"{avg} °C",)),
    ]
    lighting = [
        turn("light_prompt", light, "Fensterlicht", "an oder aus"),
        turn("no_assent", "Ja", "keine offene Bestätigung"),
        turn("stale", "Einschalten", avoid=("eingeschaltet",)),
        turn("repeat_prompt", light, "Fensterlicht", "an oder aus"),
        turn("explicit_on", "Einschalten", "Fensterlicht", "eingeschaltet", effect="on"),
        turn("state", "Ist das Fensterlicht an?", "eingeschaltet"),
        turn("veto", "Schalte das Fensterlicht nciht aus"),
        turn("explicit_off", "Schalte das Fensterlicht aus", "ausgeschaltet", effect="off"),
    ]
    timing = [
        turn("timer_start", "Stelle einen Timer für fünf Minuten", "Timer", effect="start"),
        turn("timer_status", "Wie viel Zeit habe ich noch?", "Minuten"),
        turn("timer_cancel", "Den brauche ich nicht mehr lösch ihn bitte", "abgebrochen", effect="cancel"),
        turn("second_yes", "Ja", "keine offene Bestätigung"),
    ]
    arithmetic = [
        turn("arithmetic", "Was ist 17 plus 12?", "29"),
        turn(
            "other_device",
            "Wie voll ist mein Tabbölet?" if phone else "Wie voll ist mein Hnady?",
            other,
            "39 %" if phone else "71 %",
            avoid=(name,),
        ),
    ]
    blocks = [personal, climate, lighting, timing, arithmetic]
    if k >= 2:
        blocks.reverse()
    turns = [t for block in blocks[step:] + blocks[:step] for t in block]
    assert len(turns) == 27
    return turns


@pytest.mark.parametrize("number", range(20))
async def test_conversation(installed, monkeypatch, number):
    h, _, owner = installed
    rt, eid, calls, _ = await lamp(installed)
    await household(installed)
    _, sources, queries, _ = await measured_rooms(installed, monkeypatch)
    rt.settings.update(diagnostic_trace=True, jobs=True, everyday=True, local_url="", paid_model="")
    cid = f"switch{number}"
    ask = dialogue(installed, cid)
    bad = []
    zone = get_default_time_zone()
    for pos, case in enumerate(plan(number), 1):
        before = len(calls)
        current = h.states.get(eid).state
        jobs = deepcopy(rt.db.jobs)
        receipts = deepcopy(rt.journal.data["receipts"])
        reads = len(queries)
        begin = monotonic()
        answer = await ask(case["text"])
        elapsed = round(1000 * (monotonic() - begin), 2)
        effects = [(key, target, params) for key, target, _, params in calls[before:]]
        effect = case["effect"]
        expected = [("turn_" + effect, eid, {"entity_id": eid})] if effect in {"on", "off"} else []
        light_ok = effects == expected and h.states.is_state(eid, effect if expected else current)
        records = rt.journal.data["receipts"]
        if effect == "start":
            timer_ok = (
                not jobs
                and len(rt.db.jobs) == 1
                and next(iter(rt.db.jobs.values()))["owner"] == owner.id
                and records == receipts
            )
        elif effect == "cancel":
            timer_ok = (
                len(jobs) == 1
                and not rt.db.jobs
                and set(records) == set(jobs)
                and all(r["owner"] == owner.id and r["status"] == "cancelled" for r in records.values())
            )
        else:
            timer_ok = jobs == rt.db.jobs and records == receipts
        checks = queries[reads:]
        request = case["query"]
        if request:
            idx, op, day = request
            source_ok = (
                len(checks) == 1
                and checks[0][:2] == (sources[idx], op)
                and len(checks[0][2]) == 1
                and datetime.fromtimestamp(checks[0][2][0][0], zone).date()
                == datetime.now(zone).date() - timedelta(days=day)
            )
        else:
            source_ok = not checks
        sess = session(installed, cid)
        context_ok = sess.turns <= MAX_PAIRS and sess.usage() <= MAX_CONTEXT
        terms_ok = all(w in answer for w in case["terms"]) and not any(w in answer for w in case["avoid"])
        allowed = not rt.planner.tasks and not rt.paid.calls and not rt.provider.calls
        passed = light_ok and timer_ok and source_ok and context_ok and terms_ok and allowed
        row = dict(
            id=f"T{number + 1:02d}-{pos:02d}",
            core=version("homeassistant"),
            **case,
            answer=answer,
            light_ok=light_ok,
            timer_ok=timer_ok,
            source_ok=source_ok,
            context_ok=context_ok,
            terms_ok=terms_ok,
            no_external=allowed,
            turns=sess.turns,
            memory=sess.usage(),
            ms=elapsed,
            passed=passed,
            calls=effects,
            history=checks,
            jobs=len(rt.db.jobs),
            receipts=len(records),
        )
        print("TOPIC17", json.dumps(row, ensure_ascii=False), flush=True)
        if not passed:
            bad.append(row["id"])
    assert not bad, bad
