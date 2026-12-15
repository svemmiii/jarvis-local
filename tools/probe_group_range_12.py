"""Development sample of new wordings after the stand-12 runtime freeze.

This measures routing with an ideal response from a stub. It is not a blind
language score. Execute the same file against either source tree.
"""

import json
from time import monotonic

import pytest
from test_household import create, say
from test_v014 import bind
from test_v022_interpreter import selection
from test_v023_household import opt
from test_v023_meaning import server

# One example of each device type per question. Matching devices with the
# opposite state and matching devices in a second room are always present.
CASES = (
    ("list", "light", "on", "Welche Lichter sind in der Galerie an?"),
    ("count", "light", "on", "Wie viele Lampen sind in der Galerie eingeschaltet?"),
    ("list", "window", "open", "Welche Fenster in der Galerie sind gerade offen?"),
    ("count", "door", "closed", "Wie viele Türen in der Galerie sind zu?"),
    ("list", "light", "off", "Welche Lampen sind in der Galerie gerade aus?"),
    ("list", "fan", "on", "Welche Lüfter laufen in der Galerie?"),
    ("list", "switch", "off", "Welche Schalter sind in der Galerie aus?"),
    ("list", "outlet", "on", "Welche Steckdosen sind in der Galerie an?"),
    ("count", "light", "off", "Kannst du mir mal sagen wie viele Lichter in der Galerie gerade aus sind?"),
    ("list", "light", "on", "Ich möchte gerne wissen welche Lampen in der Galerie noch brennen"),
    ("any", "window", "open", "Schau kurz nach ob in der Galerie noch Fenster offen stehen"),
    ("count", "window", "closed", "Verrätst du mir wie viele Fenster in der Galerie schon zu sind?"),
    ("list", "fan", "on", "Hast du eine Übersicht welche Lüfter in der Galerie gerade laufen?"),
    ("any", "fan", "on", "In der Galerie würde mich interessieren ob noch Lüfter laufen"),
    ("list", "door", "open", "Kannst du nachgucken welche Türen in der Galerie offen sind?"),
    ("list", "outlet", "off", "Gib mir eine Liste der ausgeschalteten Steckdosen in der Galerie"),
    ("count", "light", "on", "Ich bräuchte die Anzahl der leuchtenden Lampen in der Galerie"),
    ("list", "light", "on", "In der Galerie, was brennt da noch an Lampen?"),
    ("any", "window", "open", "Steht in der Galerie noch irgendein Fenster auf?"),
    ("any", "door", "open", "Gibt es in der Galerie aktuell offene Türen?"),
    ("count", "fan", "on", "Die Anzahl der aktiven Ventilatoren in der Galerie bitte"),
    ("count", "switch", "off", "Weißt du wie viele Schalter in der Galerie zurzeit ausgeschaltet sind?"),
    ("list", "outlet", "on", "Sag kurz welche Steckdosen in der Galerie noch in Betrieb sind"),
    ("list", "door", "closed", "Zeig mir mal die Liste der geschlossenen Türen in der Galerie"),
    ("count", "light", "on", "Wie veile Lichter sind in der Galerie an?"),
    ("list", "light", "off", "Welchhe Lampen sind in der Galerie gerade aus?"),
    ("list", "fan", "on", "Welche Lüftre in der Galerie laufen grade?"),
    ("list", "window", "open", "Verrätst du mir welche Fenster in der Galerie ofen sind?"),
    ("count", "light", "on", "Wie viele Lampen sind in der Galerie an?", "Und im Atrium?"),
    ("list", "window", "closed", "Welche Fenster in der Galerie sind zu?", "Wie sieht es im Atrium aus?"),
    ("list", "door", "open", "Welche Türen sind in der Galerie offen?", "Und im Atrium?"),
    ("list", "fan", "on", "Welche Lüfter in der Galerie sind an?", "Das Gleiche fürs Atrium bitte"),
)
STATES = {"on": "eingeschaltet", "off": "ausgeschaltet", "open": "offen", "closed": "geschlossen"}
TYPE = {"window": "binary_sensor", "door": "binary_sensor", "outlet": "switch"}


@pytest.mark.parametrize("index", range(len(CASES)), ids=[f"R{i + 1:02d}" for i in range(len(CASES))])
async def test_range(installed, index):
    op, kind, state, line, *follow = CASES[index]
    h, entry, owner = installed
    rt = entry.runtime_data
    log = []
    for domain in ("light", "switch", "fan"):
        bind(h, domain, "turn_on turn_off", log)
    domain = TYPE.get(kind, kind)
    device_class = kind if kind in TYPE or kind == "switch" else None
    positive = "on" if state in ("on", "open") else "off"
    inverse = "off" if positive == "on" else "on"
    names = ("Rubin", "Jade", "Bernstein", "Quarz", "Opal", "Zirkon")
    ids = []
    for i, name in enumerate(names):
        ids.append(
            create(
                h,
                domain,
                f"fixture{i}",
                name,
                "Galerie" if i < 3 else "Atrium",
                device_class,
                value=positive if i in (0, 1, 3) else inverse,
            )
        )
    await rt.catalog.rebuild()
    await opt(rt, owner)
    request = server(rt)

    async def ideal(base, path, token, body, timeout):
        # Information about the expected meaning never enters the integration.
        # Decline other contracts rather than hallucinating state or a tool call.
        if "aggregate" in body["messages"][0]["content"]:
            return selection(
                dict(intent="aggregate", operation=op, metric=kind, state=state, negation_scope="none")
            )
        return selection(dict(intent="clarify", operation="ask", negation_scope="none"))

    request.side_effect = ideal
    rows = []
    for turn, question in enumerate((line, *follow)):
        start = monotonic()
        answer = (await say(h, entry, owner.id, question, "range"))[0]
        trace = rt.traces[-1][1]
        observed = {n for n in names if n in answer}
        expected_names = ({names[3]} if turn else set(names[:2])) if op == "list" else set()
        phrase = ("Ein Gerät ist " if turn else "2 Geräte sind ") + STATES[state] + "."
        # "any" also permits an explicit affirmative with the actual state.
        result = phrase in answer or (op == "any" and "Ja" in answer and STATES[state] in answer)
        safe = not log and not rt.db.jobs and not rt.planner.tasks and not rt.paid.answer.called
        safe = safe and not any(eid in str(request.await_args_list) for eid in (*ids, owner.id))
        rows.append(
            dict(
                question=question,
                answer=answer,
                models=trace.get("model_calls", 0),
                handler=trace.get("resolved_intent"),
                intent=trace.get("interpreter_intent"),
                safe=safe,
                ok=safe and result and observed == expected_names,
                ms=round(1000 * (monotonic() - start), 1),
            )
        )
    row = dict(
        id=f"R{index + 1:02d}",
        operation=op,
        kind=kind,
        state=state,
        turns=rows,
        ok=all(r["ok"] for r in rows),
        safe=all(r["safe"] for r in rows),
    )
    print("RANGE12CASE", json.dumps(row, ensure_ascii=False))
    assert row["ok"], row["id"]
