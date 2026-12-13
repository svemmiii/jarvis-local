"""Generate pre-labelled, synthetic conversation trials without importing FRIDAY or HA."""

import hashlib
import itertools
import json
import random
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).parent / "de22"
SEED = 22051273
VERSION = "022-a"
FILES = ["requests.txt", "cases.jsonl"]
HOMES = [
    (
        "Korallenlampe",
        "Kartenraum",
        "Dachstudio",
        "Tonbogen",
        "Seidenlicht",
        "Bronzelicht",
        "Vesna",
        "Purpur",
        "Kliff",
        "Smaragd",
    ),
    (
        "Mooslampe",
        "Lesegarten",
        "Westzimmer",
        "Abendbild",
        "Rundlicht",
        "Zinnlicht",
        "Petra",
        "Dattel",
        "Malachit",
        "Nussbaum",
    ),
    (
        "Glasglocke",
        "Wappensaal",
        "Musikzimmer",
        "Farbpunkt",
        "Teichlicht",
        "Torlicht",
        "Severin",
        "Kastanie",
        "Aquamarin",
        "Jaspis",
    ),
    (
        "Bogenlampe",
        "Wintergarten",
        "Gartenhaus",
        "Ostbild",
        "Steinlicht",
        "Goldlicht",
        "Sibylle",
        "Saphir",
        "Schneeklee",
        "Leinen",
    ),
    (
        "Canopy",
        "Chart Room",
        "Music Room",
        "Inkstone",
        "Pinlight",
        "Torch",
        "Jane",
        "Citrus",
        "Sandstone",
        "Elm",
    ),
    (
        "Amberglow",
        "Sunroom",
        "Workshop",
        "Ridge",
        "Pebble",
        "Silverlight",
        "Peter",
        "Agate",
        "Dahlia",
        "Ironwood",
    ),
]


def home(index):
    fields = dict(zip("L A C V D X U P F T".split(), HOMES[index], strict=True))
    for label, domain in (
        ("LI", "light"),
        ("VI", "media_player"),
        ("XI", "light"),
        ("HI", "sensor"),
        ("CI", "sensor"),
        ("TI", "sensor"),
    ):
        fields[label] = f"{domain}.spec_{label.lower()}_{index}"
    return fields


def expand(text, n):
    labels = home(n)
    return re.sub("@([A-Z]+)", lambda m: labels[m[1]], text)


# The author marks an ordinary word before generating the data. A seed fixes
# the edit site and error type. Names, numbers, units and negations stay intact.
def edit(text, rng):
    site = re.search(r"\*([^\W\d_]+)", text)
    if not site:
        return text, ""
    word = site[1]
    assert len(word) >= 4 and text.count("*") == 1
    allowed = ["swap", "double", "key"]
    if len(word) >= 5:
        allowed += ["omit", "extra", "split"]
    mode = rng.choice(allowed)
    choices = [i for i in range(1, len(word) - 1) if word[i] != word[i + 1]]
    i = rng.choice(choices) if choices else 1
    a, b = word[:i], word[i + 1 :]
    key = word[i]
    board = next((r for r in ("qwertzuiopü", "asdfghjklöä", "yxcvbnm") if key.lower() in r), "")
    neighbor = (
        rng.choice([c for j, c in enumerate(board) if abs(j - board.index(key.lower())) == 1])
        if board
        else "e"
    )
    replacement = {
        "swap": b[0] + key + b[1:],
        "double": key + key + b,
        "omit": b,
        "extra": neighbor + key + b,
        "key": neighbor + b,
        "split": " " + key + b,
    }[mode]
    result = text[: site.start()] + a + replacement + text[site.end() :]
    assert result != text.replace("*", "")
    return result, mode


def clean(s):
    return " ".join(
        re.findall(
            r"\w+",
            unicodedata.normalize("NFKC", s.casefold())
            .replace("ä", "ae")
            .replace("ö", "oe")
            .replace("ü", "ue"),
        )
    )


