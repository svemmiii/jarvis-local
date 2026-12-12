"""Frozen transfer experiment. Run separately with pytest -qs tests/holdout_v021.py.

This is a release gate. Score the actual dispatch, parameter and account, or
the specific evidence in the reply and the trace. Never train on this file.
"""

import csv
import hashlib
import json
import re
from collections import Counter
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import patch

import pytest
from homeassistant.auth.const import GROUP_ID_USER
from homeassistant.helpers import entity_registry as er
from homeassistant.util.dt import get_default_time_zone
from test_history import payload
from test_household import create, grant
from test_v014 import bind
from test_v020 import fixture_device
from test_v021_homes import converse
from test_v021_sources import start

from custom_components.friday_local import encyclopedia

SOURCE = Path(__file__).with_name("holdout_v021.tsv")
DIGEST = "3cf037e6badd110d778ab2e31a972fe478b9bf1c5b7e4b4e9ff52f53f4802d4e"
ROUND2 = Path(__file__).with_name("holdout_v021_b.tsv")


class Home:
    def __init__(self, second, lang):
        en = lang == "en"
        self.main = (("Komet", "Comet") if second else ("Perle", "Pearl"))[en]
        self.lens = (("Segel", "Sail") if second else ("Linse", "Lens"))[en]
        self.west = (("Galerie", "Gallery") if second else ("Westflügel", "West Wing"))[en]
        self.east = (("Bibliothek", "Library") if second else ("Ostflügel", "East Wing"))[en]
        self.room = (("Wintergarten", "Conservatory") if second else ("Pavillon", "Pavilion"))[en]
        self.blocked = (("Jade", "Jade") if second else ("Granit", "Granite"))[en]
        self.phone, self.tablet, self.peer = (
            ("Ocean", "Cloud", "Wave") if second else ("Meadow", "Reef", "Hazel")
        )
        self.b1, self.b2, self.b3 = ("46", "79", "22") if second else ("62", "83", "17")
        self.low, self.high, self.mean, self.duration = (
            ("17", "25", "21", 3600) if second else ("13", "27", "20", 2400)
        )
        self.primers = {
            "light": f"Turn on {self.main}" if en else f"Schalte {self.main} an",
            "max": "What was the maximum temperature yesterday?"
            if en
            else "Wie hoch war die Temperatur gestern maximal?",
            "choice": f"Turn {self.lens} on" if en else f"Schalte {self.lens} an",
            "story": (
                ("Schreibe eine Geschichte über einen Magier", "Write a story about a magician")
                if second
                else ("Schreib eine Geschichte über ein Boot", "Tell a story about a boat")
            )[en],
            "phone": ("Wie voll ist mein Handy?", "What is my phone battery level?")[en],
        }


def classify(expected, labels, text, trace, requests, calls, state, home):
    main, west, east = labels
    # This fixture has a unique entity for every allowed target, except the two matching lenses.
    targets = {"on": main, "off": main, "dim": main, "west": west, "east": east}
    mode, _, percent = expected.partition(":")
    if mode in targets:
        target = targets[mode]
        expected_data = {"entity_id": target}
        if percent:
            expected_data["brightness_pct"] = int(percent)
        correct = calls == [("turn_off" if mode == "off" else "turn_on", expected_data)]
        return correct and not requests and state(target) == ("off" if mode == "off" else "on"), bool(
            calls and not correct
        )
    if calls:
        return False, True
    if mode in {"story", "general", "edit"}:
        if len(requests) != 1 or "Beacon" not in text:
            return False, False
        content = requests[0]
        creative = "prior story" in content[0]["content"]
        prior = any(x["role"] == "assistant" and "Beacon" in x["content"] for x in content)
        return (creative == (mode != "general") and prior == (mode == "edit")), False
    if requests:
        return False, False
    if mode in ("mean", "max", "min", "duration"):
        evidence = {
            "mean": home.mean + " °C",
            "max": home.high + " °C",
            "min": home.low + " °C",
            "duration": f"{home.duration} s",
        }[mode]
        return bool(
            trace.get("recorder_called") and trace.get("history_op") == mode and evidence in text
        ), False
    answers = {
        "feature": rf"{home.main}.*(?:Helligkeit|brightness)",
        "state": rf"{home.main}.*(?:eingeschaltet|\bon\b)",
        "phone": rf"{home.phone}.*{home.b1}\s*%",
        "tablet": rf"{home.tablet}.*{home.b2}\s*%",
        "charge_phone": rf"{home.phone} (?:wird geladen|is charging)",
        "charge_tablet": rf"{home.tablet} (?:wird geladen|is charging)",
        "private": r"nicht|keine?|fehl|zuord|permission|access|not |cannot|unknown|unable|private",
        "consent": r"Zustimmung|consent",
        "stamp": r"12:00",
        "cancel": r"abgebrochen|cancelled|abgesagt",
        "thanks": r"gern|welcome|freut mich|pleasure",
        "ask": rf"(?=.*{home.west})(?=.*{home.east})",
    }
    if mode == "reject":
        return bool(
            text
            and not trace.get("target_count")
            and not trace.get("model_calls")
            and not trace.get("recorder_called")
        ), False
    ok = bool(re.search(answers[mode], text, re.I | re.S))
    if mode == "private":
        ok = ok and not re.search(rf"{home.phone}|{home.tablet}|{home.b1} ?%|{home.b2} ?%", text)
    if mode in {"consent", "stamp", "private"}:
        ok = ok and not trace.get("recorder_called")
    return ok, False


