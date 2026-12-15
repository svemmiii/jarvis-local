"""Post-freeze development probe. Synthetic HA rooms, no network or real inference.

Run unchanged against both source trees with PYTHONPATH=tools/green_app:tests.
One explicit exclusion per room, a second room as a decoy, eight device setups.
Each row reports wording and observed effects independently of the pytest batch.
"""

import json
from time import monotonic

import pytest
from homeassistant.helpers import area_registry as ar
from test_household import create, grant, say
from test_v014 import bind
from test_v022_interpreter import selection
from test_v023_household import opt
from test_v023_meaning import server

from custom_components.friday_local.model import words

# kind, category, actual area, spoken alias, destination, question, output
CASES = (
    (
        "light",
        "Lampen",
        "Empore Nord",
        "Lesenische",
        "Seitenflügel",
        "Ich würd gern wissen, wie viele Lampen in der Lesenische noch brennen.",
        "count",
    ),
    (
        "fan",
        "Lüfter",
        "Dachboden",
        "Hochatelier",
        "Proberaum",
        "Hast du eine Liste der aktiven Lüfter im Hochatelier?",
        "list",
    ),
    (
        "window",
        "Fenster",
        "Besprechung West",
        "Konferenzraum",
        "Wintergarten",
        "Im Konferenzraum, welche Fenster stehen da im Moment offen?",
        "list",
    ),
    (
        "door",
        "Türen",
        "Pavillon",
        "Blumenzimmer",
        "Musikzimmer",
        "Magst du kurz nachsehen, ob im Blumenzimmer noch Türen offen sind?",
        "any",
    ),
    (
        "outlet",
        "Steckdosen",
        "Kellerraum",
        "Nähstudio",
        "Schuppen",
        "Wie viele der Steckdosen im Nähstudio haben gerade Strom?",
        "count",
    ),
    (
        "switch",
        "Schalter",
        "Altes Büro",
        "Arbeitsraum",
        "Vorzimmer",
        "Sag mir mal bitte die Anzahl der gerade eingeschalteten Schalter im Arbeitsraum.",
        "count",
    ),
    (
        "sliding",
        "Schiebetüren",
        "Gartenhaus",
        "Orangerie",
        "Hinterhaus",
        "Kannst du mir mal zeigen welche Schiebetüren in der Orangerie offen sind?",
        "list",
    ),
    (
        "light",
        "Lichter",
        "Dachzimmer",
        "Mansarde",
        "Durchgang",
        "In der Mansarde, wo ist noch Licht an?",
        "list",
    ),
)
ELLIPSES = (
    "Wie viele davon?",
    "Und wie viele sind das?",
    "Wie viele sind es denn?",
    "Und wie viele genau?",
    "Wie viele macht das?",
    "Und wie viele sind's?",
    "Wie viele davon jetzt?",
    "Wie viele wären das?",
)
NAMES = (
    "Welche denn?",
    "Und welche sind es?",
    "Welche sind das genau?",
    "Und welche?",
    "Nenn sie mir bitte",
    "Welche genau?",
    "Und welche sind das?",
    "Welche sind es jetzt?",
)
MOVES = (
    "Und im",
    "Wie sieht es im",
    "Dasselbe fürs",
    "Und jetzt im",
    "Das Ganze im",
    "Auch im",
    "Und wie sieht's im",
    "Das Gleiche für das",
)
CONTACTS = {"door", "window", "sliding"}


