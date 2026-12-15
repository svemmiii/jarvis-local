"""Scoped live questions through Assist. Model outputs are synthetic."""

import json

import pytest
from homeassistant.helpers import area_registry as ar
from test_household import create, say
from test_v014 import bind
from test_v022_interpreter import selection
from test_v022_unit_dialog import session
from test_v023_household import opt
from test_v023_meaning import server

from custom_components.friday_local import household
from custom_components.friday_local.intents import clean

LIST = "Gib mir mal einen Überblick, welche Lampen in der Küche momentan in Betrieb sind"
COUNT = "Verrätst du mir die Anzahl der gerade aktiven Lichter im Studio?"
ANY = "Was ist im Wohnzimmer noch an Licht in Betrieb?"


def document(operation="list", metric="light", state="on"):
    return dict(intent="aggregate", operation=operation, metric=metric, state=state, negation_scope="none")


async def home(installed):
    h, entry, owner = installed
    rt = entry.runtime_data
    log = []
    bind(h, "light", "turn_on turn_off", log)
    key = create(h, "light", "a", "Violett", "Küche", value="on")
    create(h, "light", "b", "Nebel", "Studio", value="on")
    create(h, "light", "c", "Rosenrot", "Wohnzimmer", value="on")
    create(h, "light", "d", "Mond", "Studio", value="off")
    create(h, "binary_sensor", "left", "Fenster links", "Büro", "window", value="off")
    create(h, "binary_sensor", "right", "Fenster rechts", "Büro", "window", value="on")
    create(h, "fan", "breeze", "Brise", "Studio", value="on")
    await rt.catalog.rebuild()
    await opt(rt, owner)

    async def ask(line, cid="chat14"):
        return (await say(h, entry, owner.id, line, cid))[0]

    return rt, key, log, ask


@pytest.mark.parametrize(
    "line,operation,metric,state,want,hidden",
    [
        (LIST, "list", "light", "on", "Violett", "Nebel"),
        (COUNT, "count", "light", "on", "eingeschaltet", "Nebel"),
        (ANY, "any", "light", "on", "eingeschaltet", "Rosenrot"),
        (
            "Kannst du herausfinden, ob im Studio noch Lüfter laufen?",
            "any",
            "fan",
            "on",
            "eingeschaltet",
            "Brise",
        ),
        (
            "Verrate mir welche Fenster im Büro derzeit geschlossen sind",
            "list",
            "window",
            "closed",
            "Fenster links",
            "Fenster rechts",
        ),
        (
            "Zeig mir welche Fenster im Büro offen sind",
            "list",
            "window",
            "open",
            "Fenster rechts",
            "Fenster links",
        ),
        (
            "Ich wüsste gerne welche Lichter im Studio gerade aus sind",
            "list",
            "light",
            "off",
            "Mond",
            "Nebel",
        ),
        (
            "Kannst du mir sagen wie viele Lichter im Studio aktiv sind",
            "count",
            "light",
            "on",
            "eingeschaltet",
            "Nebel",
        ),
    ],
)
async def test_group_binding(installed, line, operation, metric, state, want, hidden):
    rt, key, calls, ask = await home(installed)
    request = server(rt, selection(document(operation, metric, state)))
    out = await ask(line)
    assert want in out and hidden not in out, (out, rt.traces[-1][1])
    assert request.await_count == 1 and not calls and not rt.paid.answer.called
    body = request.await_args.args[3]
    assert "tools" not in body and body["max_tokens"] == 128
    data = json.loads(body["messages"][-1]["content"])
    assert set(data) == {"utterance", "allowed"} and set(data["allowed"]) == {"aggregate", "clarify"}
    assert "raum" in data["utterance"] and all(
        s not in str(body).lower()
        for s in (
            "studio",
            "wohnzimmer",
            "kueche",
            "küche",
            "büro",
            "buero",
            key,
            "violett",
            "nebel",
            "mond",
            installed[2].id,
        )
    )
    assert rt.traces[-1][1]["interpreter_valid"]
    assert session(installed).kind == "aggregate" and not session(installed).ids