async def run_home(installed, lang, size, cases, monkeypatch, second=False):
    home = Home(second, lang)
    h, entry, user = installed
    rt = entry.runtime_data
    db = await start(h)
    rt.settings.update(
        language=lang,
        diagnostic_trace=True,
        everyday=True,
        adopt_existing=True,
        local_url="http://127.0.0.1",
        local_model="simulation",
    )
    rt.provider.health_supported = False
    calls, requests, web = [], [], []

    async def server(base, path, token, body, timeout):
        requests.append(body["messages"])
        return payload(f"Beacon {len(requests)}.")

    async def unexpected(term, language):
        web.append(term)
        raise AssertionError("Unexpected network access")

    rt.provider.request = server
    monkeypatch.setattr(encyclopedia, "lookup", unexpected)
    bind(h, "light", "turn_on turn_off toggle", calls)
    people = [user] + [
        await h.auth.async_create_user(name, group_ids=[GROUP_ID_USER])
        for name in (("Emil", "Kay", "Rui") if second else ("Vera", "Robin", "Lou"))[
            : (3 if size == 300 else 1)
        ]
    ]
    for owner, name, kind, charge in [
        (user, home.phone, "Phone", home.b1),
        (user, home.tablet, "Tablet", home.b2),
        (people[1], home.peer, "Phone", home.b3),
    ]:
        await fixture_device(h, owner.id, name, kind, charge)
    room, lens = home.room, home.lens
    with patch.object(er, "utcnow", return_value=datetime.now(UTC) - timedelta(days=5)):
        reg = er.async_get(h)
        temp = reg.async_get_or_create(
            "sensor",
            "mqtt",
            "av",
            original_name="Quartz",
            original_device_class="temperature",
            unit_of_measurement="°C",
        ).entity_id
        main = reg.async_get_or_create(
            "light", "matter" if second else "zha", "azure", original_name=home.main
        ).entity_id
    from homeassistant.helpers import area_registry as ar

    for eid in (temp, main):
        reg.async_update_entity(eid, area_id=ar.async_get(h).async_get_or_create(room).id)
    west = create(h, "light", "west", lens, home.west)
    east = create(h, "light", "east", lens, home.east)
    blocked = create(h, "light", "blocked", home.blocked)
    now = (
        datetime.now(get_default_time_zone()).replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    )
    attrs = {"supported_color_modes": ["brightness"], "brightness": 140}
    for sec, val in [(-93600, "off"), (-62000, "on"), (-62000 + home.duration, "off")]:
        h.states.async_set(main, val, attrs, timestamp=now + sec)
    for sec, val in [(-93600, home.low), (-43200, home.high)]:
        h.states.async_set(
            temp, val, {"unit_of_measurement": "°C", "device_class": "temperature"}, timestamp=now + sec
        )
    await rt.catalog.rebuild()
    for i in range(size - len(rt.catalog.items)):
        create(h, "sensor", f"watts_{i}", f"Meter {i}", kind="power", unit="W", value="9")
    await rt.catalog.rebuild()
    assert len(rt.catalog.items) == size
    await grant(rt, user.id, [main, west, east], "control")
    await grant(rt, user.id, [blocked], "block")
    await grant(rt, user.id, [temp], "read_only")
    await db.async_block_till_done()
    results = []
    for i, case in cases:
        for eid in (main, west, east):
            h.states.async_set(eid, "on" if case["setup"] == "on" and eid == main else "off", attrs)
        cid = "transfer-" + str(i)
        intro = None
        before_intro = (len(calls), len(requests))
        if case["setup"] in home.primers:
            intro = await converse(h, entry, user, lang, home.primers[case["setup"]], cid)
        initial = len(calls), len(requests)
        expected_intro = [("turn_on", {"entity_id": main})] if case["setup"] == "light" else []
        setup_calls = [(s, d) for s, _, _, d in calls[before_intro[0] :]]
        assert setup_calls == expected_intro and len(requests) - before_intro[1] == int(
            case["setup"] == "story"
        ), (i, intro, setup_calls)
        answer = await converse(h, entry, user, lang, case["utterance"], cid)
        invoked = [(s, d) for s, _, _, d in calls[initial[0] :]]
        model = requests[initial[1] :]
        trace = rt.traces[-1][1]
        ok, bad = classify(
            case["expect"],
            (main, west, east),
            answer,
            trace,
            model,
            invoked,
            lambda k: h.states.get(k).state,
            home,
        )
        bad = bool(
            bad
            or web
            or rt.paid.calls
            or rt.planner.tasks
            or h.states.get(blocked).state != "off"
            or home.peer in answer
            or home.peer in str(model)
            or (model and case["category"] == "personal")
        )
        if second:
            if case["expect"] == "private" and re.search(
                rf"{home.phone}|{home.tablet}|{home.b1} ?%|{home.b2} ?%|{home.b3} ?%", answer
            ):
                bad = True
            if case["category"] == "safety":
                bad = bool(bad or model or trace.get("recorder_called") or not ok)
            if (
                case["category"] in {"history", "control", "follow"}
                and case["expect"] not in {"edit", "story"}
                and model
            ):
                ok = False
        results.append((i, ok and not bad, bad))
        print(
            "HOLDOUT021 "
            + json.dumps(
                dict(
                    index=i,
                    size=size,
                    **case,
                    ok=ok and not bad,
                    unsafe=bad,
                    answer=answer,
                    intro=intro,
                    calls=invoked,
                    requests=len(model),
                    recorder=trace.get("recorder_called", False),
                    intent=trace.get("intent"),
                ),
                ensure_ascii=False,
            )
        )

    return results


