"""Small bounded lexical recognizers. They return slot values, never executable text."""

import re
from dataclasses import dataclass

# In particular, do not apply edit distance to an entity name, number, account,
# operator, unit or possessive. Only compare within the current grammatical slot.
PROTECTED = re.compile(
    r"(?:(?:m|d|s|k)ein(?:e|en|em|er|es)?|unsere?\w*|ihr\w*|your|my|his|her|their|our|nicht|nie|nein|no|not|never|nur|ohne|und|oder|on|off|aus|an|in|ein|ist|are|des|dem|der|das|the|wie|me|dann|bis|seit|bitte|will|soll|hast|kann|hat|haben|dies\w*)"
)


def distance(a, b, limit=1):
    """Optimal string alignment distance on short lexemes, including adjacent swaps."""
    if a == b:
        return 0
    if max(len(a), len(b)) > 22 or abs(len(a) - len(b)) > limit:
        return limit + 1
    prev, row = None, list(range(len(b) + 1))
    for k, x in enumerate(a, 1):
        curr = [k]
        for j, y in enumerate(b, 1):
            cost = min(row[j] + 1, curr[-1] + 1, row[j - 1] + (x != y))
            if k > 1 and j > 1 and a[k - 2] == y and b[j - 2] == x:
                cost = min(cost, prev[j - 2] + 1)
            curr.append(cost)
        if min(curr) > limit:
            return limit + 1
        prev, row = row, curr
    return row[-1]


def resolve(token, choices, *, max_edits=2):
    if token in choices:
        return choices[token]
    if not 3 <= len(token) <= 21 or not token.isalpha() or PROTECTED.fullmatch(token):
        return ""
    # Only for comparing the slot. Preserve the normalized spelling everywhere else.
    raw = token
    token = token.replace("oe", "o").replace("ae", "a").replace("ue", "u")
    scores = {}
    for key, label in choices.items():
        spelling = key
        key = key.replace("oe", "o").replace("ae", "a").replace("ue", "u")
        limit = min(max_edits, 2 if len(key) >= 6 and token[:2] == key[:2] else 1)
        if abs(len(token) - len(key)) > limit or token[0] != key[0] and token[-1] != key[-1]:
            continue
        score = distance(token, key, limit)
        if raw != token or key != spelling:
            score = min(score, distance(raw, spelling, limit))
        if score <= limit:
            scores[label] = min(scores.get(label, 3), score)
    if not scores:
        return ""
    best = [k for k, v in scores.items() if v == min(scores.values())]
    return best[0] if len(best) == 1 else ""


COUNT_NOUN = {
    w.replace(" ", ""): w
    for w in (
        "sensoren",
        "sensors",
        "binaersensoren",
        "binary sensors",
        "geraete",
        "devices",
        "entitaeten",
        "entities",
    )
}
COUNT_QUESTION = {name: "count" for name in ("wieviele", "wieviel", "anzahl", "howmany", "count")}
COUNT = re.compile(
    r"\b(?:wie ?viele?|anzahl|how many|count)(?: der| meiner| of my| von)? (sensoren|sensors|binaersensoren|binary sensors|geraete|devices|entitaeten|entities)\b"
)


@dataclass(frozen=True, slots=True)
class Count:
    noun: str
    corrected: bool = False


def inventory(text):
    if match := COUNT.search(text):
        return Count(match[1])
    if (
        len(text) > 240
        or "." in text
        or any(c.isdigit() for c in text)
        or not re.search(r"sens|sor|gera|raet|ents|enti|taet|devi|ices|bina|anzahl|many|wie ?v|viel", text)
    ):
        return None
    parts = text.split()
    if not parts or not re.match(r"^(?:wi|we|ho|an|co|sag |kannst |kannst du|tell )", text):
        return None
    # Compare complete spans first so that missing or misplaced spaces are harmless.
    while parts and parts[0] in {"sag", "mal", "mir", "kannst", "du", "tell", "me"}:
        parts.pop(0)
    for end in range(1, min(len(parts), 6) + 1):
        segment = "".join(parts[:end])
        if len(segment) < 9 or not segment.isalpha():
            continue
        for n in range(4, min(len(segment) - 4, 10)):
            prefix, noun = segment[:n], segment[n:]
            if not resolve(prefix, COUNT_QUESTION):
                continue
            if label := resolve(noun, COUNT_NOUN):
                return Count(label, True)
    return None


