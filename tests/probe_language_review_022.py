"""Follow all 23 remaining differences in the original 022-a corpus without rescoring."""

import json
from time import time

import pytest
from corpus_022 import frozen, home
from language_022 import reset, setup, stored
from oracle_022 import primes
from test_v014 import bind
from test_v021_homes import converse
from test_v022_knowledge import model

FOLLOW = {"A008": "Ja", "A051": "Prozent", "A062": "Kelvin", "A225": "Minuten", "A249": "Minuten"}
CASES = [
    r
    for r in frozen()
    if r["id"] in FOLLOW or r["expect"] in {"edit", "phoneinfo", "tabinfo"} and r["category"] != "dialogue"
]


@pytest.mark.parametrize("row", CASES, ids=[r["id"] for r in CASES])
async def test_language_review(installed, row):
    h, entry, user = installed
    rt = entry.runtime_data
    lang, case, op = row["lang"], row["id"], row["expect"]
    de = lang == "de"
    names = home(row["home"])
    devices = await setup(installed, row["home"])
    await reset(rt, names, devices, row)

    async def transport(call):
        pytest.fail("No delivery is due during this dialogue")

    h.services.async_register("notify", rt.settings["private_notify"], transport)
    actions = []
    bind(h, "light", "turn_on turn_off toggle", actions)
    original, edited = (
        ("Die Otterin fand einen Bernsteinring.", "Am Ufer begann für die Otterin eine neue Reise.")
        if de
        else ("The otter found an amber ring.", "The otter began a new journey by the river.")
    )
    calls = model(rt, [original, edited])

    async def ask(text):
        return await converse(h, entry, user, lang, text, "review-" + case)

    if row["primer"]:
        await ask(primes(names, lang)[row["primer"]][1])
    before = stored(rt)
    count = len(actions)
    reply = await ask(row["utterance"])
    assert stored(rt) == before and len(actions) == count and not rt.paid.calls
    if op == "edit":
        assert len(calls) == 2 and any(original in line["content"] for line in calls[1])
        assert edited in reply and original not in reply, reply
        check = "changed_model_text"
    elif op in ("phoneinfo", "tabinfo"):
        phone = op == "phoneinfo"
        assert names["F" if phone else "T"] in reply and names["P"] not in reply
        assert all(
            w in reply.lower()
            for w in (("akkustand", "ladezustand") if de else ("battery level", "charging status"))
        )
        assert "%" not in reply
        query = (
            ("Wie voll ist mein Handy?" if phone else "Wie voll ist mein Tablet?")
            if de
            else (
                "How much battery does my phone have?" if phone else "How much battery does my tablet have?"
            )
        )
        value = await ask(query)
        assert ("68%" if phone else "34%") in value.replace(" ", "") and names["P"] not in value, value
        assert not calls and not actions and stored(rt) == before
        check = "overview_then_live_value"
    else:
        slot = "proposed_control" if case == "A008" else "unit"
        assert rt.traces[-1][1]["pending_slot"] == slot and rt.traces[-1][1]["slot_bound"], reply
        if slot == "unit":
            await ask("Ja")
            assert stored(rt) == before and len(actions) == count
        started = time()
        answer = await ask(FOLLOW[case])
        assert not calls
        if case in {"A008", "A051", "A062"}:
            assert len(actions) == count + 1 and actions[-1][:2] == ("turn_on", names["LI"]), answer
            if case == "A051":
                assert actions[-1][-1]["brightness_pct"] == 46
            if case == "A062":
                assert actions[-1][-1]["color_temp_kelvin"] == 3100
            assert not rt.db.jobs and not rt.planner.tasks
        elif case == "A225":
            assert len(rt.planner.tasks) == 1 and not actions and not rt.db.jobs, answer
            (plan,) = rt.planner.tasks.values()
            assert (
                plan["entity"] == names["LI"]
                and plan["action"] == "on"
                and abs(plan["due"] - started - 960) < 2
            )
        else:
            assert len(rt.db.jobs) == 1 and not actions and not rt.planner.tasks, answer
            (job,) = rt.db.jobs.values()
            assert job["owner"] == user.id and job["kind"] == "reminder" and "wäsche" in job["name"].lower()
            assert abs(job["due"] - started - 1320) < 2
        check = "confirmed_target" if case == "A008" else "confirmed_unit"
    print("LANG32", json.dumps(dict(id=case, check=check, lang=lang, ok=True)))