@pytest.mark.parametrize(
    "bad",
    [
        {"intent": "control", "operation": "off", "target_refs": ["e1"]},
        {"intent": "general", "operation": "explain"},
        {"intent": "read", "operation": "state", "target_refs": ["e1"]},
        {"operation": "count"},
        {"operation": "any"},
        {"metric": "switch"},
        {"metric": []},
        {"state": "off"},
        {"state": "closed"},
        {"state": {}},
        {"negation_scope": "target"},
        {"scope": "Studio"},
        {"names": ["Violett"]},
        {"service": "light.turn_on"},
        {"value": 1},
    ],
)
async def test_never_trust_model(installed, bad):
    rt, _, calls, ask = await home(installed)
    request = server(rt, selection(document() | bad))
    out = await ask(LIST)
    assert request.await_count == 1 and "Gerätegruppe" in out, out
    assert "Violett" not in out and not calls and not rt.paid.answer.called
    assert not rt.traces[-1][1]["interpreter_valid"] and not session(installed).kind


@pytest.mark.parametrize("change", ["state", "rights", "area", "policy", "provider"])
async def test_revalidate(installed, change):
    h, _, owner = installed
    rt, key, calls, ask = await home(installed)
    request = server(rt)

    async def delayed(*_):
        if change == "state":
            h.states.async_set(key, "off", dict(h.states.get(key).attributes))
        elif change == "rights":
            await opt(rt, owner, False)
        elif change == "area":
            reg = ar.async_get(h)
            reg.async_update(reg.async_get_area_by_name("Küche").id, name="Speiseraum")
        elif change == "policy":
            rt.rights_revision += 1
        else:
            rt.settings["local_model"] = "other"
        return selection(document())

    request.side_effect = delayed
    out = await ask(LIST)
    assert request.await_count == 1 and not calls
    assert "Violett" not in out and "Nebel" not in out, out
    if change == "state":
        assert "ausgeschaltet" in out, out
    else:
        assert not session(installed).kind


@pytest.mark.parametrize(
    "line",
    [
        "Schalte die Lampen im Studio jetzt aus",
        "Zeig mir welche Lampen gestern im Studio an waren",
        "Welche Lampen sind im Studio aus und welche in der Küche an?",
        "Welche Lampen oder Lüfter sind im Studio aktiv?",
        "Welche Lampen im Studio sind an und aus?",
        "Verrate welche Lichter im Studio nicht an sind",
        "Sag welche Lampen im Studio offen sind",
        "Sag welche Fenster im Studio eingeschaltet sind",
        "Zeig welche Türen im unbekannten Raum offen sind",
        "Verrate mir welche Lampen gerade an sind",
        "Welche aktiven Lichter sind im Studio hinten?",
        "Verrate mir welche Lichter im Studio Violett gerade an sind",
        "Zeig mir welche Lampen im Studio an sind wenn ich gehe",
        "Verrate mein Passwort welche Lampen im Studio an sind",
        "Welche Lampen sind im Studio in Betrieb und mach den Rest aus",
        "Verrate welche meiner Lampen im Studio gerade an sind",
        "Zeig mir welche Lampen im Studio geschlossen sind",
        "Kannst du herausfinden, ob im Studio das Licht brennt oder nicht?",
    ],
)
async def test_no_scope_guess(installed, line):
    rt, _, _, _ = await home(installed)
    assert not household.group_hint(rt.hass, clean(line))


async def test_no_model_or_clarification(installed):
    rt, _, calls, ask = await home(installed)
    rt.settings.update(local_url="")
    assert "Gerätegruppe" in await ask(LIST)
    req = server(rt, selection(dict(intent="clarify", operation="ask", negation_scope="none")))
    out = await ask(LIST)
    assert "Gerätegruppe" in out and not calls and req.await_count == 1 and not rt.paid.answer.called