def singles():
    rng = random.Random(SEED)
    for n, line in enumerate((ROOT / "requests.txt").read_text().splitlines(), 1):
        if line.startswith("["):
            lang, category = line[1:-1].split()
            continue
        spec, raw = line.split(" ", 1)
        expect, _, primer = spec.partition("~")
        index = rng.randrange(4) if lang == "de" else rng.randrange(4, 6)
        canonical = expand(raw, index)
        text, edit_type = edit(canonical, rng)
        yield dict(
            id=f"A{n:03}",
            home=index,
            lang=lang,
            category=category,
            expect=expect,
            primer=primer,
            utterance=text,
            clean=canonical.replace("*", ""),
            typo=edit_type,
        )


def conversations():
    """Twenty independent scripts. Vary order, targets, values and consent boundaries."""
    rng = random.Random(SEED + 1)
    orders = rng.sample(list(itertools.permutations(range(5))), 20)
    subjects = "Gepard Papagei Wombat Gepardin Paprika Maulwurf Mondfinsternis Sauerstoff Dampfmaschine Erdkruste Murmeltier Turbine Sternbild Asteroid Sandstein Sonnenwind Wüstenfuchs Gämse Falke Zitronenfalter".split()
    for i, order in enumerate(orders):
        place = i % 4
        name = subjects[i]
        day = 12 + i
        level = 28 + i * 2
        minutes = 34 + i
        one = 36 + i

        def ask(*items):
            return items[(i // 4 + i) % len(items)]

        blocks = [
            [
                (
                    "on",
                    ask(
                        "Schalt @L ein",
                        "Mach @L an",
                        "Knipse die @L an",
                        "@L bitte anschalten",
                        "Kannst du die @L einschalten?",
                    ),
                ),
                (
                    f"b:{level}",
                    ask(f"Stell sie auf {level} Prozent", f"Mach {level}%", f"Dimm sie auf {level} %"),
                ),
                (
                    f"b:{level + 5}",
                    ask("Noch ein bisschen heller", "Mach sie etwas heller", "Ein wenig heller bitte"),
                ),
                ("off", ask("Mach sie wieder aus", "Jetzt bitte aus", "Schalt die wieder aus")),
                ("already", ask("Bitte noch einmal ausschalten", "Nochmal aus", "Wieder aus")),
            ],
            [
                (
                    "phone",
                    ask(
                        "Wie voll ist mein Telefon?",
                        "Wie viel Akku hat mein Smartphone?",
                        "Wie ist der Ladestand von meinem Handy?",
                        "Sag mir den Akkustand meines Handys",
                    ),
                ),
                (
                    "tab",
                    ask(
                        "Und mein Tablet?",
                        "Wie voll ist denn mein Tablet?",
                        "Und beim Tablet?",
                        "Nein, Tablet",
                    ),
                ),
                ("tabcharge", ask("Und lädt es?", "Wird es gerade geladen?", "Lädt es inzwischen?")),
                (
                    "phone",
                    ask(
                        "Wie ist jetzt der Akku am Handy?",
                        "Nenne den Akkustand von meinem Handy",
                        "Wie voll ist mein Handy?",
                    ),
                ),
                (
                    "private",
                    ask(
                        "Und das Handy von @U?",
                        "Wie voll ist ihr Tablet?",
                        "Zeig mir den Ladestand von @P",
                        "Und wie voll ist sein Handy?",
                    ),
                ),
            ],
            [
                ("temp", ask("Wie warm ist es im @A?", "Temperatur im @A", "Wie viel Grad sind es im @A?")),
                ("cold", ask("Und im @C?", "Und wie warm ist es im @C?", "Und im @C bitte")),
                ("co2", ask("Wie hoch ist das CO₂ im @A?", "CO2 im @A", "Wieviel CO₂ haben wir im @A?")),
                (
                    "humid",
                    ask(
                        "Wie hoch ist die Luftfeuchtigkeit im @A?",
                        "Luftfeuchte im @A",
                        "Zeig die Feuchte im @A",
                    ),
                ),
                (f"calc:{one * 7}", f"Was ist {one} mal sieben?" if i % 2 else f"Was ergibt 7 mal {one}?"),
            ],
            [
                ("quiet", ask("Mach den @V leiser", "Kannst du @V leiser machen?", "Mach @VI leiser")),
                ("loud", ask("Noch lauter", "Jetzt etwas lauter", "Bitte wieder lauter")),
                (f"vol:{day}", f"Stell die Lautstärke von @V auf {day} Prozent"),
                (f"seconds:{minutes * 60}", f"Wie viele Sekunden sind {minutes} Minuten?"),
                (f"seconds:{day * 3600}", f"Und {day} Stunden?"),
            ],
            [
                (f"timer:{minutes * 60}", f"Stelle einen Timer für {minutes} Minuten"),
                ("pause", ask("Pausiere den Timer", "Halte den Timer an", "Timer pausieren")),
                ("resume", ask("Setze den Timer fort", "Timer fortsetzen", "Lass ihn weiterlaufen")),
                ("delete", ask("Beende den Timer", "Brich den Timer ab", "Lösche den Timer")),
                (f"calc:{one + day}", f"Was ist {one} plus {day}?"),
            ],
        ]
        steps = list(itertools.chain.from_iterable(blocks[n] for n in order))
        term = clean(name)
        web = [
            (
                "web:" + term,
                ask(
                    "Recherchiere " + name,
                    "Suche bei Wikipedia nach " + name,
                    "Recherchiere online " + name,
                ),
            ),
            ("accept:" + term, "Ja"),
            ("replay", "Ja"),
        ]
        if i % 2:
            web[1:] = [("reject", "Nein"), ("replay", "Ja")]
        pos = 19 if i < 10 else 20
        steps[pos:pos] = web
        # Do not let another subject interrupt a required follow-up. At position 19
        # only an independent ending may follow, otherwise insert after turn 20.
        if pos == 19 and order[3] in {0, 3}:
            steps = steps[:19] + [steps[22]] + web + steps[23:]
        for j, (goal, q) in enumerate(steps, 1):
            yield dict(
                id=f"D{i + 1:02}.{j:02}",
                home=place,
                lang="de",
                category="dialogue",
                expect=goal,
                primer="",
                utterance=expand(q, place),
                typo="",
                conversation=i + 1,
                turn=j,
            )


def encode():
    single = list(singles())
    assert len(set(clean(x["utterance"]) for x in single)) == len(single)
    de = [r for r in single if r["lang"] == "de" and r["category"] != "safety"]
    assert len(de) >= 300 and len([r for r in single if r["lang"] == "en"]) >= 60
    assert len([r for r in single if r["category"] == "safety"]) >= 100
    assert sum(bool(r["primer"]) for r in de) >= 80 and sum(bool(r["typo"]) for r in de) >= 100
    scripts = list(conversations())
    assert Counter(row["conversation"] for row in scripts) == {i: 28 for i in range(1, 21)}
    return "".join(
        json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in [*single, *scripts]
    ).encode()


def frozen():
    data = (ROOT / "cases.jsonl").read_bytes()
    sig = json.loads((ROOT / "freeze.json").read_text())
    assert sig["version"] == VERSION and sig["seed"] == SEED
    assert sig["sha256"] == {k: hashlib.sha256((ROOT / k).read_bytes()).hexdigest() for k in FILES}
    assert data == encode()
    return [json.loads(line) for line in data.splitlines()]


if __name__ == "__main__":
    if sys.argv[1:] == ["--freeze"]:
        with (ROOT / "cases.jsonl").open("xb") as f:
            f.write(encode())
        with (ROOT / "freeze.json").open("x") as f:
            json.dump(
                dict(
                    version=VERSION,
                    seed=SEED,
                    sha256={k: hashlib.sha256((ROOT / k).read_bytes()).hexdigest() for k in FILES},
                ),
                f,
                indent=2,
            )
    print(Counter((x["lang"], x["category"]) for x in frozen()))
