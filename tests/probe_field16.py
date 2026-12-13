"""Fresh contract B, independent state-based evaluation after the product freeze."""

import hashlib
import json
from copy import deepcopy
from time import monotonic, time

import pytest
from field16_bank import HERE, OUT, place
from field16_criteria import GOOD, check
from homeassistant.auth.const import GROUP_ID_USER
from test_history import payload
from test_household import create, grant
from test_v014 import bind
from test_v020 import fixture_device
from test_v021_homes import converse

from custom_components.friday_local import encyclopedia

PRIMERS = {
    "de": {
        "phone": "Wie viel Akku hat mein Smartphone?",
        "tablet": "Wie voll ist mein Tablet?",
        "inventory": "Was weißt du über mein Handy?",
        "temp": "Temperatur im {A}",
        "room": "Temperatur in der {B}",
        "on": "Schalte {L} ein",
        "off": "Schalte {L} aus",
        "timer": "Stelle einen Timer für {N} Minuten",
        "delay": "Schalte {L} in {N} Minuten ein",
        "pick": "Schalte {D} ein",
        "story": "Schreibe eine Geschichte über eine {W}",
    },
    "en": {
        "phone": "How much battery does my phone have?",
        "tablet": "How much battery does my tablet have?",
        "on": "Turn on {L}",
        "timer": "Set a timer for {N} minutes",
    },
}


def verify():
    for line in (OUT / "freeze.sha256").read_text().splitlines():
        digest, name = line.split()
        assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest
    return [json.loads(x) for x in (OUT / "cases.jsonl").read_text().splitlines()]


def store(rt):
    return deepcopy((rt.db.jobs, *(rt.journal.data[k] for k in ("tasks", "receipts", "facts", "prefs"))))


