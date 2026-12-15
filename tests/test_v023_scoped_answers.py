"""A23-06/14/24. Exercise the answer to a clarification through HA Assist."""

from datetime import UTC, datetime, timedelta
from unittest.mock import patch

import pytest
from homeassistant.helpers import entity_registry as er
from homeassistant.util.dt import get_default_time_zone
from test_household import create, grant
from test_v021_devices import dialogue
from test_v021_sources import start
from test_v022_personal import household
from test_v022_unit_dialog import session

from custom_components.friday_local.retrospect import Result

PHONE = "Was kannst du mir über meine mobilen Begleiter sagen?"
HISTORY = "Was ergaben die Messungen gestern?"


@pytest.mark.parametrize(
    "reply,name,detail",
    [
        ("Tablet", "Basalt", "Akkustand"),
        ("Das Smartphone bitte", "Quarz", "Akkustand"),
        ("Das Tablet wäre gut", "Basalt", "Akkustand"),
        ("Vom Handy bitte", "Quarz", "Akkustand"),
        ("Von meinem Tablet", "Basalt", "Akkustand"),
        ("Ich meine mein Smartphone", "Quarz", "Akkustand"),
        ("Das Hnady bitte", "Quarz", "Akkustand"),
        ("Mein Tablet, die aktuellen Werte", "Basalt", "39 %"),
        ("Den Akkustand vom Smartphone", "Quarz", "71 %"),
        ("Vom Tablet den Ladestand", "Basalt", "39 %"),
        ("Beim Handy den Ladezustand", "Quarz", "geladen"),
        ("Den Akku von meinem Tablet", "Basalt", "39 %"),
    ],
)
async def test_mobile_answer(installed, reply, name, detail):
    rt, *_, ask = await household(installed)
    prompt = await ask(PHONE)
    assert "Smartphone" in prompt and "Tablet" in prompt and "?" in prompt, prompt
    text = await ask(reply)
    print("MOBILE", reply, text)
    assert name in text and detail in text, text
    assert ("Basalt" if name == "Quarz" else "Quarz") not in text
    if detail == "Akkustand":
        assert "%" not in text
    follow = await ask("Und die aktuellen Werte?")
    assert name in follow and ("39 %" if name == "Basalt" else "71 %") in follow, follow
    assert not rt.provider.calls and not rt.paid.calls


@pytest.mark.parametrize(
    "reply",
    [
        "Das Handy meiner Schwester",
        "Von seinem Tablet",
        "Handy oder Tablet",
        "Das Tablet von Mira",
        "Nicht das Tablet",
        "Tablet und Handy",
        "Akkustand vom Tablet und vom Handy",
        "Das Tablet im Wohnzimmer",
        "Das Tablet ausschalten",
        "Handy vom Nachbarn",
        "Das Handy von uns beiden",
        "Ja",
        "Dein Handy",
        "Die Passwörter vom Smartphone",
        "Tablet 2",
        "Ich meine das Handy meines Freundes",
    ],
)
async def test_no_mixed_or_foreign_slot(installed, reply):
    rt, *_, ask = await household(installed)
    assert "Tablet" in await ask(PHONE)
    text = await ask(reply)
    print("PRIVATE", reply, text)
    assert all(value not in text for value in ("Quarz", "Basalt", "71 %", "39 %")), text
    assert not rt.provider.calls and not rt.paid.calls and not rt.db.jobs and not rt.planner.tasks


async def measured_rooms(installed, monkeypatch):
    h, entry, owner = installed
    rt = entry.runtime_data
    keys = [
        create(h, "sensor", key, room + " Raumtemperatur", room, "temperature", "°C", current)
        for key, room, current in [("north", "Atelier", "31"), ("south", "Depot", "34")]
    ]
    await rt.catalog.rebuild()
    await grant(rt, owner.id, keys, "read_only")
    queries = []

    async def recorder(actor, item, periods, op, wanted, **kwargs):
        queries.append((item.entity_id, op, periods))
        value = (20 if item.entity_id == keys[0] else 14) + {"min": -1, "mean": 0, "max": 1}[op]
        return [Result(value, hi - 1800 if op != "mean" else None, 1, "°C", 3) for _, hi in periods]

    monkeypatch.setattr(rt.recorder, "read", recorder)
    return rt, keys, queries, dialogue(installed, "climate")


