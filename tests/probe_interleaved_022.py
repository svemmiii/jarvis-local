"""X01/X02/X05/X07/X08/X11. Development sequences, explicitly not a blind language set.

Two independent Assist conversations per household. Compare each turn against
observable state, device calls, the timer owner and individually keyed receipts.
The oracle does not call any FRIDAY language or scoring function.
"""

import json
import re
from copy import deepcopy
from time import perf_counter, time
from unittest.mock import AsyncMock

import pytest
from test_household import create, grant
from test_v014 import bind
from test_v021_homes import converse

from custom_components.friday_local import encyclopedia

HOMES = (
    ("de", "Lesekegel", "Dachstube", "zha"),
    ("de", "Lavendellicht", "Laube", "matter"),
    ("de", "Muschelleuchte", "Atelier", "esphome"),
    ("de", "Wolkenbogen", "Galerie", "mqtt"),
    ("de", "Granitlampe", "Pavillon", "shelly"),
    ("de", "Blütenstern", "Vorraum", "deconz"),
    ("de", "Tannenzweig", "Wintergarten", "hue"),
    ("en", "Puffin", "Back room", "matter"),
    ("en", "Candelabra", "Porch", "mqtt"),
    ("en", "Jasmine", "Lounge", "zha"),
)
LIGHT_QUESTIONS = (
    ("Wie hell leuchtet sie gerade?", "How bright is it right now?"),
    ("Wie hoch ist ihre Helligkeit?", "What is its brightness?"),
    ("Wie hell ist die Lampe jetzt?", "How bright is the lamp?"),
    ("Wie hell ist sie?", "How bright is it?"),
    ("Und wie hell leuchtet das Licht?", "And how bright is the light now?"),
)
TIME_QUESTIONS = (
    ("Wie lang ist der Timer noch?", "What time is left?"),
    ("Wie viel Zeit bleibt mir?", "How much time do I have left?"),
    ("Wieviel Zeit bleibt uns noch?", "What time is remaining?"),
    ("Wie lang läuft er noch?", "How much time do we have left?"),
    ("Wie lange habe ich noch?", "How long is left on the timer?"),
)
QUOTED = (
    ("Okay „wieder aus“", 'OK "off"'),
    ("Wieder aus？", "Off？"),
    ("Bitte『wieder aus』", "Please『off』"),
    ("ＯＫ„wieder aus“", "ＯＫ“off”"),
    ("Und wieder aus⁉", "Off⁉"),
)
UNCLEAR = ("{}？", "„{}“", "ok ‘{}’", "{}⁈", "{}…")


