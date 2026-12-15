"""Room-bound follow-up questions through real HA Assist and adversarial local model stubs."""

import json

import pytest
from homeassistant.helpers import area_registry as ar
from test_household import create
from test_v022_interpreter import selection
from test_v022_unit_dialog import session
from test_v023_group_context import LIST, document, home
from test_v023_household import opt
from test_v023_meaning import server

from custom_components.friday_local import household
from custom_components.friday_local.intents import clean

BASE = "Wie viele Lampen sind in der Küche an?"


@pytest.mark.parametrize(
    "line",
    [
        "Und im Studio?",
        "Und jetzt im Studio?",
        "Auch im Studio?",
        "Wie sieht es im Studio aus?",
        "Und wie sieht's im Studio aus?",
        "Das Gleiche fürs Studio bitte",
        "Dasselbe für das Studio.",
        "Noch mal im Studio",
        "Wie sieht es denn im Studio aus?",
        "Und auch im Studio?",
    ],
)
async def test_exact_area_then_switch_output(installed, line):
    rt, key, calls, ask = await home(installed)
    request = server(rt)
    assert "Violett" not in await ask(BASE)
    answer = await ask(line)
    assert "Ein Gerät ist eingeschaltet" in answer and "Nebel" not in answer, answer
    out = await ask("Und welche genau?")
    assert "Nebel" in out and "Violett" not in out and "Mond" not in out, out
    out = await ask("Wie viele davon?")
    assert "Nebel" not in out and "Ein Gerät" in out, out
    assert not calls and not request.called and not session(installed).ids
    assert key not in str(session(installed).measurement)


@pytest.mark.parametrize(
    "line", ["Welche?", "Welche sind das?", "Und welche denn?", "Welche genau?", "Und welche sind es?"]
)
async def test_fresh_members(installed, line):
    rt, key, calls, ask = await home(installed)
    req = server(rt)
    await ask(BASE)
    rt.hass.states.async_set(key, "off", dict(rt.hass.states.get(key).attributes))
    out = await ask(line)
    assert "ausgeschaltet" in out and "Violett" not in out and "Nebel" not in out, out
    assert not req.called and not calls


@pytest.mark.parametrize(
    "first,follow,include,exclude",
    [
        ("Welche Lampen sind im Studio aus?", "Und in der Küche?", "eingeschaltet", "Nebel"),
        ("Welche Fenster sind im Büro zu?", "Und wie viele?", "geschlossen", "Fenster links"),
        ("Wie viele Fenster sind im Büro offen?", "Und welche?", "Fenster rechts", "Fenster links"),
        ("Sind alle Fenster im Büro zu?", "Welche genau?", "Gerätegruppe", "Fenster rechts"),
        ("Wie viele Lampen sind an?", "Welche sind es?", "Rosenrot", "Mond"),
    ],
)
async def test_query_predicate_preserved(installed, first, follow, include, exclude):
    rt, _, log, ask = await home(installed)
    req = server(rt)
    await ask(first)
    reply = await ask(follow)
    assert include in reply and exclude not in reply, reply
    assert not req.called and not log


@pytest.mark.parametrize(
    "line",
    [
        "Und im Nirgendwo?",
        "Das Gleiche fürs Studiio",
        "Und im Studio aus?",
        "Wie sieht es im Studio an?",
        "Und in der Küche und im Studio?",
        "Und im Studio oder in der Küche?",
        "Und im Studio hinten?",
        "Wie sieht es im Studio morgen aus?",
        "Das Gleiche für die Küche außer Violett",
        "Und im Studio an wenn ich komme?",
        "Und im Studio einschalten!",
        "Wie sieht es im Studio aus und schalte alles ab?",
        "Und im Studio nicht?",
        "Wie sieht's im Studio aus aus?",
        "Und im Studio 2?",
    ],
)
async def test_unresolved_scope_stays_local(installed, line):
    rt, _, log, ask = await home(installed)
    req = server(rt)
    await ask(BASE)
    out = await ask(line)
    assert not any(
        w in out for w in ("Violett", "Rosenrot", "Nebel", "Mond", "eingeschaltet", "ausgeschaltet")
    ), out
    assert not log and not req.called and not rt.paid.answer.called
    assert not session(installed).ids and not session(installed).pending