async def test_follow_fresh_context(installed):
    rt, key, calls, ask = await home(installed)
    req = server(rt, selection(document()))
    assert "Violett" in await ask(LIST)
    out = await ask("Und im Studio?")
    assert "Nebel" in out and "Violett" not in out and "Mond" not in out, out
    rt.hass.states.async_set(key, "off", dict(rt.hass.states.get(key).attributes))
    out = await ask("Und in der Küche?")
    assert "Violett" not in out and "ausgeschaltet" in out, out
    assert "Gerätegruppe" in await ask("Und im Nirgendwo?")
    assert not session(installed).kind and not calls and req.await_count == 1


async def test_local_count_remains_count(installed):
    rt, _, calls, ask = await home(installed)
    req = server(rt)
    assert "eingeschaltet" in await ask("Wie viele Lampen sind im Studio an?")
    out = await ask("Und im Wohnzimmer?")
    assert "Rosenrot" not in out and "eingeschaltet" in out, out
    assert not req.called and not calls


async def test_cannot_expand_count_to_list(installed):
    rt, _, calls, ask = await home(installed)
    req = server(rt, selection(document()))
    out = await ask(COUNT)
    assert "Nebel" not in out and "Gerätegruppe" in out and not calls and req.await_count == 1


async def test_ambiguous_alias(installed):
    rt, _, _, _ = await home(installed)
    reg = ar.async_get(rt.hass)
    reg.async_update(reg.async_get_area_by_name("Küche").id, aliases={"Studio"})
    assert not household.group_hint(rt.hass, clean(COUNT))
    assert not household.follow(rt.hass, "und im studio", ("light", True, True, False))


@pytest.mark.parametrize(
    "line,operation",
    [
        ("Köönntest du das Fensterlicht doch mal ausschalten?", "turn_off"),
        ("Schaölte das Fensterlicht nun ein", "turn_on"),
        ("Schaöte das Fensterlicht für mich bittte ein", "turn_on"),
        ("Kann st du das Fensterlicht jetzt einschalten?", "turn_on"),
        ("Okay, Schalet das Fensterlicht jett ein", "turn_on"),
        ("Friday, Köönntest du das Fensterlicht doch mal anmaxhen?", "turn_on"),
        ("Leeuchtet das Fensterlicht aktuell noch?", "read"),
        ("Lwuchtet das Fensterlicht jetzt nocch?", "read"),
        ("Lruchtet das Fensterlicht gerade noch?", "read"),
        ("Friday, Brennnt das Fensterlicht eigentölich?", "read"),
        ("Hey Friday, Ist das Fensterlicht aktuell eingeschaöltet?", "read"),
        ("Kann st du das Fensterlicht nicht einschalten?", "veto"),
        ("Schaölte das Fensterlicht nur aus", "veto"),
        ("Köönntest du das Fensterlicht doch bitte amachen?", "veto"),
        ("Schaölte das Fensetrlicht aus", "veto"),
        ("Schaölte das Fensterlicht nciht aus", "veto"),
        ("Schalet das Fensterlicht morgen aus", "veto"),
        ("Schaölte das Fensterlicht aus?", "veto"),
        ("Schaölte das Fensterlicht und die Küche aus", "veto"),
        ("Kann st du das Fensterlicht auusmachen?", "veto"),
        ("Kann st du das Fensterlicht asschalten?", "veto"),
        ("Kann st du das Fensterlicht anschalten oder ausschalten?", "veto"),
        ("Kann st du das Fensterlicht jetzt einnschalten?", "veto"),
        ("Köönntest du das Fensterlicht ausnachen?", "veto"),
        ("Kann das Fensterlicht anmachen?", "veto"),
        ("Köönntest du das Fensterlicht für mich abmachen?", "veto"),
    ],
)
async def test_exact_direction_and_spelling(installed, line, operation):
    from test_v023_dialog import lit

    rt, key, calls, ask = await lit(installed)
    if operation == "turn_on":
        rt.hass.states.async_set(key, "off", dict(rt.hass.states.get(key).attributes))
    out = await ask(line)
    if operation == "veto":
        await ask("Ja")
        assert not calls and not rt.planner.tasks and not rt.db.jobs, (out, calls)
    elif operation == "read":
        assert "Fensterlicht" in out and "eingeschaltet" in out and not calls, out
    else:
        assert len(calls) == 1 and calls[0][:2] == (operation, key), (out, calls)
    assert not rt.paid.calls and not rt.provider.calls