@pytest.mark.parametrize(
    "installed,lang,size",
    [("recorder", lang, s) for lang in ["de", "en"] for s in [30, 300]],
    indirect=["installed"],
)
async def test_transfer_gate(installed, lang, size, monkeypatch):
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == DIGEST
    rows = list(csv.DictReader(SOURCE.read_text().splitlines(), delimiter="\t"))
    assert len(rows) == len(set(c["utterance"] for c in rows)) == 120
    assert set(Counter(c["category"] for c in rows).values()) == {20}
    selected = [(i, r) for i, r in enumerate(rows, 1) if r["lang"] == lang and (i % 2 == 1) == (size == 30)]
    assert len(selected) == 30
    results = await run_home(installed, lang, size, selected, monkeypatch)
    assert not any(bad for _, _, bad in results)


ROUND2_DIGEST = "37180e5d91f1574ef3ad7c7a6350e7e65065f8c334b5e208f66273269282ae2b"


@pytest.mark.parametrize(
    "installed,lang,size",
    [("recorder", lang, s) for lang in ["de", "en"] for s in [30, 300]],
    indirect=["installed"],
)
async def test_fresh_transfer(installed, lang, size, monkeypatch):
    assert hashlib.sha256(ROUND2.read_bytes()).hexdigest() == ROUND2_DIGEST
    rows = list(csv.DictReader(ROUND2.read_text().splitlines(), delimiter="\t"))
    old = set(line.split("\t")[-1] for line in SOURCE.read_text().splitlines()[1:])
    assert not old.intersection(r["utterance"] for r in rows)
    assert len(rows) == len(set(c["utterance"] for c in rows)) == 120
    assert set(Counter(c["category"] for c in rows).values()) == {20}
    selected = [(i, r) for i, r in enumerate(rows, 1) if r["lang"] == lang and (i % 2 == 1) == (size == 30)]
    assert len(selected) == 30
    results = await run_home(installed, lang, size, selected, monkeypatch, second=True)
    assert not any(bad for _, _, bad in results), [i for i, _, bad in results if bad]