@pytest.mark.parametrize(
    "mode", ["rename", "delete", "recreate", "aliases", "opt", "expiry", "stop", "other_chat"]
)
async def test_no_reuse_across_change(installed, mode):
    rt, _, log, ask = await home(installed)
    h, _, owner = installed
    reg = ar.async_get(h)
    area = reg.async_get_area_by_name("Küche")
    await ask(BASE)
    if mode == "rename":
        reg.async_update(area.id, name="Speisekammer")
    elif mode in ("delete", "recreate"):
        reg.async_delete(area.id)
        if mode == "recreate":
            reg.async_get_or_create("Küche")
    elif mode == "aliases":
        reg.async_update(area.id, aliases={"Essraum"})
    elif mode == "opt":
        await opt(rt, owner, False)
    elif mode == "expiry":
        session(installed).updated -= 1900
    elif mode == "stop":
        await ask("Stopp")
    cid = "separat" if mode == "other_chat" else "chat14"
    out = await ask("Welche sind das?", cid)
    assert not any(x in out for x in ("Violett", "Rosenrot", "Nebel", "Mond")), out
    assert not log and not session(installed, cid).ids


async def test_ambiguous_named_area(installed):
    rt, _, log, ask = await home(installed)
    reg = ar.async_get(rt.hass)
    for name in ("Studio", "Wohnzimmer"):
        area = reg.async_get_area_by_name(name)
        reg.async_update(area.id, aliases={"Wohnbereich"})
    req = server(rt)
    await ask(BASE)
    out = await ask("Wie sieht es im Wohnbereich aus?")
    assert "Gerätegruppe" in out and "Rosenrot" not in out and "Nebel" not in out
    assert not req.called and not log


async def test_alias_spaces_after_twenty_pairs(installed):
    rt, _, log, ask = await home(installed)
    reg = ar.async_get(rt.hass)
    reg.async_update(reg.async_get_area_by_name("Studio").id, aliases={"Atelier West"})
    # The fixture must start with the actual alias in the HA snapshot.
    await rt.catalog.rebuild()
    req = server(rt)
    assert "Violett" in await ask("Welche Lichter sind in der Küche an?")
    for i in range(26):
        line = "Und im Atelier West?" if i % 2 == 0 else "Und in der Küche?"
        out = await ask(line)
        assert ("Nebel" if i % 2 == 0 else "Violett") in out, out
    assert session(installed).turns <= 20 and not log and not req.called


@pytest.mark.parametrize(
    "line,want,hidden",
    [
        ("Wie veile Lampen sind im Studio aus?", "ausgeschaltet", "Mond"),
        ("Wie viele Lampen sind in der Küche an?", "eingeschaltet", "Violett"),
        ("Welchhe Lichter sind im Studio aus?", "Mond", "Nebel"),
        ("Welche Lüftre in der Küche laufen grade?", "fehlt", "Brise"),
        ("Zeig mir welche Fenster im Büro ofen sind", "Fenster rechts", "Fenster links"),
        ("Mich würde interessieren ob im Studio Lüfter laufen", "eingeschaltet", "Brise"),
        ("Im Studio würde mich interessieren ob noch Lüfter laufen", "eingeschaltet", "Brise"),
        ("Steht im Büro noch irgendein Fenster auf?", "offen", "Fenster rechts"),
    ],
)
async def test_closed_read_slots(installed, line, want, hidden):
    rt, _, log, ask = await home(installed)
    req = server(rt)
    reply = await ask(line)
    assert want in reply and hidden not in reply, reply
    assert not log and not req.called and not rt.paid.answer.called


async def test_real_oven_is_not_a_state(installed):
    rt, _, log, ask = await home(installed)
    create(rt.hass, "switch", "oven", "Ofen", "Büro", value="on")
    await rt.catalog.rebuild()
    req = server(rt)
    out = await ask("Verrate mir welche Fenster im Büro ofen sind?")
    assert "Gerätegruppe" in out and "Fenster rechts" not in out and not req.called and not log


