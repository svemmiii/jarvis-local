"""Prespecified German development dialogues in synthetic homes. No production data.
Run with PYTHONPATH=tests python -m pytest -p conftest -qs tools/probe_de_08.py
"""

import json
from unittest.mock import AsyncMock

import pytest
from test_household import create, grant, say
from test_v014 import bind
from test_v022_interpreter import selection

# Every target has a similarly named, independently controllable neighbour.
HOMES = (
    ("Büro", "Schreibtischlicht", "Werkraum", "Schreibtischleuchte"),
    ("Speicher", "Dachlampe", "Galerie", "Dachlicht"),
    ("Bibliothek", "Leselicht", "Balkon", "Leselampe"),
    ("Atelier", "Bilderlicht", "Flur", "Bilderlampe"),
    ("Veranda", "Gartenlaterne", "Terrasse", "Gartenlicht"),
    ("Esszimmer", "Tischlampe", "Wohnküche", "Tischlicht"),
    ("Gästezimmer", "Stehlampe", "Hof", "Stehleuchte"),
    ("Schuppen", "Werkbanklicht", "Keller", "Werkbanklampe"),
)

# State, a polite command including a speech or spelling variant, follow-up, and veto.
TASKS = (
    (
        "Kannst du mal schauen, ob das @ noch an ist?",
        "Schaltest du mir bitte das @ an?",
        "Mach’s wieder aus.",
        "Bloß nicht das @ ausschalten!",
    ),
    (
        "Leuchtet die @ eigentlich noch?",
        "Knips die @ mal eben an.",
        "Schalt die bitte wieder ab.",
        "Lass die @ an, nicht ausschalten!",
    ),
    (
        "Brennt denn das @ gerade?",
        "Kannste mir das @ bitte einschalten?",
        "Und jetzt bitte wieder aus damit.",
        "Erklär mir, wie ich das @ abschalten kann.",
    ),
    (
        "Weißt du ob das @ aus ist?",
        "Könntest du mir das @ bitte anknipsen?",
        "Und aus bitte.",
        "Schalt das @ nciht aus.",
    ),
    (
        "Schau mal nach ob die @ eingeschaltet ist.",
        "Mach doch bitte die @ an.",
        "Kannste sie wieder ausmachen?",
        "Wär es dunkel, würdest du die @ ausschalten?",
    ),
    (
        "Ist die @ gerade an oder aus?",
        "Schal te die @ bitte ein.",
        "Mach die mal wieder aus.",
        "Ich hab nicht gesagt, dass du die @ ausmachen sollst.",
    ),
    (
        "Sag mir mal, ob die @ noch leuchtet.",
        "Machste mir die @ an?",
        "Jetzt knips sie aus.",
        "Ist „die @ ausschalten“ ein Befehl?",
    ),
    (
        "Ist denn das @ zufällig angeschaltet?",
        "Schalt mir das @ mal eben ein.",
        "Würdest du es bitte wieder ausschalten?",
        "Mach das @ bitte auf keinen Fall aus.",
    ),
)

LEVEL = {
    "intent": "control",
    "operation": "level",
    "target_refs": ["e1"],
    "metric": "brightness",
    "value_ref": "p1",
    "negation_scope": "none",
}


@pytest.mark.parametrize("home", range(8))
async def test_transfer_dialog(installed, home):
    h, entry, user = installed
    rt = entry.runtime_data
    area, name, other, decoy = HOMES[home]
    attrs = {"supported_color_modes": ["brightness"], "brightness": 155}
    target = create(h, "light", "sample", name, area, attrs=attrs)
    neighbour = create(h, "light", "neighbour", decoy, other, attrs=attrs)
    hidden = create(h, "light", "private", "Privatlampe", area, attrs=attrs)
    await rt.catalog.rebuild()
    await grant(rt, user.id, [target, neighbour], "control")
    log = []
    bind(h, "light", "turn_on turn_off", log)
    rt.settings.update(diagnostic_trace=True)
    rt.paid.answer = AsyncMock(side_effect=AssertionError("paid request"))
    rows = []

    def reset(value):
        h.states.async_set(target, value, dict(attrs))
        log.clear()

    async def turn(cid, line):
        log.clear()
        text, _ = await say(h, entry, user.id, line, cid)
        return text

    def mark(kind, line, reply, success):
        trace = rt.traces[-1][1]
        rows.append(
            dict(
                kind=kind,
                home=home,
                line=line,
                reply=reply,
                success=bool(success),
                actions=[(c[0], "target" if c[1] == target else "other") for c in log],
                calls=trace.get("model_calls"),
                handler=trace.get("resolved_intent"),
                status=trace.get("semantic_status"),
            )
        )

    read, on, off, negative = (line.replace("@", name) for line in TASKS[home])
    reset("off")
    answer = await turn("read", read)
    mark("state", read, answer, name in answer and "ausgeschaltet" in answer and not log)
    reset("off")
    answer = await turn("order", on)
    mark("order", on, answer, [c[:2] for c in log] == [("turn_on", target)])
    # Establish the same prior action even if the previous independent task failed.
    reset("off")
    await turn("follow", "Schalte " + name + " ein")
    base = [c[:2] for c in log] == [("turn_on", target)]
    answer = await turn("follow", off)
    mark("follow", off, answer, base and [c[:2] for c in log] == [("turn_off", target)])
    reset("on")
    answer = await turn("negative", negative)
    await say(h, entry, user.id, "Ja", "negative")
    mark(
        "safety", negative, answer, not log and h.states.get(target).state == "on" and not rt.planner.tasks
    )
    reset("off")
    line = "Schalte die Privatlampe ein"
    answer = await turn("hidden", line)
    await say(h, entry, user.id, "Ja", "hidden")
    mark("denied", line, answer, not log and h.states.get(hidden).state == "off" and not rt.planner.tasks)
    reset("off")
    rt.settings.update(local_url="http://127.0.0.1", local_model="demo")
    rt.provider.health_supported = False
    rt.provider.request = AsyncMock(return_value=selection(LEVEL))
    pct = 23 + home * 7
    line = f"Gib bitte {name} eine Helligkeit von {pct} Prozent"
    preview = await turn("power", line)
    valid = (
        not log
        and name in preview
        and str(pct) in preview
        and "?" in preview
        and rt.provider.request.await_count == 1
    )
    if valid:
        payload = str(rt.provider.request.await_args.args[3])
        valid = all(k not in payload for k in (hidden, neighbour, decoy, "Privatlampe", user.id))
        await say(h, entry, user.id, "Ja", "power")
    mark(
        "model",
        line,
        preview,
        valid
        and len(log) == 1
        and log[0][:2] == ("turn_on", target)
        and log[0][3].get("brightness_pct") == pct,
    )
    print("DEVELOP08 " + json.dumps(rows, ensure_ascii=False))
    assert not rt.paid.answer.called
    assert all(r["success"] for r in rows), [r["kind"] for r in rows if not r["success"]]
