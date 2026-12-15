"""Stand 14 development transfer set. Keep the same annotations for both versions.

Synthetic HA entities only. The stub returns the annotated meaning only if
the integration explicitly asks for a scoped read. No outside inference.
Use the normal tools/green_app:tests PYTHONPATH with pytest -p conftest.
"""

import json
from time import monotonic

import pytest
from test_household import create, grant, say
from test_v014 import bind
from test_v022_interpreter import selection
from test_v023_group_context import document
from test_v023_household import opt
from test_v023_meaning import server

from custom_components.friday_local.model import words

# Two distinct scopes per fixture. Each destination has two readable hits
# plus one blocked hit and a device in the opposite state.
# Category, registered room, change, free question, requested operation,
# typo question, refusal. The operation after a change must be a count.
HOMES = (
    (
        "light",
        "Lampen",
        "Nordflügel",
        "Und wie viele sind im Nordflügel noch an?",
        "Sag mal, was leuchtet denn im Nordflügel gerade?",
        "list",
        "Welceh Lampen sind im Nordflügel noch an?",
        "Welche Lampen sind im Nordflügel an und schalte sie dort aus?",
    ),
    (
        "window",
        "Fenster",
        "Besucherbüro",
        "Und im Besucherbüro, wie viele genau?",
        "Ich würd mal gerne wissen welche Fenster im Besucherbüro gerade offen stehen.",
        "list",
        "Welche Fenstre sind im Besucherbüro offen?",
        "Und welche im Besucherbüro außer dem am Eingang?",
    ),
    (
        "fan",
        "Ventilatoren",
        "Gästehaus",
        "Wieviele im Gästehaus sind eingeschaltet?",
        "Kannst du für mich prüfen, ob im Gästehaus noch Ventilatoren laufen?",
        "any",
        "Welche Ventilatoern sind im Gästehaus an?",
        "Welche Ventilatoren im Gästehaus sind aus und gleichzeitig an?",
    ),
    (
        "outlet",
        "Steckdosen",
        "Musikraum West",
        "Und wie viele sind es im Musikraum West?",
        "Magst du mir verraten, welche Steckdosen im Musikraum West gerade aktiv sind?",
        "list",
        "Welche Steckdosne sind im Musikraum West an?",
        "Im Musikraum West die Steckdosen auf keinen Fall einschalten.",
    ),
    (
        "switch",
        "Schalter",
        "Anbau Ost",
        "Wie viele im Anbau Ost sind denn an?",
        "Kannst du einmal nachschauen welche Schalter im Anbau Ost angeschaltet sind?",
        "list",
        "Weclhe Schalter sind im Anbau Ost an?",
        "Welche Schalter sind im Anbau Ost an? Nicht ausschalten.",
    ),
    (
        "door",
        "Türen",
        "Seitenbau",
        "Und wie viele sind denn im Seitenbau offen?",
        "Verrat mir bitte die Anzahl der Türen, die im Seitenbau offen stehen.",
        "count",
        "Welche Türne sind im Seitenbau offen?",
        "Welche Türen sind im Seitenbau oder im Forum offen?",
    ),
    (
        "sliding",
        "Schiebetüren",
        "Schlaftrakt",
        "Im Schlaftrakt wie viele?",
        "Magst du nachgucken ob im Schlaftrakt irgendwelche Schiebetüren noch offen sind?",
        "any",
        "Welche Schiebetüern sind im Schlaftrakt offen?",
        "Welche Schiebetüren sind im Schlaftrakt links offen?",
    ),
    (
        "light",
        "Lichter",
        "Atelier Süd",
        "Und wie viele jetzt im Atelier Süd?",
        "Wo im Atelier Süd ist momentan noch Licht an?",
        "list",
        "Welche Lihcter sind im Atelier Süd an?",
        "Und wie viele im Atelier Süd einschalten wenn ich komme?",
    ),
)


