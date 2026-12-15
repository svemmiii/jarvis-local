"""Cross-room changes of projection and room-safe, structured German reads."""

import json

import pytest
from homeassistant.helpers import area_registry as ar
from test_household import create, grant
from test_v022_interpreter import selection
from test_v022_unit_dialog import session
from test_v023_group_context import document, home
from test_v023_meaning import server

from custom_components.friday_local import household
from custom_components.friday_local.intents import clean

BASE = "Welche Lampen sind in der Küche an?"


@pytest.mark.parametrize(
    "line",
    [
        "Wie viele macht das?",
        "Wie viele wären das?",
        "Und wie viele sind's?",
        "Und wie viele sind’s denn?",
        "Wie viele sind es insgesamt?",
        "Und wie viele von denen?",
        "Wieviele ergibt das?",
    ],
)
async def test_count_after_state_change(installed, line):
    rt, _, log, ask = await home(installed)
    request = server(rt)
    assert "Nebel" in await ask("Welche Lampen sind im Studio an?")
    rt.hass.states.async_set("light.d", "on", dict(rt.hass.states.get("light.d").attributes))
    out = await ask(line)
    assert "2 Geräte sind eingeschaltet" in out and "Nebel" not in out, out
    out = await ask("Nenn sie mir bitte")
    assert "Mond" in out and "Nebel" in out and "Violett" not in out
    assert not log and not request.called and not session(installed).ids


@pytest.mark.parametrize(
    "move",
    [
        "Das Ganze im Studio?",
        "Und das Gleiche fürs Studio?",
        "Und wie viele im Studio?",
        "Wie viele sind es denn im Studio?",
        "Und im Studio wie viele?",
        "Und wie viele sind im Studio an?",
        "Wie viele sind jetzt im Studio eingeschaltet?",
        "Wie viele im Studio sind an?",
    ],
)
async def test_combined_room_and_count(installed, move):
    rt, _, log, ask = await home(installed)
    request = server(rt)
    start = BASE if "viele" in move else "Wie viele Lichter sind in der Küche an?"
    await ask(start)
    out = await ask(move)
    assert "Ein Gerät ist eingeschaltet" in out and not any(k in out for k in ("Violett", "Nebel")), out
    out = await ask("Kannst du sie mir aufzählen?")
    assert "Nebel" in out and "Mond" not in out and "Violett" not in out, out
    assert not log and not request.called and not rt.paid.answer.called


@pytest.mark.parametrize(
    "move",
    [
        "Und welche im Studio?",
        "Und im Studio welche genau?",
        "Und welche sind im Studio aus?",
        "Welche sind im Studio ausgeschaltet?",
        "Welche im Studio sind aus?",
    ],
)
async def test_combined_room_and_list(installed, move):
    rt, _, log, ask = await home(installed)
    request = server(rt)
    await ask("Wie viele Lampen sind in der Küche aus?")
    out = await ask(move)
    assert "Mond" in out and "Nebel" not in out and "Violett" not in out, out
    assert not log and not request.called


@pytest.mark.parametrize(
    "line",
    [
        "Welche im Studio außer Mond?",
        "Und welche im Studio und in der Küche?",
        "Und welche im Studio während des Urlaubs?",
        "Und welche in der Küchhe?",
        "Und wie viele in der Küche an oder aus?",
        "Und wie viele davon im Studio?",
        "Und welche sollten im Studio angehen?",
        "Wie viele im Studio oder in der Küche?",
        "Und wie viele sind im Studio offen?",
        "Und welche im Studio nicht?",
        "Und welche im Studio ausschalten?",
        "Welche im Studio und mach sie aus",
        "Und im Studio welche sind aus oder eingeschaltet?",
        "Und wie viele im Studio West?",
        "Und welche im Studio morgen?",
        "Und welche im Studio, schalte Violett aus!",
    ],
)
async def test_no_scope_guess(installed, line):
    rt, _, log, ask = await home(installed)
    request = server(rt)
    await ask(BASE)
    out = await ask(line)
    assert not any(
        n in out for n in ("Nebel", "Mond", "Violett", "Rosenrot", "eingeschaltet", "ausgeschaltet")
    ), out
    assert not request.called and not rt.paid.answer.called and not session(installed).pending, out
    await ask("Ja")
    assert not log and not rt.planner.tasks and not rt.db.jobs


@pytest.mark.parametrize(
    "line", ["Das Ganze im Studio?", "Und welche im Studio?", "Und im Studio wie viele?"]
)
async def test_detached_room_is_not_a_generic_prompt(installed, line):
    rt, _, log, ask = await home(installed)
    request = server(rt)
    await ask(BASE)
    out = await ask(line, cid="other")
    assert "Nebel" not in out and "Violett" not in out and not request.called and not log, out


