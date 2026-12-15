"""Cross-topic tests with real HA services and synthetic personal sensors."""

import pytest
from test_household import grant
from test_v014 import lamp
from test_v022_personal import household
from test_v022_unit_dialog import session
from test_v023_scoped_answers import HISTORY, PHONE, measured_rooms

BATTERY = "Kannst du mir den Ladestand meiner mobilen Geräte sagen?"


@pytest.mark.parametrize("old", ["Einschalten", "Ausschalten", PHONE, HISTORY])
@pytest.mark.parametrize(
    "fresh,required,absent",
    [
        ("Ich suche meinen Gerätestatus", ("Smartphone", "Tablet", "?"), ("Basalt", "Quarz", "%")),
        ("Mein Tablet, den Akkustand bitte", ("Basalt", "39 %"), ("Quarz", "71 %")),
        ("Mein Handy den Ladestand", ("Quarz", "71 %"), ("Basalt", "39 %")),
        (
            "Machste das Fensterlicht mal aus?",
            ("an oder aus", "Fensterlicht"),
            ("eingeschaltet.", "ausgeschaltet."),
        ),
        ("Die Temperatur im Atelier", ("Atelier", "°C"), ("Basalt", "Quarz", "Depot")),
    ],
)
async def test_new_question_while_waiting(installed, monkeypatch, old, fresh, required, absent):
    rt, eid, calls, ask = await lamp(installed)
    await household(installed)
    _, sources, history, _ = await measured_rooms(installed, monkeypatch)
    rt.hass.states.async_set(
        eid, "on" if old == "Ausschalten" else "off", dict(rt.hass.states.get(eid).attributes)
    )
    await ask(old)
    chat = session(installed)
    assert chat.pending
    output = await ask(fresh)
    assert all(w in output for w in required) and not any(w in output for w in absent), output
    if "Temperatur" in fresh and old == HISTORY:
        assert len(history) == 1 and history[0][:2] == (sources[0], "mean") and "20 °C" in output
    else:
        assert not history
        if "Temperatur" in fresh:
            assert "31 °C" in output
    assert chat.pending.get("type") != "feature"
    if "Gerätestatus" in fresh:
        assert "Basalt" in await ask("Tablet")
    await ask("Ja")
    await ask("Fensterlicht")
    assert not calls and not rt.provider.calls and not rt.paid.calls
    assert not rt.db.jobs and not rt.planner.tasks


@pytest.mark.parametrize("first", ["", "Wie voll ist mein Handy?", "Einschalten", HISTORY])
@pytest.mark.parametrize(
    "selection,answer,other",
    [
        ("Das Tablet", "39 %", "Quarz"),
        ("Vom Smartphone", "71 %", "Basalt"),
        ("Beim Tablet den Ladezustand", "wird geladen", "%"),
    ],
)
async def test_device_class_keeps_metric(installed, first, selection, answer, other):
    rt, _, calls, ask = await lamp(installed)
    await household(installed)
    if first:
        await ask(first)
    prompt = await ask(BATTERY)
    assert "Smartphone" in prompt and "Tablet" in prompt and "%" not in prompt, prompt
    assert "Akkustand" in prompt, prompt
    assert "Quarz" not in prompt and "Basalt" not in prompt
    text = await ask(selection)
    assert answer in text and other not in text, text
    assert not calls and not rt.provider.calls and not rt.paid.calls and not rt.db.jobs


@pytest.mark.parametrize(
    "change",
    [
        "blocked",
        "expired",
        "queued",
        "other_chat",
        "wrong",
        "mixed",
        "unknown",
        "negative",
        "stop",
        "quote",
        "yes",
        "power",
    ],
)
async def test_metric_slot_is_scoped(installed, change):
    rt, _, calls, ask = await lamp(installed)
    _, _, _, _, _, ids, _ = await household(installed)
    assert "Tablet" in await ask(BATTERY)
    slot = session(installed).pending
    if change == "blocked":
        await grant(rt, installed[2].id, ids, "block")
    elif change == "expired":
        slot["expires"] = 0
    elif change == "queued":
        slot["issued"] += 30
    elif change == "stop":
        await ask("Stopp")
    response = await ask(
        {
            "wrong": "Das Tablet meiner Schwester",
            "mixed": "Tablet und Handy",
            "unknown": "Tablet im Flur",
            "negative": "Nicht das Tablet",
            "quote": "„Tablet“",
            "yes": "Ja",
            "power": "Das Tablet einschalten",
        }.get(change, "Vom Tablet"),
        "other" if change == "other_chat" else "chat14",
    )
    assert not any(w in response for w in ("Basalt", "Quarz", "%", "wird geladen")), response
    assert (
        not calls
        and not rt.provider.calls
        and not rt.paid.calls
        and not rt.db.jobs
        and not rt.planner.tasks
    )


@pytest.mark.parametrize("first", ["", "Wie voll ist mein Handy?", "Einschalten", HISTORY])
async def test_device_class_no_inherited_value(installed, first):
    rt, _, calls, ask = await lamp(installed)
    await household(installed)
    if first:
        await ask(first)
    prompt = await ask("Wie sieht es mit meinen mobilen Begleitern aus?")
    assert "Smartphone" in prompt and "Tablet" in prompt and "%" not in prompt, prompt
    text = await ask("Mein Tablet")
    assert "Basalt" in text and "Akkustand" in text and "%" not in text and "Quarz" not in text, text
    assert not calls and not rt.provider.calls and not rt.paid.calls


@pytest.mark.parametrize(
    "word,detail,excluded",
    [
        ("Ladezustand", "wird geladen", "%"),
        ("Ladestatus", "wird geladen", "%"),
        ("Batteriestand", "39 %", "geladen"),
        ("Akkustand", "39 %", "geladen"),
        ("Akkuladestand", "39 %", "geladen"),
        ("Ladestand", "39 %", "geladen"),
    ],
)
async def test_literal_metric_and_repeat(installed, word, detail, excluded):
    rt, *_, ask = await household(installed)
    prompt = await ask(f"Wie ist der {word} meines Mobilgeräts?")
    assert "Tablet" in prompt and "Smartphone" in prompt, prompt
    slot = session(installed, "mobile").pending
    issued, expires = slot["issued"], slot["expires"]
    again = await ask("Gerät Nummer 4")
    assert again == prompt
    slot = session(installed, "mobile").pending
    assert (slot["issued"], slot["expires"]) == (issued, expires)
    result = await ask("Das Tablet")
    assert "Basalt" in result and detail in result and excluded not in result, result
    assert not rt.paid.calls and not rt.provider.calls
