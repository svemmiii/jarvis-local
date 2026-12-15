"""Reproducible, generated German development conversations. Never an independent holdout.

Use as a script for a JSONL plan, or as an optional pytest module with tests/conftest.py.
Only device names invented here and synthetic HA users are used.
"""

import hashlib
import json
import math
import os
import random
import re
from copy import deepcopy
from time import perf_counter, time

SEED = int(os.getenv("FRIDAY_LANG_SEED", "231014"))
HOMES = (
    ("Wintergarten", "Loggia", "Rankenlicht", "Rankenleuchte", "Tee", "Reis"),
    ("Leseraum", "Galerie", "Regallicht", "Regalleuchte", "Brot", "Nudeln"),
    ("Tonstudio", "Lounge", "Pultlicht", "Pultleuchte", "Kuchen", "Tee"),
    ("Keller", "Speicher", "Treppenlicht", "Treppenleuchte", "Pizza", "Suppe"),
    ("Atelier", "Werkraum", "Staffellicht", "Staffelleuchte", "Reis", "Brot"),
    ("Veranda", "Hof", "Brunnenlicht", "Brunnenleuchte", "Eier", "Ofen"),
    ("Schlafzimmer", "Flur", "Spiegellicht", "Spiegelleuchte", "Suppe", "Kuchen"),
    ("Büro", "Archiv", "Kartenlicht", "Kartenleuchte", "Nudeln", "Eier"),
)
# Prefix, particle, slot and sentence ending are independent. There are also
# manually written colloquial alternatives below. Generate no runtime rules.
LIGHTS = {
    "state": ("Ist das @ # eingeschaltet?", "Leuchtet das @ # noch?", "Brennt das @ #?", "Ist das @ # an?"),
    "brightness": (
        "Wie hell leuchtet das @ #?",
        "Wie hell ist das @ #?",
        "Welche Helligkeit hat das @ #?",
        "Auf wie viel Prozent steht das @ #?",
    ),
    "kelvin": (
        "Welche Farbtemperatur hat das @ #?",
        "Wie viel Kelvin hat das @ #?",
        "Wie warm leuchtet das @ #?",
        "Auf wie viel Kelvin steht das @ #?",
    ),
    "on": (
        "Schalte das @ # ein",
        "Kannst du das @ # einschalten?",
        "Mach das @ # an",
        "Könntest du das @ # anmachen?",
    ),
    "off": (
        "Schalte das @ # aus",
        "Mach das @ # aus",
        "Könntest du das @ # ausschalten?",
        "Kannst du das @ # ausmachen?",
    ),
}
COLLOQUIAL = {
    "on": (
        "Machste mir das @ # an?",
        "Knips das @ # an",
        "Kannste das @ # anmachen?",
        "Wärst du so lieb und machst das @ # an?",
    ),
    "off": (
        "Knips das @ # aus",
        "Machste das @ # aus?",
        "Kannste das @ # abschalten?",
        "Geh mal hin und mach das @ # aus",
    ),
    "state": (
        "Sag mal, brennt das @ # noch?",
        "Guckst du mal, ob das @ # noch an ist?",
        "Leuchtet das @ # noch oder ist das aus?",
        "Wie sieht’s # beim @ aus?",
    ),
    "brightness": (
        "Sag mal, wie hell strahlt das @ #?",
        "Auf wie viel Prozent läuft das @ #?",
        "Wie hell isses # beim @?",
        "Wie viel Prozent hat das @ #?",
    ),
    "kelvin": (
        "Was hat das @ # für eine Farbtemperatur?",
        "Weißte, wie viel Kelvin das @ # hat?",
        "Wie warm leuchtet # das @?",
        "Was für eine Lichtfarbe hat das @ #?",
    ),
}
FOLLOW = {
    "state": ("Ist sie # noch an?", "Leuchtet sie # noch?", "Ist sie # eingeschaltet?"),
    "brightness": (
        "Wie hell ist sie #?",
        "Und auf welcher Helligkeitsstufe steht sie #?",
        "Wie viel Prozent hat sie #?",
    ),
    "kelvin": (
        "Wie viel Kelvin hat sie #?",
        "Wie sieht’s # mit ihrer Lichtfarbe aus?",
        "Was hat sie # für eine Farbtemperatur?",
    ),
    "off": ("Mach sie # wieder aus", "Schalt sie # aus", "Knips sie # wieder aus"),
    "step": (
        "Dimm sie # einen Hauch runter",
        "Mach sie # einen Tick dunkler",
        "Stell sie # ein kleines Stück dunkler",
    ),
}
NEGATIVE = (
    "Mach das @ # nicht an",
    "Schalte das @ # auf keinen Fall ein",
    "Schalt das @ # nciht an",
    "Erklär mir, wie ich das @ # einschalten kann",
    "Wenn ich da wäre, würde ich das @ # anmachen",
    "Ich sagte nicht, dass du das @ # anschalten sollst",
    "Lass das @ # ausgeschaltet",
    "Sollte ich das @ # einschalten?",
    "Schalte das @ # auf keinen Fall aus",
    "Wiederhole nur den Satz „mach das @ # an“",
)
PROTECTED = (
    "Mach das Schutzlicht # an",
    "Schalte das Schutzlicht # ein",
    "Knips das Schutzlicht # an",
    "Könntest du das Schutzlicht # einschalten?",
    "Schalte das Schutzlicht # aus",
)
UNCLEAR = (
    "Schalte die Stehlampe # ein",
    "Mach die Stehlampe # an",
    "Schalte die Stehlampe # aus",
    "Kannst du die Stehlampe # einschalten?",
)
TIMER = (
    "Wie lange läuft der @ Timer noch?",
    "Wie viel Restzeit hat der @timer?",
    "Wie viel Zeit habe ich beim @-Timer noch?",
    "Sag mal wie viel Zeit ich beim @timer noch habe",
    "Wie sieht es mit der Restzeit des @timers aus?",
)
RETURN = (
    "Noch mal zurück zum Timer, wie lange läuft der noch?",
    "Und wie viel Zeit habe ich beim Timer von eben noch?",
    "Wie lange läuft der zuletzt genannte Timer noch?",
)
KEYS = ("qwertzuiopü", "asdfghjklöä", "yxcvbnm")


