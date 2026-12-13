"""Read-only, two-operand forms for the bounded local decimal evaluator."""

import re

from .language import distance

# Never rewrite numbers, signs, separators or units.
NUMBER = r"[+-]?[0-9]{1,14}(?:[.,][0-9]{1,8})?"
LITERALS = re.compile(r"(?<!\S)" + NUMBER + r"(?!\S)")
FRAME = frozenset(
    "addiere subtrahiere multipliziere dividiere berechne rechne rechnen berechnen ausrechnen "
    "ergebnis resultat brauche heraus zwischen differenz produkt summe quotient "
    "calculate subtract multiply divide difference product".split()
)
PREFIX = re.compile(
    r"^(?:bitte|please|dann|jetzt|einmal|mal|doch|denn|mir|fuer mich|for me|"
    r"sag(?:e)?(?: mir)?|nenne(?: mir)?|ich (?:brauche|moechte)|tell me|give me|"
    r"(?:kannst|koenntest|wuerdest) du|(?:can|could|would) you|"
    r"was (?:macht|ergibt|ist|kommt bei)|wie ?viel(?:e)? (?:bleib(?:t|en) von|kommt bei|"
    r"macht|ergeben|ergibt|ist|sind)|wie (?:lautet|gross ist|hoch ist)|"
    r"welches ergebnis hat|(?:das )?(?:ergebnis|resultat) (?:von|aus|fuer)|"
    r"what (?:is|are)|how much (?:is|are)|what's|what do you get for|"
    r"rechne(?:n wir)?|berechne|calculate|compute|what does|work out) "
)
SUFFIX = re.compile(
    r" (?:bitte|please|danke|thanks|fuer mich|for me|aus|raus|heraus|ausrechnen|berechnen|"
    r"moechte ich wissen|miteinander|was macht das zusammen|come to)$"
)
BINARY = {
    "plus": "+",
    "minus": "-",
    "abzueglich": "-",
    "weniger": "-",
    "mal": "*",
    "times": "*",
    "geteilt durch": "/",
    "dividiert durch": "/",
    "durch": "/",
    "divided by": "/",
    "+": "+",
    "-": "-",
    "*": "*",
    "/": "/",
}
# Templates are matched after replacing exactly two whole decimal literals.
# Reversals such as 'subtract X from Y' must preserve order.
FORMS = (
    (
        r"(?:addiere @ (?:und|zu) @|zaehle @ zu @ dazu|(?:die )?summe (?:aus|von) @ und @|@ und @ zusammen|add @ (?:to|and) @|(?:the )?sum of @ and @)",
        "+",
        False,
    ),
    (
        r"(?:(?:die )?differenz (?:aus|von|zwischen) @ und @|zieh(?:e)? von @ @ ab|(?:the )?difference between @ and @)",
        "-",
        False,
    ),
    (r"(?:(?:subtrahiere|zieh(?:e)?) @ von @(?: ab)?|subtract @ from @)", "-", True),
    (
        r"(?:multipliziere @ mit @|(?:das )?produkt (?:aus|von) @ und @|multiply @ by @|(?:the )?product of @ and @)",
        "*",
        False,
    ),
    (
        r"(?:(?:teile|dividiere) @ (?:geteilt |dividiert )?durch @|(?:der |den )?quotient(?:en)? (?:aus|von) @ und @|divide @ by @|(?:the )?quotient of @ and @)",
        "/",
        False,
    ),
    (r"wie oft passt @ in @", "/", True),
)


NUMERIC_WORDS = frozenset("geteilt dividiert divided durch plus minus mal times abzueglich weniger".split())


def _word(word):
    if word in FRAME or word in NUMERIC_WORDS or len(word) < 5 or not word.isalpha():
        return word
    hits = [
        w
        for w in FRAME
        if w[0] == word[0]
        and abs(len(w) - len(word)) <= 1
        and distance(word, w) == 1
        and (sorted(w) == sorted(word) or re.sub(r"(.)\1", r"\1", word) == w)
    ]
    return hits[0] if len(hits) == 1 else word


def spoken_expression(text):
    """Consume the entire utterance or leave it to the original parser."""
    if len(text) > 150 or "@" in text or not re.search(r"\d", text):
        return None
    text = re.sub(r",(?= )", "", text)
    # A single repeated character in a spoken operator is tolerated only
    # after an explicit calculation request, between two intact operands.
    request = re.match(r"^(?:berechne|rechne|calculate) ", text)
    if request:
        text = re.sub(r"^((?:berechne|rechne) (?:bitte )?)mit (?=[+-]?\d)", r"\1", text)
    numbers = LITERALS.findall(text)
    if len(numbers) != 2:
        return None
    left, right = numbers
    frame = " ".join(_word(w) for w in LITERALS.sub("@", text).split() if w not in {"bitte", "please"})
    for _ in range(7):
        if not (match := PREFIX.match(frame)):
            break
        frame = frame[match.end() :]
    for _ in range(3):
        if not (ending := SUFFIX.search(frame)):
            break
        frame = frame[: ending.start()]
    if match := re.fullmatch(r"(?:was )?@ (.+?) @(?: ist| zusammen)?", frame):
        op = match[1]
        if request and op not in BINARY:
            collapsed, count = re.subn(r"([a-z])\1", r"\1", op)
            if count == 1:
                op = collapsed
        if operator := BINARY.get(op):
            return f"{left} {operator} {right}"
    for pattern, operator, reverse in FORMS:
        if re.fullmatch(pattern, frame):
            if reverse:
                left, right = right, left
            return f"{left} {operator} {right}"
    return None