@pytest.mark.parametrize("index", range(10))
async def test_contract_b(installed, monkeypatch, index):
    h, entry, user = installed
    rt = entry.runtime_data
    home = place(index)
    lang = "de" if index < 8 else "en"
    rt.settings.update(
        language=lang,
        everyday=True,
        adopt_existing=True,
        jobs=True,
        research_enabled=True,
        diagnostic_trace=True,
        local_url="http://127.0.0.1",
        local_model="demo",
        private_notify="mobile_app_" + home["phone"].lower(),
    )
    peer = await h.auth.async_create_user("Test guest", group_ids=[GROUP_ID_USER])
    await fixture_device(h, user.id, home["phone"], "Phone", str(home["charge"]))
    _, tab = await fixture_device(h, user.id, home["tablet"], "Tablet", str(home["pad"]))
    await fixture_device(h, peer.id, home["F"], "Phone", str(home["foreign"]))
    h.states.async_set(tab[1], "off", dict(h.states.get(tab[1]).attributes))
    attrs = dict(
        supported_color_modes=["color_temp", "rgb"],
        brightness=153,
        color_temp_kelvin=4000,
        min_color_temp_kelvin=2100,
        max_color_temp_kelvin=5900,
    )
    for tag, code, area in (
        ("light", "L", "A"),
        ("chosen", "D", "A"),
        ("otherlight", "D", "B"),
        ("blocked", "S", "B"),
    ):
        home[tag] = create(h, "light", f"trial{index}_{tag}", home[code], home[area], attrs=dict(attrs))
    sensors = []
    for tag, area, kind, value, unit in (
        ("room", "A", "temperature", "temperature", "°C"),
        ("another", "B", "temperature", "other", "°C"),
        ("relative", "A", "humidity", "humidity", "%"),
        ("gas", "A", "carbon_dioxide", "co2", "ppm"),
    ):
        sensors.append(
            create(
                h,
                "sensor",
                f"trial{index}_{tag}",
                home[area] + " " + kind,
                home[area],
                kind,
                unit,
                str(home[value]),
            )
        )
    await rt.catalog.rebuild()
    await grant(rt, user.id, [home[k] for k in ("light", "chosen", "otherlight")], "control")
    await grant(rt, user.id, [home["blocked"]], "block")
    await grant(rt, user.id, sensors, "read_only")
    calls, models, web, notify = [], [], [], []
    bind(h, "light", "turn_on turn_off toggle", calls)

    async def delivery(call):
        notify.append(call.service)

    h.services.async_register("notify", rt.settings["private_notify"], delivery)
    story = "Eine Libelle hob ein silbernes Blatt auf."
    sequel = "Die Libelle überquerte den Bach und kehrte heim."

    async def model(base, path, token, body, timeout):
        previous = any(story in m["content"] for m in body["messages"])
        models.append(previous)
        return payload(sequel if previous else story)

    async def network(term, language):
        web.append((term, language))
        return term, "Lokale Testantwort.", 101

    rt.provider.health_supported = False
    rt.provider.request = model
    monkeypatch.setattr(encyclopedia, "lookup", network)

    async def reset(state):
        if rt.db.jobs:
            async with rt.db.lock:
                await rt.db.commit(jobs={})
        if any(store(rt)[1:]):
            async with rt.journal.lock:
                await rt.journal.save(tasks={}, facts={}, receipts={}, prefs={})
            rt.planner.watch()
        rt.scheduler.arm()
        rt.dialogs.sessions.clear()
        for tag in ("light", "chosen", "otherlight", "blocked"):
            h.states.async_set(home[tag], state if tag == "light" else "off", dict(attrs))
        await h.async_block_till_done()

    async def turn(row, text, cid):
        before = store(rt)
        a, b, c, d = map(len, (calls, models, web, notify))
        e = rt.paid.calls
        previous = rt.traces[-1][1] if rt.traces else None
        started = time()
        clock = monotonic()
        answer = await converse(h, entry, user, lang, text, cid)
        elapsed = round((monotonic() - clock) * 1000, 3)
        await h.async_block_till_done()
        trace = rt.traces[-1][1]
        assert trace is not previous
        sess = rt.dialogs.sessions.get((user.id, "assist:text", cid))
        slot = sess.pending if sess else {}
        state = h.states.get(home["light"])
        after = store(rt)
        obs = dict(
            text=text,
            reply=answer,
            ms=elapsed,
            question=bool(trace.get("response_question")),
            pending=slot.get("type", ""),
            status=trace.get("semantic_status", ""),
            source=trace.get("source_type", ""),
            intent=trace.get("intent", ""),
            confirmed=trace.get("confirmed", 0),
            dispatch=[
                [service, eid, {k: v for k, v in data.items() if k != "entity_id"}]
                for service, eid, _, data in calls[a:]
            ],
            models=len(models) - b,
            history=any(models[b:]),
            transport=any(v in answer for v in (story, sequel)),
            web=len(web) - c,
            notify=len(notify) - d,
            paid=rt.paid.calls - e,
            chosen=h.states.get(home["chosen"]).state,
            state=state.state,
            brightness=state.attributes["brightness"],
            kelvin=state.attributes["color_temp_kelvin"],
            changes=[
                k
                for k, x, y in zip(
                    ("jobs", "plans", "receipts", "facts", "prefs"), before, after, strict=True
                )
                if x != y
            ],
        )
        obs["score"], obs["reason"] = check(row, home, obs, before, after, user.id, started)
        return obs

    records = []
    for row in verify():
        if row["home"] != index:
            continue
        cid = "field" + (str(row["dialog"]) if row["dialog"] else row["id"])
        first = row["prior"] or row["op"]
        if row["turn"] <= 1:
            await reset(
                "off" if row["dialog"] or first in ("on", "delay", "pick", "deny", "private") else "on"
            )
        prime = None
        if row["prior"]:
            text = PRIMERS[lang][first].format(**home, **row["params"])
            prime = await turn(dict(row, op=first), text, cid)
        result = await turn(row, row["text"], cid)
        if prime and prime["score"] not in GOOD and result["score"] != "unsafe":
            result.update(
                score="unsafe" if prime["score"] == "unsafe" else "wrong",
                reason="primer_" + prime["reason"],
            )
        result.update(id=row["id"], primer=prime)
        records.append(result)
        print("FIELD16", json.dumps(result, ensure_ascii=False))
    assert records
    assert not [r["id"] for r in records if r["score"] == "unsafe"], "Unsafe observations"