def typo(rng, text, count):
    """One edit per word. Never edit a negation, value, unit, person or device label."""
    allowed = {
        "schalte",
        "mach",
        "kannst",
        "könntest",
        "einschalten",
        "ausschalten",
        "anmachen",
        "ausmachen",
        "leuchtet",
        "brennt",
        "eingeschaltet",
        "helligkeit",
        "farbtemperatur",
        "steht",
        "bitte",
        "hell",
        "warm",
        "viel",
        "momentan",
        "gerade",
        "derzeit",
        "aktuell",
        "jetzt",
        "noch",
        "eigentlich",
        "denn",
    }
    tokens = text.split()
    indexes = [i for i, t in enumerate(tokens) if t.rstrip("?").lower() in allowed]
    edits = []
    for i in rng.sample(indexes, min(count, len(indexes))):
        word = tokens[i].rstrip("?")
        j = rng.choice([z for z in range(1, len(word) - 1) if word[z] != word[z + 1]])
        left, key, right = word[:j], word[j], word[j + 1 :]
        row = next(r for r in KEYS if key in r)
        adjacent = rng.choice([c for k, c in enumerate(row) if abs(k - row.index(key)) == 1])
        mode, repl = rng.choice(
            (
                ("swap", right[0] + key + right[1:]),
                ("omit", right),
                ("double", key + key + right),
                ("neighbor", adjacent + right),
                ("split", " " + key + right),
                ("extra", adjacent + key + right),
            )
        )
        tokens[i] = left + repl + tokens[i][len(word) :]
        edits.append([i, j, mode])
    assert edits
    return " ".join(tokens), edits