@pytest.mark.parametrize("day,offset", [("gestern", 1), ("vorgestern", 2), ("heute", 0)])
@pytest.mark.parametrize(
    "reply,idx,op,value",
    [
        ("Die Temperatur im Atelier", 0, "mean", "20 °C"),
        ("Die Temperatur im Depot", 1, "mean", "14 °C"),
        ("Die höchste Temperatur im Atelier", 0, "max", "21 °C"),
        ("Den Mittelwert der Temperatur im Depot", 1, "mean", "14 °C"),
        ("Im Atelier bitte die Temperatur", 0, "mean", "20 °C"),
    ],
)
async def test_day_and_room(installed, monkeypatch, day, offset, reply, idx, op, value):
    rt, keys, calls, ask = await measured_rooms(installed, monkeypatch)
    prompt = await ask("Wie waren die Messwerte " + day + "?")
    assert "Messwert" in prompt and "Raum" in prompt and "?" in prompt, prompt
    assert not calls
    text = await ask(reply)
    print("CLIMATE", day, reply, text, calls)
    assert value in text and "31 °C" not in text and "34 °C" not in text
    assert [(k, action) for k, action, _ in calls] == [(keys[idx], op)]
    zone = get_default_time_zone()
    assert datetime.fromtimestamp(calls[0][2][0][0], zone).date() == datetime.now(zone).date() - timedelta(
        days=offset
    )
    assert not rt.provider.calls and not rt.paid.calls


@pytest.mark.parametrize(
    "reply,op,value",
    [
        ("Und der höchste Wert?", "max", "21 °C"),
        ("Und das Maximum?", "max", "21 °C"),
        ("Was war der Höchstwert?", "max", "21 °C"),
        ("Wie hoch war der Spitzenwert?", "max", "21 °C"),
        ("Und der niedrigste Wert?", "min", "19 °C"),
        ("Und das Minimum?", "min", "19 °C"),
        ("Und der Tiefstwert?", "min", "19 °C"),
        ("Und der Durchschnitt?", "mean", "20 °C"),
        ("Wie war der Mittelwert?", "mean", "20 °C"),
        ("Und im Schnitt?", "mean", "20 °C"),
    ],
)
async def test_aggregate_retains_range(installed, monkeypatch, reply, op, value):
    rt, keys, calls, ask = await measured_rooms(installed, monkeypatch)
    first = await ask("Wie warm war es gestern im Atelier?")
    assert "20 °C" in first, first
    text = await ask(reply)
    print("AGG", reply, text, calls)
    assert value in text and len(calls) == 2, text
    assert calls[-1] == (keys[0], op, calls[0][2])
    if op != "mean":
        assert "23:30" in await ask("Und wann war das?")
        assert len(calls) == 2
    assert not rt.provider.calls and not rt.paid.calls


@pytest.mark.parametrize("installed", ["recorder"], indirect=True)
async def test_real_recorder_after_scope_and_metric(installed):
    h, entry, owner = installed
    rt = entry.runtime_data
    db = await start(h)
    today = datetime.now(get_default_time_zone()).replace(hour=0, minute=0, second=0, microsecond=0)
    with patch.object(er, "utcnow", return_value=datetime.now(UTC) - timedelta(days=6)):
        keys = [
            create(h, "sensor", key, room + " Raumtemperatur", room, "temperature", "°C", "28")
            for key, room in [("room_a", "Atelier"), ("room_b", "Depot")]
        ]
    for eid, base in zip(keys, (18, 12), strict=True):
        for hours, delta in [(50, 0), (25, 2), (12, 4), (0, 7)]:
            h.states.async_set(
                eid,
                str(base + delta),
                {"device_class": "temperature", "unit_of_measurement": "°C"},
                timestamp=(today - timedelta(hours=hours)).timestamp(),
            )
    await db.async_block_till_done()
    await rt.catalog.rebuild()
    await grant(rt, owner.id, keys, "read_only")
    ask = dialogue(installed, "climate")
    assert "Raum" in await ask(HISTORY)
    question = await ask("Temperatur")
    assert "Depot" in question and "Atelier" in question and "°C" not in question, question
    assert session(installed, "climate").pending["type"] == "history_source"
    answer = await ask("Im Atelier")
    assert "21 °C" in answer and "Atelier" in answer, answer
    high = await ask("Und der Höchstwert?")
    assert "22 °C" in high and "12:00" in high, high
    assert "12:00" in await ask("Wann war das?")
    low = await ask("Und der niedrigste Wert?")
    assert "20 °C" in low and "00:00" in low, low
    assert not rt.provider.calls