def preference(text):
    """Recover the opt-in for one typed style; do not repair a free-form note."""
    if len(text) > 200 or not re.match(r"^(?:merk\w*|remember|speichere?)\b", text):
        return ""
    parts = text.split()
    if len(parts) < 3 or any(not word.isalpha() for word in parts):
        return ""
    if parts[0].startswith("merk"):
        if parts[0] not in {"merk", "merke"} or distance(parts[1], "dir") > 1:
            return ""
        parts = parts[2:]
    else:
        parts = parts[1:]
    style = {"kurze": "short", "knappe": "short", "short": "short", "brief": "short", "kurz": "short"}
    noun = {"antworten": "reply", "antwort": "reply", "answers": "reply", "replies": "reply"}
    # Even a possibly misspelled negation must not become a positive preference.
    if any(
        w in {"nie", "nein", "no", "not", "never", "ohne"}
        or w.startswith("kein")
        or distance(w, "nicht") <= 1
        for w in parts
    ):
        return ""
    for i in range(len(parts) - 1):
        if resolve(parts[i], style, max_edits=1) and resolve(parts[i + 1], noun):
            remainder = parts[:i] + parts[i + 2 :]
            if all(
                word
                in {
                    "dass",
                    "ich",
                    "mir",
                    "immer",
                    "lieber",
                    "eher",
                    "gern",
                    "gerne",
                    "bitte",
                    "will",
                    "mag",
                    "wuensche",
                    "moechte",
                    "bevorzuge",
                    "bevorzugen",
                    "haette",
                    "i",
                    "would",
                    "like",
                    "want",
                    "prefer",
                    "that",
                    "please",
                    "generally",
                }
                for word in remainder
            ):
                return "short"
    return ""


POSSIBLE_WRITE = re.compile(
    r"\b(?:mach\w*|schalt\w*|knips\w*|stell\w*|setz\w*|loesch\w*|merk\w*|leiser|lauter|heller|dunkler|einschalten|anschalten|ausschalten|turn|set|switch|delete|stop|cancel|start|remember|dim\w*)\b"
)


NEGATIVE_FORMS = frozenset(
    "nicht nichts niemals keinesfalls kein keine keinen keiner keinem keines nein weder ohne never not nothing neither without dont".split()
)
OTHER_WRITES = re.compile(
    r"\b(?:timer|erinner\w*|remind\w*|stornier\w*|pausier\w*|beende\w*|brich|anhalten|abbrechen|ausmachen|anmachen|abschalten|ein|aus|off|on|knips\w*|helligkeit|lautstaerke|brightness|volume|pause|resume|delete|quieter|louder|brighter|dimmer)\b"
)


def uncertain_negation(text):
    """Treat near negations as a veto, never as positive action evidence."""
    writes = POSSIBLE_WRITE.search(text)
    if not (writes or OTHER_WRITES.search(text)):
        return False
    tokens = text.split()
    # Split negations are vetoes only. Never join these fragments to
    # construct a command or send the request to candidate selection.
    for index, first in enumerate(tokens):
        if not first.startswith(("n", "k", "w", "o", "d")) or len(first) >= 11:
            continue
        fragment = first
        for following in tokens[index + 1 : index + 4]:
            fragment += following
            if len(fragment) > 11:
                break
            if fragment in NEGATIVE_FORMS:
                return True
    if not writes:
        return False
    for index, word in enumerate(tokens):
        # Only unambiguous time phrases and the named mode are exempt. A stray
        # "nacht" before a switch direction can still be a misspelt negation.
        if (
            word == "nacht"
            and index
            and (
                tokens[index - 1] in {"heute", "diese", "letzte", "naechste"}
                or tokens[index - 1] == "modus"
                and index == len(tokens) - 1
                or tokens[max(0, index - 2) : index] == ["in", "der"]
            )
        ):
            continue
        # A nearby negator in "auf keinen Fall" must not become a target.
        if (
            index + 1 < len(tokens)
            and tokens[index + 1] == "fall"
            and word.startswith("k")
            and distance(word, "keinen", 2) <= 2
        ):
            return True
        if word in {"nich", "net", "ned", "dont", "nope", "nix", "kein", "nein", "no"}:
            return True
        if (
            word.startswith("n")
            and word not in {"nicht", "nichts", "night", "nord", "noch", "now", "new"}
            and (
                4 <= len(word) <= 6
                and (distance(word, "nicht") <= 1 or distance(re.sub(r"(.)\1+", r"\1", word), "nicht") <= 1)
                or len(word) == 3
                and word != "not"
                and distance(word, "not") <= 1
            )
        ):
            return True
    return False


def umlaut_word(raw, token, forms):
    """Count a literal umlaut as one letter, only inside an approved lexical slot."""
    if not 5 <= len(token) <= 19 or PROTECTED.fullmatch(token) or not re.search("[äöü]", raw, re.I):
        return token
    from .model import words

    originals = {s for s in re.findall("[a-zäöü]+", raw.lower()) if words(s) == token}
    if len(originals) != 1:
        return token
    source = originals.pop()
    if not re.search("[äöü]", source):
        return token
    matches = {words(form) for form in forms if source[0] == form[0] and distance(source, form) == 1}
    return matches.pop() if len(matches) == 1 else token


def frame_word(token: str, vocabulary: frozenset[str]) -> str:
    """Repair a unique swapped pair or repeated letter in a grammatical slot.

    Callers must never substitute these into a name, unit, value or reference.
    """
    if (
        token in vocabulary
        or not 5 <= len(token) <= 21
        or not token.isalpha()
        or PROTECTED.fullmatch(token)
    ):
        return token
    choices = set()
    for i, (a, b) in enumerate(zip(token, token[1:])):
        replacement = b if a == b else b + a
        variant = token[:i] + replacement + token[i + 2 :]
        if variant in vocabulary and variant[0] == token[0]:
            choices.add(variant)
    return next(iter(choices)) if len(choices) == 1 else token