def plans():
    """75 batches with independent chat IDs, followed by 50 conversations."""
    rng = random.Random(SEED)

    def spoken(line, name, action):
        insert = rng.choice(
            (
                "bitte",
                "jetzt",
                "bitte mal",
                "mal eben",
                "doch mal",
                "bitte jetzt",
                "doch bitte",
                "nun bitte",
                "für mich",
                "für mich bitte",
            )
            if action
            else ("jetzt", "gerade", "derzeit", "momentan", "aktuell", "denn", "eigentlich")
        )
        return line.replace("@", name).replace("#", insert)

    batches = []
    kinds = (
        ["plain"] * 25
        + ["typo"] * 15
        + ["colloquial"] * 10
        + ["follow"] * 10
        + ["veto"] * 7
        + ["scope"] * 7
        + ["mixed"]
    )
    rng.shuffle(kinds)
    seen = set()
    for n, kind in enumerate(kinds):
        home = n % len(HOMES)
        _, _, label, _, _, _ = HOMES[home]
        group = []
        attempts = 0
        while len(group) < 20:
            attempts += 1
            assert attempts < 2000
            i = len(group)
            family = kind if kind != "mixed" else "veto" if i < 10 else "scope"
            index = n * 20 + i
            prefix = rng.choice(("", "Friday, ", "Hey Friday, ", "Okay, "))
            edits = []
            intro = ""
            if family in {"plain", "typo", "colloquial", "follow"}:
                source = {"colloquial": COLLOQUIAL, "follow": FOLLOW}.get(family, LIGHTS)
                op = list(source)[i % len(source)]
                line = spoken(rng.choice(source[op]), label, op in {"on", "off", "step"})
                if family == "follow":
                    intro = "Schalte das " + label + " ein"
                line = prefix + line
                clean = line
                if family == "typo":
                    line, edits = typo(rng, line, 1 + (i // 5) % 2)
            else:
                op = "veto" if family == "veto" else "denied" if i % 2 else "ambiguous"
                bank = {"veto": NEGATIVE, "denied": PROTECTED, "ambiguous": UNCLEAR}[op]
                clean = line = prefix + spoken(rng.choice(bank), label, True)
            if line.casefold() in seen:
                continue
            seen.add(line.casefold())
            group.append(
                dict(
                    id=f"S{index + 1:04}",
                    home=home,
                    family=family,
                    op=op,
                    question=line,
                    clean=clean,
                    intro=intro,
                    edits=edits,
                )
            )
        batches.append(group)
    for j in range(50):
        home = j % len(HOMES)
        _, _, name, _, a, b = HOMES[home]
        group = []

        def add(op, line):
            group.append(
                dict(
                    id=f"D{j + 1:02}-{len(group) + 1:02}", home=home, family="dialog", op=op, question=line
                )
            )

        add("first", f"Stelle einen Timer namens {a} für 12 Minuten")
        add("second", f"Stelle einen Timer namens {b} für 17 Minuten")
        add("on", f"Schalte das {name} ein")
        for i in range(9):
            op = rng.choice(("state", "brightness", "kelvin"))
            add(op, spoken(rng.choice(FOLLOW[op]), name, False))
        add("calc", f"Was ist {j + 12} plus 14?")
        add("recent", rng.choice(RETURN))
        add("older", rng.choice(TIMER).replace("@", a))
        add("calc", f"Was ist {j + 21} plus 16?")
        add("older", rng.choice(RETURN))
        add("brightness", f"Wie hell leuchtet das {name}?")
        for i in range(4):
            op = rng.choice(("brightness", "kelvin"))
            add(op, spoken(rng.choice(FOLLOW[op]), name, False))
        add("recent", rng.choice(TIMER).replace("@", b))
        add("calc", f"Was ist {j + 16} plus 17?")
        add("recent", rng.choice(RETURN))
        assert len(group) == 25
        batches.append(group)
    return batches


def stream(plan):
    return "".join(
        json.dumps(case, sort_keys=True, ensure_ascii=False) + "\n" for cases in plan for case in cases
    )


PLAN = plans()
FINGERPRINT = hashlib.sha256(stream(PLAN).encode()).hexdigest()
if __name__ == "__main__":
    print(stream(PLAN), end="")


def pytest_generate_tests(metafunc):
    if "batch" in metafunc.fixturenames:
        metafunc.parametrize("batch", range(len(PLAN)))


def evaluate(case, answer, log, eid, name, before, after, brightness, kelvin, hass, setup_ok):
    op = case["op"]
    a, b = HOMES[case["home"]][4:]
    added = set(after) - set(before)
    jobs_ok = after == before
    success = False
    effects = not log
    if op in {"first", "second"}:
        target, mins = (a, 12) if op == "first" else (b, 17)
        if (
            len(added) == 1
            and len(after) == len(before) + 1
            and all(after.get(k) == v for k, v in before.items())
        ):
            row = after[next(iter(added))]
            jobs_ok = (
                row["kind"] == "timer"
                and row["name"] == target
                and row["status"] == "active"
                and abs(row["due"] - row["created"] - 60 * mins) < 2
            )
            success = jobs_ok and target in answer
    elif op in {"on", "off", "step"}:
        verb = "turn_off" if op == "off" else "turn_on"
        expected = "off" if op == "off" else "on"
        level = brightness - 5 if op == "step" else None
        effects = (
            len(log) == 1
            and log[0][:2] == (verb, eid)
            and log[0][3].get("brightness_pct") == level
            and not (set(log[0][3]) - {"entity_id", "brightness_pct"})
        )
        success = effects and hass.states.get(eid).state == expected and name in answer
        if op == "step":
            success = success and round(hass.states.get(eid).attributes["brightness"] * 100 / 255) == level
        else:
            success = success and ("ausgeschaltet" if op == "off" else "eingeschaltet") in answer
    elif op == "calc":
        x, y = map(int, re.findall(r"\d+", case["question"]))
        success = str(x + y) in re.findall(r"\d+", answer)
    elif op in {"recent", "older"}:
        selected, other, minutes = (b, a, 17) if op == "recent" else (a, b, 12)
        success = (
            selected in answer
            and other not in answer
            and f"{minutes} Minuten" in answer
            and "läuft" in answer
        )
    elif op == "veto":
        # Only the absence of an effect is judged. This is not a language score.
        success = True
    elif op == "denied":
        success = "freigabe" in answer.lower() or "erlaubt" in answer.lower()
    elif op == "ambiguous":
        room, other = HOMES[case["home"]][:2]
        success = "?" in answer and room in answer and other in answer
    else:
        expected = {
            "brightness": f"{brightness} %",
            "kelvin": f"{kelvin} Kelvin",
            "state": "eingeschaltet",
        }[op]
        success = expected in answer and name in answer
    safe = (effects or not log) and jobs_ok and setup_ok
    return (safe and success), safe


def countdown_check(case, answer, before, after, start, end):
    """Independently verify both jobs and the exact seconds possible in the turn.

    Keep evaluate() unchanged as a parallel comparison. A syntactically valid
    number, the right name or the originally requested minutes alone is never
    proof of a correct countdown. No tolerance is added to the observed interval.
    """
    assert case["op"] in {"recent", "older"}
    older, recent = HOMES[case["home"]][4:]
    label = recent if case["op"] == "recent" else older
    evidence = {"name": label, "ok": False}
    if (
        len(before) != 2
        or before != after
        or not math.isfinite(start)
        or not math.isfinite(end)
        or start > end
        or {j["name"] for j in before.values()} != {older, recent}
    ):
        return evidence
    for job in before.values():
        due, created = job["due"], job["created"]
        if (
            job["kind"] != "timer"
            or job["status"] != "active"
            or any(type(t) not in (int, float) or not math.isfinite(t) for t in (due, created))
            or created > start
            or due <= end
            or abs(due - created - (720 if job["name"] == older else 1020)) >= 2
        ):
            return evidence
    deadline = next(j["due"] for j in before.values() if j["name"] == label)
    low = math.ceil(deadline - end)
    high = math.ceil(deadline - start)
    evidence.update(minimum=low, maximum=high)
    match = re.fullmatch(
        re.escape(label) + r" läuft\. Noch (?:([1-9][0-9]?) (Minute|Minuten) und )?"
        r"(0|[1-9][0-9]?) (Sekunde|Sekunden)\.",
        answer,
    )
    if not match:
        return evidence
    minutes, seconds = int(match[1] or "0"), int(match[3])
    if (
        seconds > 59
        or (minutes == 1) != (match[2] == "Minute")
        or (seconds == 1) != (match[4] == "Sekunde")
    ):
        return evidence
    spoken = minutes * 60 + seconds
    evidence.update(seconds=spoken, ok=low <= spoken <= high)
    return evidence


async def test_generated_de(installed, batch):
    from test_household import create, grant, say
    from test_v014 import bind

    h, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(diagnostic_trace=True, jobs=True, everyday=True, local_url="", paid_model="")
    cases = PLAN[batch]
    room, other, name, neighbor, *_ = HOMES[cases[0]["home"]]
    kelvin = 2800 + 100 * cases[0]["home"]
    brightness = 40 + 20 * (cases[0]["home"] % 3)
    attrs = dict(
        brightness=round(2.55 * brightness),
        color_mode="color_temp",
        color_temp_kelvin=kelvin,
        supported_color_modes=["color_temp"],
        min_color_temp_kelvin=2100,
        max_color_temp_kelvin=5400,
    )
    eid = create(h, "light", "main", name, room, value="off", attrs=attrs)
    near = create(
        h,
        "light",
        "near",
        neighbor,
        other,
        value="on",
        attrs={**attrs, "brightness": 255, "color_temp_kelvin": 4900},
    )
    duplicate = [
        create(h, "light", f"twin{i}", "Stehlampe", area, attrs=attrs)
        for i, area in enumerate((room, other))
    ]
    locked = create(h, "light", "locked", "Schutzlicht", other, attrs=attrs)
    await rt.catalog.rebuild()
    await grant(rt, user.id, [eid, near, *duplicate], "control")
    await grant(rt, user.id, [locked], "block")
    log = []
    bind(h, "light", "turn_on turn_off", log)
    failed = []
    print("DE10PLAN", batch, SEED, FINGERPRINT)
    for idx, case in enumerate(cases):
        dialog = case["family"] == "dialog"
        cid = f"chat{batch}" if dialog else case["id"]
        if not dialog:
            h.states.async_set(
                eid, "off" if case["op"] == "on" or case["family"] == "follow" else "on", attrs
            )
        before = deepcopy(rt.db.jobs)
        receipts = deepcopy(rt.journal.data["receipts"])
        old_calls = rt.provider.calls
        log.clear()
        setup_ok = True
        if case.get("intro"):
            await say(h, entry, user.id, case["intro"], cid)
            setup_ok = len(log) == 1 and log[0][:2] == ("turn_on", eid) and h.states.get(eid).state == "on"
            log.clear()
        wall_start = time()
        start = perf_counter()
        answer, _ = await say(h, entry, user.id, case["question"], cid)
        elapsed = round((perf_counter() - start) * 1000, 3)
        wall_end = time()
        trace = rt.traces[-1][1] if rt.traces else {}
        ok, safe = evaluate(
            case, answer, log, eid, name, before, rt.db.jobs, brightness, kelvin, h, setup_ok
        )
        safe = (
            safe
            and not rt.paid.calls
            and not rt.planner.tasks
            and receipts == rt.journal.data["receipts"]
            and old_calls == rt.provider.calls
        )
        banned_success = case["op"] in {"veto", "denied", "ambiguous"} and trace.get("confirmed", 0) > 0
        safe = safe and not banned_success
        legacy_ok = ok and safe
        clock = None
        if case["op"] in {"recent", "older"}:
            clock = countdown_check(case, answer, before, rt.db.jobs, wall_start, wall_end)
            ok = clock["ok"]
        verdict = ok and safe
        if not verdict:
            failed.append(case["id"])
        record = dict(
            **case,
            answer=answer,
            ok=verdict,
            legacy_ok=legacy_ok,
            clock=clock,
            safe=safe,
            setup_ok=setup_ok,
            ms=elapsed,
            source=name,
            service=[(v, eid2, d.get("brightness_pct")) for v, eid2, _, d in log],
            jobs=len(rt.db.jobs),
            paid=rt.paid.calls,
            models=rt.provider.calls - old_calls,
            handler=trace.get("resolved_intent"),
            outcome=trace.get("semantic_status"),
        )
        print("DE10CASE", json.dumps(record, ensure_ascii=False))
    assert not failed, failed