@pytest.mark.parametrize(
    "line,operation,metric,state,want,hidden",
    [
        (
            "Hast du eine Übersicht welche Lüfter im Studio gerade laufen?",
            "list",
            "fan",
            "on",
            "Brise",
            "Nebel",
        ),
        (
            "Ich bräuchte die Anzahl der leuchtenden Lampen in der Küche",
            "count",
            "light",
            "on",
            "eingeschaltet",
            "Violett",
        ),
        ("Im Studio, was brennt da noch an Lampen?", "list", "light", "on", "Nebel", "Mond"),
        ("Weißt du ob im Studio noch Ventilatoren laufen?", "any", "fan", "on", "eingeschaltet", "Brise"),
        (
            "Hast du eine Liste der geschlossenen Fenster im Büro?",
            "list",
            "window",
            "closed",
            "Fenster links",
            "Fenster rechts",
        ),
    ],
)
async def test_masked_only(installed, line, operation, metric, state, want, hidden):
    rt, key, log, ask = await home(installed)
    req = server(rt, selection(document(operation, metric, state)))
    out = await ask(line)
    assert want in out and hidden not in out and not log, out
    assert req.await_count == 1 and not rt.paid.answer.called
    payload = req.await_args.args[3]
    assert set(json.loads(payload["messages"][-1]["content"])) == {"utterance", "allowed"}
    assert "raum" in json.loads(payload["messages"][-1]["content"])["utterance"]
    assert not any(
        w in str(payload).lower()
        for w in (
            "küche",
            "kueche",
            "studio",
            "buero",
            "büro",
            "brise",
            "violett",
            "nebel",
            installed[2].id,
            key,
        )
    )
    assert "tools" not in payload and not session(installed).ids


@pytest.mark.parametrize("mode", ["alias", "replace", "move"])
async def test_area_changed_during_interpretation(installed, mode):
    rt, _, log, ask = await home(installed)
    reg = ar.async_get(rt.hass)
    room = reg.async_get_area_by_name("Küche")
    req = server(rt)

    async def delayed(*_):
        if mode == "alias":
            reg.async_update(room.id, aliases={"Kochraum"})
        elif mode == "replace":
            reg.async_delete(room.id)
            reg.async_get_or_create("Küche")
        else:
            reg.async_update(reg.async_get_area_by_name("Studio").id, aliases={"Küche"})
        return selection(document())

    req.side_effect = delayed
    reply = await ask(LIST)
    assert req.await_count == 1 and not session(installed).kind
    assert "Violett" not in reply and "Nebel" not in reply and not log, reply


@pytest.mark.parametrize(
    "line",
    [
        "Kannst du herausfinden ob im Studio Lampen ununterbrochen laufen?",
        "Sag mal welche Lüfter im Studio für jemanden arbeiten?",
        "Hast du die Anzahl der eingeschalteten Lampen im Wohnzimer?",
        "Welche Lampen sind im Raum an?",
        "Wie viele Lampen sind im Studio und in der Küche an?",
        "Wie viele Lampen sind im Studio außer Nebel an?",
        "Welche Lampen sind im Studio nicht aktiv?",
        "Welche Lampen sind im Studio an und aus?",
        "Welche Lampen sind im Studio West an?",
        "Wie viele Fenster sind im Büro möglichweise gar nicht zu?",
        "Wie viele Lampen sind in der Küche an und schalte die im Studio aus?",
    ],
)
async def test_limit_unresolved_reads(installed, line):
    rt, _, log, ask = await home(installed)
    req = server(rt, selection(document()))
    reply = await ask(line)
    assert not log and not req.called and not rt.paid.answer.called
    assert not any(
        k in reply
        for k in (
            "Violett",
            "Rosenrot",
            "Nebel",
            "Mond",
            "eingeschaltet",
            "ausgeschaltet",
            "Fenster rechts",
        )
    ), reply