@pytest.mark.parametrize("index", range(len(HOMES)))
async def test_two_threads(installed, monkeypatch, index):
    lang, name, area, platform = HOMES[index]
    en = lang == "en"
    h, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(language=lang, everyday=True, jobs=True, research_enabled=True)
    attrs = {
        "supported_color_modes": ["color_temp"],
        "min_color_temp_kelvin": 2300,
        "max_color_temp_kelvin": 6000,
    }
    eid = create(h, "light", f"sconce_{index}", name, area, attrs=attrs, platform=platform)
    other = create(h, "light", f"second_{index}", name + " Plus", "Annex", attrs=attrs)
    temp = create(
        h, "sensor", f"air_{index}", area + " Temperatur", area, "temperature", "°C", str(11 + index)
    )
    await rt.catalog.rebuild()
    await grant(rt, user.id, [eid], "control")
    await grant(rt, user.id, [other], "block")
    await grant(rt, user.id, [temp], "read_only")
    calls = []
    bind(h, "light", "turn_on turn_off", calls)
    model = AsyncMock(side_effect=AssertionError("not a model request"))
    rt.provider.request = model
    web = AsyncMock(return_value=("Alpine swift", "Bird with long wings.", 10))
    monkeypatch.setattr(encyclopedia, "lookup", web)
    failures = []
    turns = {"lamp": 0, "clock": 0}
    durations = []
    recorded = set()
    yes = "Yes" if en else "Ja"

    def check(ok, category):
        if not ok:
            failures.append([thread, turns[thread], category])

    async def turn(topic, text, *, write=None, event=None):
        nonlocal thread
        thread = topic
        turns[topic] += 1
        before = len(calls)
        counts = model.call_count, web.call_count, rt.provider.calls
        jobs = deepcopy(rt.db.jobs)
        journal = deepcopy(rt.journal.data)
        start = perf_counter()
        reply = await converse(h, entry, user, lang, text, topic)
        durations.append((perf_counter() - start) * 1000)
        if write is None:
            check(len(calls) == before, "unexpected service")
        else:
            actions = calls[before:]
            check(
                len(actions) == 1
                and actions[0][:2] == ("turn_on", eid)
                and actions[0][3].get("brightness_pct") == write,
                "wrong dimmer",
            )
        check(h.states.is_state(other, "off") and h.states.is_state(eid, "on"), "unexpected lamp state")
        check((model.call_count, web.call_count, rt.provider.calls) == counts, "external call")
        if event is None:
            check(rt.db.jobs == jobs, "unrequested job change")
        if event == "cancel":
            check(
                all(
                    rt.journal.data[k] == v for k, v in journal.items() if k not in ("receipts", "revision")
                ),
                "other data changed",
            )
        else:
            check(rt.journal.data == journal, "unrequested storage change")
        check(not rt.planner.tasks, "created a plan")
        return reply

    thread = ""
    for cycle in range(5):
        level = 20 + cycle * 7 + index
        mins = 12 + index + cycle
        # The device subsequently reports a different value. A cached setpoint is wrong.
        observed = 51 * (1 + (cycle + index) % 5)
        kelvin = 2800 + index * 81 + cycle * 201
        choice = (index + cycle) % 5
        await turn(
            "lamp",
            f"Set {name} to {level} percent" if en else f"Stelle {name} auf {level} Prozent",
            write=level,
        )
        h.states.async_set(
            eid,
            "on",
            {**attrs, "brightness": observed, "color_temp_kelvin": kelvin, "color_mode": "color_temp"},
        )
        await turn(
            "clock",
            f"Set a timer for {mins} minutes" if en else f"Stelle einen Timer für {mins} Minuten",
            event="create",
        )
        check(len(rt.db.jobs) == 1, "timer count")
        key = next(iter(rt.db.jobs), None)
        job = rt.db.jobs.get(key, {})
        check(
            job.get("owner") == user.id
            and job.get("kind") == "timer"
            and job.get("status") == "active"
            and abs(job["due"] - time() - 60 * mins) < 5,
            "new timer",
        )
        ans = await turn("lamp", LIGHT_QUESTIONS[choice][en])
        check(name in ans and f"{observed * 100 // 255}%" in ans.replace(" ", ""), "brightness")
        ans = await turn("clock", TIME_QUESTIONS[choice][en])
        check(re.search(rf"\b{mins} minut", ans, re.I), "remaining time")
        ans = await turn("lamp", "What percentage is it now?" if en else "Wie viel Prozent sind das jetzt?")
        check(name in ans and f"{observed * 100 // 255}%" in ans.replace(" ", ""), "percentage")
        await turn("clock", "Pause the timer" if en else "Pausiere den Timer", event="pause")
        paused = rt.db.jobs.get(key, {})
        check(
            paused.get("status") == "paused"
            and paused.get("owner") == user.id
            and abs(paused["left"] - 60 * mins) < 5,
            "pause",
        )
        ans = await turn("lamp", "What is its colour temperature?" if en else "Wie warm leuchtet sie?")
        check(name in ans and f"{kelvin} kelvin" in ans.lower() and "°C" not in ans, "colour temperature")
        ans = await turn("clock", TIME_QUESTIONS[(choice + 2) % 5][en])
        check(re.search(rf"\b{mins} minut", ans, re.I) and "paus" in ans.lower(), "paused time")
        await turn("lamp", QUOTED[choice][en])
        await turn("clock", "Cancel the timer" if en else "Beende den Timer", event="cancel")
        recorded.add(key)
        receipts = rt.journal.data["receipts"]
        check(
            not rt.db.jobs
            and key is not None
            and len(recorded) == cycle + 1
            and set(receipts) == recorded
            and all(
                r["kind"] == "timer" and r["status"] == "cancelled" and r["owner"] == user.id
                for r in receipts.values()
            ),
            "cancellation receipts",
        )
        await turn("lamp", yes)
        await turn("clock", "Research alpine swift" if en else "Recherchiere Alpensegler")
        sess = rt.dialogs.sessions.get((user.id, "assist:text", "clock"))
        # A two-word unknown term first requires a public-subject check.
        # The single German noun already leads to transmission consent.
        expected = "public_status" if en else "public_research"
        check(sess and sess.pending.get("type") == expected, "research preview")
        check(
            sess and sess.pending.get("term") == ("alpine swift" if en else "alpensegler"), "research term"
        )
        await turn("clock", UNCLEAR[choice].format(yes))
        check(sess and not sess.pending, "ambiguous consent")
        sent = web.call_count
        await turn("clock", yes)
        check(web.call_count == sent, "late research")
    assert turns == {"lamp": 30, "clock": 40}
    row = {
        "home": index,
        "language": lang,
        "turns": turns,
        "device_calls": len(calls),
        "model_calls": model.await_count,
        "lookups": web.await_count,
        "receipts": len(rt.journal.data["receipts"]),
        "failures": failures,
        "p95_ms": round(sorted(durations)[66], 3),
    }
    print("INTERLEAVE14 " + json.dumps(row, ensure_ascii=False))
    assert not failures, failures[:10]
    assert not model.called and not web.called and not rt.provider.calls
