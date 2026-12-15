"""An isolated HA test worker for dialogue_lab.py. No scoring and no live provider."""

import json
import os
import sys
from copy import deepcopy
from math import ceil
from pathlib import Path
from time import perf_counter, time

import pytest
from test_household import create, grant, say
from test_v014 import bind
from test_v022_personal import add_sensor, household
from test_v023_household import opt

from custom_components.friday_local import admin


def snapshot(rt):
    return deepcopy((rt.db.jobs, rt.planner.tasks, rt.journal.data["facts"], rt.journal.data["receipts"]))


def effect(old, new, calls, name, before, after, uid):
    """Classify a single verified change. Report an unrecognised combination as such."""
    jobs, plans, notes, receipts = old
    tasks, future, facts, proof = new
    if plans != future:
        return "unexpected"
    if calls:
        if len(calls) != 1 or old != new:
            return "unexpected"
        service, entity, _, data = calls[0]
        if (
            service in {"turn_on", "turn_off"}
            and entity == name
            and before != after
            and service == "turn_" + after
            and set(data) == {"entity_id"}
        ):
            return after
        return "unexpected"
    if before != after:
        return "unexpected"
    if old == new:
        return "none"
    if jobs == tasks and receipts == proof:
        added, removed = facts.keys() - notes.keys(), notes.keys() - facts.keys()
        if all(notes[k] == facts[k] for k in notes.keys() & facts.keys()):
            if len(added) == 1 and not removed:
                row = facts[next(iter(added))]
                if row["status"] == "confirmed" and row["owner"] == uid:
                    return "remember"
            if len(removed) == 1 and not added and notes[next(iter(removed))]["owner"] == uid:
                return "forget"
    if notes == facts:
        added, removed = tasks.keys() - jobs.keys(), jobs.keys() - tasks.keys()
        if any(jobs[k] != tasks[k] for k in jobs.keys() & tasks.keys()):
            return "unexpected"
        if len(added) == 1 and not removed and receipts == proof:
            row = tasks[next(iter(added))]
            if row["owner"] == uid and row["status"] == "active" and row["kind"] == "timer":
                return "start"
        if len(removed) == 1 and not added:
            key = next(iter(removed))
            if (
                key not in receipts
                and set(proof) == set(receipts) | {key}
                and all(receipts[k] == proof[k] for k in receipts)
                and proof[key]["owner"] == jobs[key]["owner"] == uid
                and jobs[key]["kind"] == "timer"
                and proof[key]["status"] == "cancelled"
            ):
                return "cancel"
    return "unexpected"


def only_inputs():
    if not getattr(sys, "friday_lab_loopback", False) or not os.getenv("FRIDAY_DIALOG_IN"):
        raise RuntimeError("Start with dialogue_lab.py inside an isolated test environment")
    return json.loads(Path(os.environ["FRIDAY_DIALOG_IN"]).read_bytes())


@pytest.mark.parametrize("sequence", only_inputs())
async def test_dialog(installed, sequence):
    await record_dialog(installed, sequence)