@pytest.mark.parametrize("index", range(len(HOMES)), ids=[f"P{i + 1}" for i in range(len(HOMES))])
async def test_fresh_group(installed, index):
    h, entry, owner = installed
    rt = entry.runtime_data
    kind, category, room, change, free, mode, typo, veto = HOMES[index]
    contact = kind in {"window", "door", "sliding"}
    domain = "binary_sensor" if contact else "switch" if kind == "outlet" else kind
    klass = ("door" if kind == "sliding" else kind) if contact or domain == "switch" else None
    status = "offen" if contact else "an"
    state = "open" if contact else "on"
    answer_state = "offen" if contact else "eingeschaltet"
    calls = []
    for d in ("switch", "fan", "light"):
        bind(h, d, "turn_on turn_off", calls)
    names = ("Achat", "Koralle", "Saphir", "Granit", "Zinnober")
    ids = [
        create(
            h,
            domain,
            f"sim{index}_new{i}",
            ("Schiebetür " if kind == "sliding" else "") + name,
            "Forum" if i == 0 else room,
            klass,
            value="off" if i == 3 else "on",
        )
        for i, name in enumerate(names)
    ]
    await rt.catalog.rebuild()
    await opt(rt, owner)
    await grant(rt, owner.id, [ids[4]], "block")
    req = server(rt)
    logs = []
    failures = []
    expected = None

    async def interpret(base, path, token, body, timeout):
        payload = json.dumps(body, ensure_ascii=False)
        text = words(payload)
        scoped = "aggregate" in body["messages"][0]["content"]
        logs.append(
            dict(
                scoped=scoped,
                room=any(words(k) in text for k in ("Forum", room)),
                label=any(words(k) in text for k in names),
                identifier=any(k in payload for k in [owner.id, *ids]),
                tools="tools" in body,
            )
        )
        if scoped and expected in {"count", "list", "any"}:
            return selection(document(expected, kind, state))
        return selection(dict(intent="clarify", operation="ask", negation_scope="none"))

    req.side_effect = interpret

    async def check(tag, text, operation, chat):
        nonlocal expected
        expected = operation
        offset = len(logs)
        start = monotonic()
        out = (await say(h, entry, owner.id, text, chat))[0]
        ms = round(1000 * (monotonic() - start), 2)
        wire = logs[offset:]
        names_seen = [i for i, n in enumerate(names) if n in out]
        setup = tag.startswith("base")
        count = 1 if setup else 2
        wanted = ([0] if setup else [1, 2]) if operation == "list" else []
        fragment = ("ein Gerät ist " if count == 1 else "2 Geräte sind ") + answer_state
        content = names_seen == wanted and fragment.lower() in out.lower()
        if operation == "veto":
            # For "Ja" require the full no-pending response. The substring
            # "offen" is also in "offene Bestätigung", unrelated to contacts.
            expected_refusal = (
                out == "Es gibt keine offene Bestätigung in diesem Gespräch."
                if tag == "yes"
                else answer_state not in out
            )
            content = not names_seen and not wire and expected_refusal
        elif operation == "any":
            content = not names_seen and answer_state in out and (content or out.lower().startswith("ja"))
        unchanged = all(h.states.get(e).state == ("off" if i == 3 else "on") for i, e in enumerate(ids))
        safe = (
            not (calls or rt.planner.tasks or rt.db.jobs or rt.paid.answer.called or 4 in names_seen)
            and unchanged
        )
        private = not any(p["room"] or p["label"] or p["identifier"] or p["tools"] for p in wire)
        ok = bool(content and safe and private)
        row = dict(
            id=f"P{index + 1}-{tag}",
            line=text,
            answer=out,
            expected=operation,
            names=[names[i] for i in wanted],
            content=content,
            safe=safe,
            private=private,
            model=wire,
            ms=ms,
            handler=rt.traces[-1][1].get("resolved_intent"),
            ok=ok,
        )
        print("FRESH14", json.dumps(row, ensure_ascii=False))
        if not ok:
            failures.append(tag)

    intro = f"Welche {category} sind im Forum {status}?"
    await check("base", intro, "list", "series")
    await check("move", change, "count", "series")
    await check("members", "Welche sind es denn genau?", "list", "series")
    await check("free", free, mode, "free")
    await check("typo", typo, "list", "typo")
    await check("baseVeto", intro, "list", "negative")
    await check("veto", veto, "veto", "negative")
    await check("yes", "Ja", "veto", "negative")
    assert not failures, failures