@pytest.mark.parametrize(
    "line,op,kind,want,absent",
    [
        ("In der Küche, wo ist noch Licht an?", "list", "light", "Violett", "Nebel"),
        (
            "Im Büro, welche Fenster stehen da im Moment offen?",
            "list",
            "window",
            "Fenster rechts",
            "Fenster links",
        ),
        (
            "Magst du kurz nachsehen, ob im Büro noch Fenster offen sind?",
            "any",
            "window",
            "offen",
            "Fenster rechts",
        ),
        ("Was leuchtet gerade im Studio?", "list", "light", "Nebel", "Mond"),
        ("Wo leuchtet im Studio noch was?", "list", "light", "Nebel", "Violett"),
        ("Weißt du ob im Studio noch etwas leuchtet?", "any", "light", "eingeschaltet", "Nebel"),
    ],
)
async def test_scoped_interpretation(installed, line, op, kind, want, absent):
    rt, key, log, ask = await home(installed)
    request = server(rt, selection(document(op, kind, "open" if kind == "window" else "on")))
    out = await ask(line)
    assert want in out and absent not in out, out
    assert request.await_count == 1 and not rt.paid.answer.called and not log
    payload = request.await_args.args[3]
    assert "tools" not in payload and payload["max_tokens"] == 128
    data = json.loads(payload["messages"][-1]["content"])
    assert "raum" in data["utterance"] and set(data) == {"utterance", "allowed"}
    assert set(data["allowed"]) == {"aggregate", "clarify"}
    assert not any(
        n in str(payload).lower() for n in (key, "nebel", "mond", "violett", "studio", "buero", "kueche")
    )


@pytest.mark.parametrize(
    "line",
    [
        "Ich würd gern wissen, wie viele Lampen im Studio noch brennen.",
        "Ich würde gerne wissen, wie viele Lichter im Studio an sind.",
        "Ich würde mal gern wissen ob im Studio Lampen brennen",
    ],
)
async def test_hypothetical_is_not_globally_removed(installed, line):
    rt, _, log, ask = await home(installed)
    rt.settings.update(local_url="")
    assert "Ein Gerät ist eingeschaltet" in await ask(line)
    assert not log and not rt.provider.calls


@pytest.mark.parametrize(
    "bad",
    [
        document("list", "fan", "on"),
        document("count"),
        document("list", "light", "off"),
        document() | {"entity_id": "light.b"},
        dict(intent="control", operation="on", negation_scope="none"),
    ],
)
async def test_no_model_substitution(installed, bad):
    rt, _, log, ask = await home(installed)
    req = server(rt, selection(bad))
    out = await ask("Was leuchtet noch im Studio?")
    assert req.await_count == 1 and "Nebel" not in out and "eingeschaltet" not in out, out
    assert not log and not session(installed).pending and not session(installed).measurement


async def test_no_stale_names(installed):
    rt, _, log, ask = await home(installed)
    req = server(rt)
    await ask(BASE)
    await ask("Und wie viele im Studio?")
    await grant(rt, installed[2].id, ["light.b"], "block")
    out = await ask("Nenn sie mir bitte")
    assert "Nebel" not in out and "Violett" not in out and not log
    assert not req.called


async def test_ambiguous_time_alias(installed):
    rt, _, log, ask = await home(installed)
    reg = ar.async_get(rt.hass)
    reg.async_update(reg.async_get_area_by_name("Studio").id, aliases={"Moment"})
    req = server(rt)
    out = await ask("Welche Lampen sind in der Küche im Moment an?")
    assert "Violett" not in out and "Nebel" not in out and not req.called and not log


async def test_only_switch_evidence(installed):
    rt, _, log, ask = await home(installed)
    create(rt.hass, "switch", "work", "Aquamarin", "Studio", "outlet", value="on")
    create(rt.hass, "switch", "spare", "Opal", "Studio", "outlet", value="off")
    await rt.catalog.rebuild()
    request = server(rt)
    out = await ask("Wie viele der Steckdosen im Studio haben gerade Strom?")
    assert "Ein Gerät ist eingeschaltet" in out and "Aquamarin" not in out, out
    assert "Schaltzustand" in out and "nicht belegt" in out
    out = await ask("Nenn sie mir")
    assert "Aquamarin" in out and "Opal" not in out and "nicht belegt" in out
    assert not request.called and not log


@pytest.mark.parametrize(
    "line",
    [
        "Wie viel Strom haben die Steckdosen im Studio verbraucht?",
        "Wie viele Steckdosen im Studio ziehen Strom?",
        "Welche Steckdosen im Studio haben keinen Strom?",
        "Wie viele Steckdosen im Studio haben 230 Volt?",
        "Was brennt im Studio?",
        "Was läuft im Studio?",
        "Welcher Fernseher leuchtet im Studio?",
        "Ich würde die Lampen im Studio einschalten",
        "Ich würde gern wissen welche Lampen im Studio an sind wenn ich gehe",
        "Schalte die im Studio aus wenn dort etwas leuchtet",
        "Im Studio, wo ist kein Licht an?",
    ],
)
async def test_no_evidence_no_group(installed, line):
    await home(installed)
    assert household.group_hint(installed[0], clean(line)) is None