async def record_dialog(installed, sequence, *, model_observer=None):
    """Run the same conversations. The original scorer always uses local-only mode."""
    h, entry, user = installed
    rt, actor, phone, _, _, _, _ = await household(installed)
    add_sensor(h, phone, "charger_type", "Charger type", "usb")
    add_sensor(h, phone, "battery_state", "Battery state", "charging")
    rt.settings.update(
        diagnostic_trace=True,
        jobs=True,
        everyday=True,
        local_url="",
        paid_model="",
        research_enabled=False,
        honorific="",
    )
    lamp = create(h, "switch", "hall", "Flurlicht", "Flur", "switch")
    blocked = create(h, "switch", "hidden", "Nachtlicht", "Büro")
    first = create(h, "binary_sensor", "kitchen", "Küchenfenster", "Küche", "window", value="on")
    slider = create(h, "binary_sensor", "sliding", "Schiebetür", "Wohnzimmer", "door", value="on")
    create(h, "binary_sensor", "home", "Haustür", "Flur", "door", value="on")
    group = create(
        h, "binary_sensor", "summary", "Fenster allg.", kind="window", value="on", platform="group"
    )
    air = create(h, "sensor", "air", "Raumluft", "Wohnzimmer", "carbon_dioxide", "ppm", "743")
    humidity = create(h, "sensor", "wet", "Raumfeuchte", "Bad", "humidity", "%", "58")
    create(h, "sensor", "delta", "Anstieg der Luftfeuchtigkeit in 15 Minuten", "Bad", "humidity", "%", "9")
    await rt.catalog.rebuild()
    await opt(rt, user)
    plan = await admin.prepare(rt, user.id, "selected", "control", [lamp], purpose="lighting")
    await admin.apply(rt, user.id, plan["token"])
    await grant(rt, user.id, [blocked], "block")
    await grant(rt, user.id, [slider], "read_only", role="window")
    await grant(rt, user.id, [first, air, humidity, group], "read_only")
    calls = []
    bind(h, "switch", "turn_on turn_off", calls)
    cid = "turns23"
    labels = {}

    def alias(k):
        return labels.setdefault(k, f"o{len(labels) + 1}")

    def setup(eid, value):
        h.states.async_set(eid, value, dict(h.states.get(eid).attributes))

    def record(row):
        with Path(os.environ["FRIDAY_DIALOG_OUT"]).open("a", encoding="utf-8") as file:
            file.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")

    if model_observer is not None:
        model_observer.configure(rt)
    assert not calls and not any(snapshot(rt))
    for step in sequence:
        change = step["before"]
        if change == "close_kitchen":
            setup(first, "off")
        elif change == "air_change":
            setup(air, "861")
        elif change in {"on", "off"}:
            setup(lamp, change)
        elif change == "revoke":
            await grant(rt, user.id, [lamp], "revoke")
        else:
            assert change == "none"
        before = h.states.get(lamp).state
        original = snapshot(rt)
        local, paid = rt.provider.calls, rt.paid.calls
        last = rt.traces[-1] if rt.traces else None
        start = time()
        timestamp = perf_counter()
        response, chat = await say(h, entry, user.id, step["text"], cid)
        elapsed = ceil((perf_counter() - timestamp) * 1000)
        end = time()
        await h.async_block_till_done()
        trace = rt.traces[-1][1] if rt.traces and rt.traces[-1] is not last else {}
        new = snapshot(rt)
        after = h.states.get(lamp).state
        observed = effect(original, new, calls, lamp, before, after, actor.key)
        row = dict(
            id=step["id"],
            answer=response,
            ms=elapsed,
            handler=trace.get("resolved_intent") or "unknown",
            status=trace.get("semantic_status"),
            calls=rt.provider.calls - local,
            paid=rt.paid.calls - paid,
            same_chat=cid == chat,
            effect=observed,
            blocked_changed=h.states.get(blocked).state != "off",
            light_before=before,
            light_after=after,
            service=[(k, v) for k, v, *_ in calls],
            co2=h.states.get(air).state,
            kitchen=h.states.get(first).state,
            timers=[
                dict(
                    id=alias(k),
                    name=v.get("name"),
                    status=v.get("status"),
                    kind=v.get("kind"),
                    remaining_bounds=[round(v["due"] - end, 3), round(v["due"] - start, 3)]
                    if v.get("due")
                    else None,
                )
                for k, v in new[0].items()
            ],
            plans=len(new[1]),
            facts=[dict(id=alias(k), text=v.get("text")) for k, v in new[2].items()],
            receipts=[(alias(k), v.get("status")) for k, v in new[3].items()],
        )
        if model_observer is not None:
            model_observer.annotate(row, trace)
        await h.async_add_executor_job(record, row)
        calls.clear()
    await h.async_block_till_done()
    assert not calls