@pytest.mark.parametrize(
    "line",
    [
        "Wie veile Lampen sollen im Studio angehen?",
        "Wenn ich frage welche Lampen im Studio an sind",
        "Würde ich die Lampen im Studio einschalten?",
        "Sag welche Lampen in der Küche an sind und im Studio aus",
        "Sage welche Schalter im Studio morgen aktiv sein werden",
        "Wie viele Lampen im Studio wären an wenn ich da bin?",
        "Welche Lampen sind nicht im Studio an?",
        "Würde mich interessieren ob die Lüfter im Studio laufen oder stehen",
        "Schalte die Lampen im Studio an",
        "Welche Lampen im Studio sind ohne Nebel an?",
    ],
)
async def test_no_new_authority(installed, line):
    await home(installed)
    assert household.group_hint(installed[0], clean(line)) is None


@pytest.mark.parametrize(
    "line",
    [
        "Leuchtet das Fensterlicht gerade no ch?",
        "Hey Friday, Leuchtet das Fensterlicht dnen no ch?",
        "Brennt das Fensterlicht no ch?",
    ],
)
async def test_split_final_read_particle(installed, line):
    from test_v023_dialog import lit

    rt, _, calls, ask = await lit(installed)
    out = await ask(line)
    assert "eingeschaltet" in out and "Fensterlicht" in out and not calls and not rt.provider.calls, out


@pytest.mark.parametrize(
    "line",
    [
        "Mach das Fensterlicht no ch aus",
        "Schalte das Fensterlicht no ch an",
        "No ch das Fensterlicht an",
        "Knips das Fensterlicht no aus",
        "Mach das Fensterlicht nicht aus",
        "Leuchtet das Fensterlicht no ch und schalte es aus?",
    ],
)
async def test_split_particle_cannot_authorize(installed, line):
    from test_v023_dialog import lit

    _, _, calls, ask = await lit(installed)
    await ask(line)
    await ask("Ja")
    assert not calls


@pytest.mark.parametrize(
    "line",
    [
        "Hey Friday, Kannst du das Fensterlicht doch bittte einnschalten?",
        "Könntest du das Fensterlicht doch mal amachen?",
        "Kannst du das Fensterlicht bitte auusmachen?",
        "Könntest du das Fensterlicht jetzt asschalten?",
        "Kannst du das Fensterlicht für mich asmachen?",
    ],
)
async def test_unclear_prefix_never_becomes_a_permission_error(installed, line):
    from test_v023_dialog import lit

    rt, key, calls, ask = await lit(installed)
    request = server(rt)
    rt.hass.states.async_set(key, "off", dict(rt.hass.states.get(key).attributes))
    out = await ask(line)
    assert "an oder aus" in out and "Freigabe" not in out, out
    assert not calls and not request.called and not session(installed).pending
    await ask("Ja")
    assert not calls
    await ask("Schalte das Fensterlicht ein")
    assert len(calls) == 1 and calls[0][:2] == ("turn_on", key)


async def test_live_area_refresh(installed):
    import asyncio

    rt, _, log, ask = await home(installed)
    req = server(rt)
    reg = ar.async_get(rt.hass)
    assert "Nebel" in await ask("Welche Lampen sind im Studio an?")
    reg.async_update(reg.async_get_area_by_name("Studio").id, aliases={"Atelier West"})
    # The old conversation must not silently cross a metadata change.
    out = await ask("Wie viele davon?")
    assert "Nebel" not in out and "eingeschaltet" not in out, out
    # Observe the normal HA rebuild. No production call waits on this test.
    async with asyncio.timeout(4):
        while rt.catalog.live("light.b") != rt.catalog.items.get("light.b"):
            await asyncio.sleep(0.025)
    assert "Violett" in await ask("Welche Lampen sind in der Küche an?")
    assert "Nebel" in await ask("Und im Atelier West?")
    assert not log and not req.called


@pytest.mark.parametrize(
    "line",
    [
        "Welche Lampen sind im Raum an?",
        "Welche Lampen sind im Haus im Raum an?",
        "Welche Lampen sind in der an?",
        "Welche Lampen sind im gerade an?",
        "Welche Lampen sind in der Wohnung im Haus an?",
    ],
)
async def test_explicit_incomplete_scope_never_global(installed, line):
    rt, _, log, ask = await home(installed)
    req = server(rt)
    assert household.parse(rt.hass, clean(line)) is None
    out = await ask(line)
    assert "Gerätegruppe" in out and "Rosenrot" not in out and not req.called and not log, out