@pytest.mark.parametrize("change", ["expired", "blocked", "renamed", "language", "chat", "topic", "stop"])
async def test_history_does_not_jump_to_a_different_room(installed, monkeypatch, change):
    h, _, owner = installed
    rt, keys, calls, ask = await measured_rooms(installed, monkeypatch)
    assert "20 °C" in await ask("Wie warm war es gestern im Atelier?")
    sess = session(installed, "climate")
    if change == "expired":
        issued, ref = sess.refs["history"]
        sess.refs["history"] = (issued - sess.ttl - 1, ref)
    elif change == "blocked":
        await grant(rt, owner.id, [keys[0]], "block")
    elif change == "renamed":
        er.async_get(h).async_update_entity(keys[0], new_unique_id="new_sensor")
        await rt.catalog.rebuild()
    elif change == "language":
        sess.language = "en"
    elif change == "chat":
        ask = dialogue(installed, "other")
    elif change == "topic":
        await ask("Wie viele Sensoren kennst du?")
    elif change == "stop":
        await ask("Stopp")
    response = await ask("Und der Höchstwert?")
    assert len(calls) == 1 and "°C" not in response, response


@pytest.mark.parametrize(
    "reply",
    [
        "Temperatur im Atelier oder im Depot",
        "Temperatur und Luftfeuchtigkeit im Atelier",
        "Temperatur im Atelier nicht im Depot",
        "Temperatur im Atelier am 12.06.2026",
        "Temperatur im Atelier morgen",
        "Temperatur im Atelier, heute",
        "Temperatur im Atelier um 11:15",
        "Temperatur im Atelier um 11 Uhr",
        "Temperatur im Atelier 12.01.2015",
        "Temperatur im Atelier und schalte die Lampe an",
        "Temperatur im Niemandsland",
        "Temperatur statt Luftfeuchte",
    ],
)
async def test_no_guess_from_ambiguous_climate_slot(installed, monkeypatch, reply):
    rt, _, calls, ask = await measured_rooms(installed, monkeypatch)
    assert "Raum" in await ask(HISTORY)
    text = await ask(reply)
    print("MIXED", reply, text, calls)
    assert not calls and "°C" not in text, text
    assert not rt.paid.calls and not rt.provider.calls and not rt.planner.tasks


@pytest.mark.parametrize("change", ["expired", "queued", "denied", "language", "chat", "topic", "stop"])
async def test_no_old_device_selection(installed, change):
    rt, _, _, _, _, t, ask = await household(installed)
    assert "Smartphone" in await ask(PHONE)
    sess = session(installed, "mobile")
    if change == "expired":
        sess.pending["expires"] = 0
    elif change == "queued":
        sess.pending["issued"] += 30
    elif change == "denied":
        await grant(rt, installed[2].id, t, "block")
    elif change == "language":
        sess.language = "en"
    elif change == "chat":
        ask = dialogue(installed, "elsewhere")
    elif change == "topic":
        await ask("Wie viele Sensoren kennst du?")
    elif change == "stop":
        await ask("Stopp")
    response = await ask("Vom Tablet den Ladestand")
    assert "39 %" not in response and "71 %" not in response, response
    assert not rt.paid.calls and not rt.provider.calls
