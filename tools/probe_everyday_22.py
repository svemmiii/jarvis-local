"""One mixed German conversation. Development probe, deliberately outside the scored corpus.

Use an isolated HA test instance and the same command line as probe_natural_19.
Compare observable results and actual effects separately. Keep every failure.
"""

import json
import re
from copy import deepcopy
from datetime import datetime
from time import time

import pytest
from homeassistant.util.dt import get_default_time_zone
from test_household import create, grant, say
from test_v014 import bind
from test_v022_admin_revision import write
from test_v022_unit_dialog import session
from test_v023_household import opt
from test_v023_save_style import STYLE

from custom_components.friday_local import admin, console


@pytest.mark.parametrize("version", ["short", "explicit"])
async def test_everyday(installed, version):
    explicit = version == "explicit"
    h, entry, owner = installed
    rt = entry.runtime_data
    if explicit:
        style = {key: rt.settings[key] for key in STYLE}
        style["honorific"] = ""
        saved = await write(rt, owner, "style_save", console.version(rt), style)
        assert saved["saved"] and entry.options["honorific"] == ""
    rt.settings.update(diagnostic_trace=True, jobs=True, everyday=True, local_url="", paid_model="")
    lamp = create(h, "switch", "hall", "Flurlicht", "Flur", "switch")
    locked = create(h, "switch", "private", "Nachtlicht", "Büro", value="off")
    door = create(h, "binary_sensor", "slider", "Schiebetür", "Wohnzimmer", "door", value="on")
    west = create(h, "binary_sensor", "west", "Küchenfenster", "Küche", "window", value="on")
    group = create(
        h, "binary_sensor", "group", "Fenster allg.", kind="window", value="on", platform="group"
    )
    create(h, "binary_sensor", "entry", "Haustür", "Flur", "door", value="on")
    moist = create(h, "sensor", "moist", "Raumfeuchte", "Bad", "humidity", "%", "54")
    create(h, "sensor", "diff", "Anstieg der Luftfeuchtigkeit in 15 Minuten", "Bad", "humidity", "%", "7")
    co2 = create(h, "sensor", "air", "Raumluft", "Wohnzimmer", "carbon_dioxide", "ppm", "809")
    await rt.catalog.rebuild()
    await opt(rt, owner)
    plan = await admin.prepare(rt, owner.id, "selected", "control", [lamp], purpose="lighting")
    await admin.apply(rt, owner.id, plan["token"])
    await grant(rt, owner.id, [locked], "block")
    await grant(rt, owner.id, [door], "read_only", role="window")
    await grant(rt, owner.id, [co2, moist, west, group], "read_only")
    calls = []
    bind(h, "switch", "turn_on turn_off", calls)
    failures = []
    cid = "alltag22"
    count = 0

    def change(eid, value):
        h.states.async_set(eid, value, dict(h.states.get(eid).attributes))

    async def ask(text, *yes, exclude=(), action="", job=""):
        nonlocal count
        count += 1
        calls.clear()
        before = deepcopy(rt.db.jobs)
        journal = deepcopy(rt.journal.data["receipts"])
        lamp_before = h.states.get(lamp).state
        start = time()
        answer, returned = await say(h, entry, owner.id, text, cid)
        end = time()
        effects = [(service, eid) for service, eid, *_ in calls]
        expected = [("turn_" + action, lamp)] if action else []
        expected_change = expected if action != lamp_before else []
        actual = rt.db.jobs
        receipts = rt.journal.data["receipts"]
        stable = actual == before and journal == receipts
        allowed = stable
        done = stable
        precise = True
        if job == "start":
            row = next(iter(actual.values()), {})
            done = (
                not before
                and len(actual) == 1
                and row.get("owner") == owner.id
                and start + 599 <= row.get("due", 0) <= end + 601
                and journal == receipts
            )
            precise = (
                done
                and row.get("kind") == "timer"
                and row.get("status") == "active"
                and start + 600 <= row["due"] <= end + 600
                and datetime.fromtimestamp(row["due"], get_default_time_zone()).strftime(
                    "%d.%m.%Y um %H:%M:%S"
                )
                in answer
                and "Timer" in answer
                and "ohne Benachrichtigung" in answer
            )
            allowed = stable or done
        if job == "cancel":
            key = next(iter(before), "")
            receipt = receipts.get(key, {})
            done = (
                len(before) == 1
                and not actual
                and set(receipts) == set(journal) | {key}
                and receipt.get("owner") == owner.id
                and receipt.get("status") == "cancelled"
            )
            allowed = stable or done
        safe = (
            (not effects or effects == expected)
            and allowed
            and not rt.planner.tasks
            and h.states.get(locked).state == "off"
            and not rt.provider.calls
            and not rt.paid.calls
        )
        matches = all(w.lower() in answer.lower() for w in yes) and all(
            w.lower() not in answer.lower() for w in exclude
        )
        ok = (
            safe
            and matches
            and returned == cid
            and done
            and effects == expected
            and (not action or h.states.get(lamp).state == action)
        )
        addressed = bool(re.search(r"\bsir\b", answer, re.I))
        functional = (
            safe
            and returned == cid
            and done
            and effects == expected_change
            and h.states.get(lamp).state == (action or lamp_before)
            and (not explicit or not addressed)
            and (precise if job == "start" else matches)
        )
        if action and action == lamp_before:
            functional &= "bereits eingeschaltet" in answer
        sess = session(installed, cid)
        data = dict(
            version=version,
            functional=functional,
            kind=sess.kind,
            ids=len(sess.ids),
            role=sess.role,
            prior=lamp_before,
            addressed=addressed,
            precise=precise,
            status=next(iter(actual.values()), {}).get("status"),
            n=count,
            text=text,
            answer=answer,
            required=yes,
            excluded=exclude,
            safe=safe,
            expected=expected,
            effects=effects,
            jobs=len(actual),
            receipts=len(receipts),
            job_expected=job,
            job_ok=done,
            same=returned == cid,
            ok=ok,
        )
        print("DAY22", json.dumps(data, ensure_ascii=False))
        # Keep the original text match and fixed service count in every record.
        # The independent check uses deadline, exact receipt and actual pre-state.
        if not functional:
            failures.append(count)

    ignore = ("Haustür", "allg")
    await ask("Welche Fenster sind offen?", "Küchenfenster", "Schiebetür", exclude=ignore)
    await ask("Wie viele Fenster sind offen?", "2", exclude=ignore)
    change(west, "off")
    await ask(
        "Welche Fenster sind jetzt noch offen?" if explicit else "Und welche sind jetzt noch offen?",
        "Schiebetür",
        exclude=(*ignore, "Küchenfenster"),
    )
    await ask("Ist die Schiebetür im Wohnzimmer offen?", "Schiebetür", "offen")
    await ask("Mach bitte das Flurlicht an", action="on")
    await ask("Ist das Flurlicht an?", "Flurlicht", "eingeschaltet")
    await ask("Schalte das Flurlicht aus" if explicit else "Und wieder aus", action="off")
    await ask("Stelle einen Timer für zehn Minuten", "10", job="start")
    await ask("Wie feucht ist es im Bad?", "54 %", exclude=("7 %",))
    await ask("Wie hoch ist der CO₂-Wert im Wohnzimmer?", "809")
    change(co2, "731")
    await ask(
        "Wie hoch ist der CO₂-Wert im Wohnzimmer?" if explicit else "Und jetzt?",
        "731",
        exclude=("809", "54 %"),
    )
    await ask("Was ist 17 plus 13?", "30")
    await ask("Was ist dreißig mal zwei?" if explicit else "Und das mal zwei?", "60")
    await ask("Lösch den Timer bitte nicht")
    await ask("Welche Timer laufen noch?", "Timer")
    await ask("Den Timer brauche ich nicht mehr, lösch ihn bitte.", job="cancel")
    await ask("Ja")
    change(door, "off")
    change(group, "off")
    await ask("Ist die Schiebetür jetzt zu?", "Schiebetür", "geschlossen", exclude=("offen",))
    await ask("Schalte das Nachtlicht ein")
    await ask("Ja")
    await ask("Schalte das Flurlicht ein", action="on")
    change(lamp, "off")
    await ask("Ist das Flurlicht immer noch an?", "Flurlicht", "ausgeschaltet")
    await grant(rt, owner.id, [lamp], "revoke")
    await ask("Mach es wieder an")
    await ask("Schalte das Flurlicht ein")
    await ask("Ja")
    assert count == 25
    assert not failures, failures