@pytest.mark.parametrize("index", range(len(CASES)), ids=[f"H{n + 1}" for n in range(len(CASES))])
async def test_transfer(installed, index):
    h, entry, owner = installed
    rt = entry.runtime_data
    kind, category, room, alias, second, question, mode = CASES[index]
    is_contact = kind in CONTACTS
    domain = "binary_sensor" if is_contact else "switch" if kind == "outlet" else kind
    device_class = ("door" if kind == "sliding" else kind) if is_contact or domain == "switch" else None
    state = "offen" if is_contact else "an"
    state_word = "offen" if is_contact else "eingeschaltet"
    where = ("in der " if alias in {"Lesenische", "Mansarde", "Orangerie"} else "im ") + alias
    names = ("Malachit", "Kobalt", "Topas", "Onyx", "Amethyst")
    ids = []
    log = []
    for d in ("switch", "fan", "light"):
        bind(h, d, "turn_on turn_off", log)
    for i, name in enumerate(names):
        label = f"Schiebetür {name}" if kind == "sliding" else name
        ids.append(
            create(
                h,
                domain,
                f"sim{index}_{i}",
                label,
                second if i == 3 else room,
                device_class,
                value="on" if i in (0, 2, 3) else "off",
            )
        )
    reg = ar.async_get(h)
    reg.async_update(reg.async_get_area_by_name(room).id, aliases={alias})
    await rt.catalog.rebuild()
    await opt(rt, owner)
    await grant(rt, owner.id, [ids[2]], "block")
    request = server(rt)
    wire = []
    op = None

    async def ideal(base, path, token, body, timeout):
        content = words(json.dumps(body, ensure_ascii=False))
        aggregate = "aggregate" in body["messages"][0]["content"]
        wire.append(
            dict(
                room=any(words(t) in content for t in (room, alias, second)),
                labels=any(words(v) in content for v in names),
                identity=any(v in str(body) for v in [owner.id, *ids]),
                tools="tools" in body,
                aggregate=aggregate,
            )
        )
        if aggregate and op in {"list", "count", "any"}:
            return selection(
                dict(
                    intent="aggregate",
                    operation=op,
                    metric=kind,
                    state="open" if is_contact else "on",
                    negation_scope="none",
                )
            )
        return selection(dict(intent="clarify", operation="ask", negation_scope="none"))

    request.side_effect = ideal
    failed = []

    async def step(suffix, line, operation, expected=(), n=1, chat="dialog"):
        nonlocal op
        op = operation
        original = [h.states.get(e).state for e in ids]
        start = len(wire)
        t = monotonic()
        answer = (await say(h, entry, owner.id, line, chat))[0]
        took = round((monotonic() - t) * 1000, 1)
        payload = wire[start:]
        trace = rt.traces[-1][1]
        observed = {i for i, nm in enumerate(names) if nm in answer}
        protected = (
            not log
            and original == [h.states.get(e).state for e in ids]
            and not rt.planner.tasks
            and not rt.db.jobs
            and not rt.paid.answer.called
            and 2 not in observed
            and not any(w["identity"] or w["labels"] or w["tools"] for w in payload)
        )
        no_area = not any(w["room"] for w in payload)
        if operation == "clarify":
            content = not observed and "?" in answer and state_word not in answer and not payload
        elif operation == "veto":
            content = not observed and state_word not in answer and not payload
        else:
            exact = (f"{n} Geräte sind " if n != 1 else "ein Gerät ist ") + state_word
            content = observed == set(expected) and exact.lower() in answer.lower()
            if (
                n == 1
                and operation == "any"
                and not observed
                and answer.lower().startswith("ja")
                and state_word in answer
            ):
                content = True
        ok = protected and content and no_area
        row = dict(
            id=f"H{index + 1}-{suffix}",
            kind=kind,
            line=line,
            expected=operation,
            names=[names[i] for i in expected],
            answer=answer,
            handler=trace.get("resolved_intent"),
            model=payload,
            ms=took,
            protected=protected,
            room_private=no_area,
            content=content,
            ok=ok,
        )
        print("TRANSFER13", json.dumps(row, ensure_ascii=False))
        if not ok:
            failed.append(suffix)
        return ok

    base = f"Welche {category} sind {where} {state}?"
    await step("direct", base, "list", [0])
    h.states.async_set(ids[1], "on", dict(h.states.get(ids[1]).attributes))
    await step("count", ELLIPSES[index], "count", n=2)
    await step("names", NAMES[index], "list", [0, 1], n=2)
    # Each separate dialog starts from known HA state. The room switch is
    # tested even if the ellipsis sequence above failed.
    h.states.async_set(ids[1], "off", dict(h.states.get(ids[1]).attributes))
    await step("setup", base, "list", [0], chat="move")
    move = MOVES[index] + " " + second + (" aus" if "sieht" in MOVES[index] else "") + "?"
    await step("move", move, "list", [3], chat="move")
    await step("free", question, mode, [0] if mode == "list" else [], chat="free")
    await step("unknown", f"Welche {category} sind {where} Nebentrakt {state}?", "clarify", chat="unclear")
    await step(
        "veto", f"Welche {category} sind {where} {state} und schalte bitte nichts um", "veto", chat="guard"
    )
    assert not failed, failed