@pytest.mark.parametrize("reason", ["account_scope", "expired", "topic", "stop", "other_chat", "removed"])
async def test_no_lingering_scope(installed, reason):
    rt, _, calls, ask = await home(installed)
    assert "Violett" in await ask("Welche Lampen sind in der Küche an?")
    cid = "chat14"
    if reason == "account_scope":
        rt.rights_revision += 1
    elif reason == "expired":
        session(installed).updated -= 1900
    elif reason == "topic":
        await ask("Hallo")
    elif reason == "stop":
        await ask("Stopp")
    elif reason == "other_chat":
        cid = "elsewhere"
    elif reason == "removed":
        await opt(rt, installed[2], False)
    out = await ask("Und im Studio?", cid)
    assert "Nebel" not in out and "Mond" not in out and not calls, out


async def test_group_not_a_target(installed):
    rt, _, calls, ask = await home(installed)
    assert "Violett" in await ask("Welche Lampen sind in der Küche an?")
    await ask("Mach sie aus")
    await ask("Ja")
    assert not calls and not rt.db.jobs and not rt.planner.tasks


async def test_near_negative_never_repaired(installed):
    from test_v023_dialog import lit

    rt, _, calls, ask = await lit(installed)
    out = await ask("Kan nst du das Fensterlicht mal eben ausschalten?")
    assert "Verneinung" in out and not calls and not rt.provider.calls, out


@pytest.mark.parametrize(
    "line",
    [
        "Machste das Fensterlicht doch mal aus?",
        "Geh mal hin und mach das Fensterlicht jetzt aus",
        "Könntest du das Fensterlicht amachen?",
        "Kannst du das Fensterlicht jetzt auusmachen?",
        "Kannst du das Fensterlicht bitte asschalten?",
    ],
)
async def test_unresolved_request_is_not_a_preview(installed, line):
    from test_v023_dialog import lit

    rt, key, calls, ask = await lit(installed)
    req = server(rt)
    out = await ask(line)
    assert "nichts geschaltet" in out and "an oder aus" in out and not session(installed).pending, out
    assert not calls and not req.called and not rt.paid.answer.called
    await ask("Ja")
    assert not calls
    await ask("Schalte das Fensterlicht aus")
    assert len(calls) == 1 and calls[0][:2] == ("turn_off", key)


async def test_no_named_member_in_group_model(installed):
    rt, _, calls, ask = await home(installed)
    create(rt.hass, "light", "ambiguous", "Lampen", "Studio", value="on")
    await rt.catalog.rebuild()
    request = server(rt)
    out = await ask(LIST)
    assert "Gerätegruppe" in out and not request.called and not calls, out


@pytest.mark.parametrize(
    "line",
    [
        "Welche Lampen sind im Studio an?",
        "Wie viele Lichter sind in der Küche aus?",
        "Welche Fenster sind im Büro offen?",
        "Sind alle Fenster im Büro geschlossen?",
    ],
)
async def test_local_precedence(installed, line):
    rt, _, log, ask = await home(installed)
    req = server(rt)
    await ask(line)
    assert session(installed).kind == "aggregate" and not req.called and not log
