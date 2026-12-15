"""Constrained DE/EN surface forms. Never edit targets, values, units or privileges."""

import re

from .intents import BLOCK, MULTI, POLITE_COMMAND, QUESTION, clean
from .language import PROTECTED, distance

# Ordinary verb, modifier and property slots. No editable switch direction,
# possessive, number, unit, time expression or device identifier.
LEADING = frozenset(
    "schalte schalt knips knipse stelle stell setze setz mach mache dimme dimm halbier halbiere koenntest koennten kannst".split()
)
ENDING = frozenset(
    "einschalten anschalten ausschalten ausmachen anmachen ausknipsen anknipsen abschalten stellen machen dimmen setzen".split()
)
# The direction plus the stem's initial letter is not an editable slot.
# Apply this in the common corrector, even to short forms and formal address.
POWER_STEMS = {verb: match[0] for verb in ENDING if (match := re.match(r"(?:aus|ein|an|ab)[msk]", verb))}
DIRECTION = frozenset(
    "heller dunkler waermer kaelter kuehler lauter leiser brighter dimmer warmer cooler louder quieter".split()
)
PROPERTIES = frozenset("helligkeit lautstaerke brightness volume".split())
FILLER = frozenset({"bitte", "please"})
JOIN = LEADING | ENDING | DIRECTION | PROPERTIES | FILLER
INTENT = re.compile(
    r"\b(?:an|ein|ab|aus|auf|um|on|off|to|prozent|percent|kelvin|helligkeit|lautstaerke|heller|dunkler|leiser|lauter|waermer|kaelter|kuehler|brighter|dimmer|louder|quieter|cooler|warmer|licht|lampe)\b"
)
NO_REQUEST = re.compile(
    r"\b(?:weil|falls|bevor|sobald|ob|soll\w*|moeglich|muesste|sagte|meinte|zitat|wissen|gefragt|gesagt|erklaer\w*|angeblich|jemand|denke|should|might|would have|whether|said|asked)\b"
)
FOLLOW_PARTICLES = re.compile(
    r"^(?:(?:so|okay|ok|also|actually) )?(?:(?:und|and) )?(?:(?:jetzt|nun|now) )?"
)
VERB = re.compile(
    r"^(?:schalte?|schalten sie|mach(?:e|en sie)?|stell(?:e|en sie)?|setze?|knipse?|dimme?|halbier(?:e)?|dreh(?:e)?|turn|set|switch|make|dim|halve)\b"
)
READ_WORDS = frozenset(
    "leuchtet brennt eingeschaltet ausgeschaltet zustand status zeige zeig derzeit gerade momentan aktuell jetzt eigentlich".split()
)


def _candidate(token, options):
    if (
        token in options
        or token in JOIN
        or len(token) < 4
        or len(token) > 19
        or not token.isalpha()
        or PROTECTED.fullmatch(token)
    ):
        return token
    if token in {
        "licht",
        "noch",
        "macht",
        "stelle",
        "stehe",
        "kann",
        "konnte",
        "schalter",
        "sollte",
        "moechte",
        "schalten",
        "dimmer",
        "weder",
        "immer",
        "sicher",
        "leider",
        "weiter",
        "aelter",
        "schneller",
        "schalte",
        "ich",
        "dann",
        "jetzt",
    }:
        return token
    # Prefer the same initial letter. A short token needs a second exact
    # signal (action, setting, etc.) from the caller.
    hits = {
        w for w in options if w[0] == token[0] and abs(len(w) - len(token)) <= 1 and distance(token, w) == 1
    }
    if any(w in POWER_STEMS and not token.startswith(POWER_STEMS[w]) for w in hits):
        return token
    if options is LEADING and len(hits) > 1:
        # Inflected forms of the same verb can tie.
        stems = {w.removesuffix("e") for w in hits}
        if len(stems) == 1:
            return next(iter(stems))
    return next(iter(hits)) if len(hits) == 1 else token


def repair(token, options):
    """Compare one short alphabetic token against a fixed vocabulary."""
    if len(token) > 19 or not token.isalpha() or token in options:
        return token
    return _candidate(token, options)


def split_words(tokens, options):
    result = []
    i = 0
    while i < len(tokens):
        if (
            i + 1 < len(tokens)
            and tokens[i] + tokens[i + 1] in options
            and not (PROTECTED.fullmatch(tokens[i]) or PROTECTED.fullmatch(tokens[i + 1]))
        ):
            result.append(tokens[i] + tokens[i + 1])
            i += 2
        else:
            result.append(tokens[i])
            i += 1
    return result


def preserved(text, result, known):
    """Prefer a literal registered name over a particle or a corrected verb."""
    if text == result:
        return True
    parts = text.split()
    extended = " " + result + " "
    for i in range(len(parts)):
        for j in range(i + 1, min(i + 12, len(parts)) + 1):
            piece = " ".join(parts[i:j])
            if piece in known and " " + piece + " " not in extended:
                return False
    return True


# Declarative and polite requests must consume the whole utterance. A scalar
# follow-up may omit a target only immediately after a single verified action.
TONE = r"(?:noch |wieder |auch |etwas |ein |kleines |klein |wenig |bisschen |a |bit |little |again |slightly ){0,6}"
GRADE = re.compile(r"(" + TONE + r")([a-z]{5,9})")
EXPLANATION = {
    "heller": "dunkel",
    "dunkler": "hell",
    "leiser": "laut",
    "lauter": "leise",
    "waermer": "kalt",
    "kaelter": "warm",
    "kuehler": "warm",
}


def phrasing(text, *, continuation):
    """Expand only closed request frames, before the ordinary target parser."""
    if m := re.fullmatch(
        r"(?:waerst du|waeren sie) so (?:nett|lieb|freundlich) und (?:wuerdest|wuerden|koenntest|koennten) (?:du |sie )?(.+)",
        text,
    ):
        if m[1].split()[-1] in ENDING and not MULTI.search(m[1]):
            return "koenntest du " + m[1]
    if MULTI.search(text):
        return text
    if m := re.fullmatch(r"get (.+?) (?:turned|switched) (on|off)", text):
        return "turn " + m[1] + " " + m[2]
    if m := re.fullmatch(
        r"ich (?:moechte|will) (.+?) auf (\d{1,3} prozent)(?: helligkeit)? (?:haben|stellen|einstellen|setzen)",
        text,
    ):
        return "stell " + m[1] + " auf " + m[2]
    if m := re.fullmatch(
        r"(?:dreh[e]?|regle|regele) (.+?) auf ((?:volle|halbe|maximale|minimale) [a-z]+)", text
    ):
        if repair(m[2].split()[-1], PROPERTIES) == "helligkeit":
            return "stell " + m[1] + " auf " + m[2]
    if not continuation:
        return text
    if m := re.fullmatch(
        r"ich (?:brauch[e]?|moechte|will) (?:jetzt |nun )?(?:die )?((?:volle|maximale|minimale|halbe) helligkeit)(?: haben)?",
        text,
    ):
        return "stell sie auf " + m[1]
    if m := re.fullmatch(
        r"([a-z]{5,8}) (einschalten|anschalten|abschalten|ausschalten|anmachen|ausmachen)", text
    ):
        if repair(m[1], frozenset({"wieder"})) == "wieder":
            return m[2]
    # Do not silently drop a second clause unless it explains the same
    # adjustment, refers to this device and agrees with the requested direction.
    polite = re.fullmatch(r"geht (?:das|es) (?:auch )?(.+)", text)
    request = re.fullmatch(r"(?:es|die|sie|das|der|er) darf (.+) werden", text)
    reason = re.fullmatch(r"(.+?) (?:die|sie|es|das|der|er) ist (?:mir )?zu ([a-z]+)", text)
    ending = re.fullmatch(r"(.+?) (?:waere gut|waere schoen|again thanks|thanks|danke)", text)
    if found := polite or request or reason or ending:
        if m := GRADE.fullmatch(found[1]):
            direction = repair(m[2], DIRECTION)
            if direction in DIRECTION and (not reason or EXPLANATION.get(direction) == reason[2]):
                head = "kannst du " if polite else ""
                return head + m[1].removeprefix("auch ") + direction
    return text


# Uncontract a request only at the grammatical head, never in the name.
# The imperative and modal paths below still own evidence and resolution.
FINITE = re.compile(
    r"(?:(waerst du so (?:nett|lieb|freundlich) und) )?"
    r"(mach|schalte|knips)(st du|ste|st) (?:mir )?(.+?) (an|ein|aus)"
)


_TRAILING_COURTESY = re.compile(r"(?: (?:mal eben|mal|doch|eben|jetzt|nun|fuer mich|wieder)){1,3}$")


def _power_subject(subject, known, continuation):
    """Peel trailing particles only if a complete exact subject remains."""
    body = _TRAILING_COURTESY.sub("", subject)
    if body == subject:
        return subject
    # Strip a beneficiary only for comparing an exact object. Keep it
    # until the polite-order parser validates the original name span.
    label = re.sub(r"^(?:mir )?(?:das|den|die) ", "", body)
    if (label in known or continuation and body in {"sie", "es", "die"}) and preserved(
        subject, body, known
    ):
        return body
    return subject


def addressed_power(raw, text, known, continuation):
    if not re.fullmatch(r"[a-zäöüß0-9 ,’']+[?!.]?", raw.strip(), re.I):
        return text
    if text.startswith("kannste "):
        return "kannst du " + text[8:]
    if continuation:
        if re.search(r"\bmach['’]s\b", raw, re.I) and re.fullmatch(
            r"mach s (?:wieder )?(?:an|ein|aus)", text
        ):
            return "mach es " + text[7:]
        if re.fullmatch(r"(?:wieder )?(?:an|ein|aus) damit", text):
            return "mach es " + text.split()[-2]
        if re.fullmatch(r"das ganze wieder (?:an|ein|aus)", text):
            return "mach es " + text.rsplit(" ", 1)[1]
    if not (order := FINITE.fullmatch(text)):
        return text
    preface, stem, ending, subject, particle = order.groups()
    if not (preface and ending == "st" or not preface and ending in {"st du", "ste"}):
        return text
    subject = _power_subject(subject, known, continuation)
    if subject in {"die", "den", "ihn", "es", "sie", "das"} and continuation and subject not in known:
        subject = "es"
    elif re.sub("^(?:das|den|die) ", "", subject) not in known:
        return text
    # A finite question alone can ask about routine behaviour. Require
    # address evidence beyond the verb, even when the target is literal.
    if not (
        preface
        or re.search(r"\bbitte\b", raw, re.I)
        or ending == "ste"
        and (" mir " in text or continuation and " wieder " in text)
    ):
        return text
    verb = {"mach": "machen", "schalte": "schalten", "knips": "knipsen"}[stem]
    return f"kannst du {subject} {particle}{verb}"


def manual(raw, known, *, continuation=False):
    """Generate a second grammatical form for the local parsers, never for a model."""
    original = clean(raw.replace("%", " prozent "))
    if (
        len(original) > 220
        or len(original.split()) > 32
        or BLOCK.search(original)
        or NO_REQUEST.search(original)
    ):
        return original
    if re.search(r'["„“”«»‹›;:]', raw) or QUESTION.match(original):
        return original
    # A fronted object followed by a comma and a complete imperative can bind
    # its pronoun locally. Never reuse a previous conversation target here.
    if (
        raw.count(",") == 1
        and not re.fullmatch(r"(?:(?:hey|hallo|hello) )?friday|okay|ok", raw.split(",")[0].strip(), re.I)
        and re.fullmatch(r"[\w -]+,\s*[\w -]+[.!]?", raw.strip())
        and not MULTI.search(original)
        and not re.search(
            r"\b(?:alle|beide|saemtliche|diese|sie|ihn|es|das hier)\b", clean(raw.split(",")[0])
        )
        and (
            order := re.fullmatch(
                r"(schalte?|mache?|knipse?) (es|sie|ihn) (an|ein|aus)", clean(raw.split(",")[1])
            )
        )
    ):
        target = clean(raw.split(",")[0])
        result = f"{order[1]} {target} {order[3]}"
        if target and preserved(original, result, known):
            return result
    text = FOLLOW_PARTICLES.sub("", original, count=1)
    # A leading discourse marker belongs to a single imperative. Interior
    # sequencing, negation, quotes and registered aliases retain their veto.
    if re.match(r"^dann (?:schalte?|knipse?|stelle?|dimme?) ", text):
        text = text[5:]
    text = addressed_power(raw, text, known, continuation)
    text = phrasing(text, continuation=continuation)
    if not text or MULTI.search(text):
        return original
    tokens = split_words(text.split(), JOIN)
    if tokens[0].startswith("k") and len(tokens) > 2 and tokens[1] in {"du", "sie"}:
        # Compare umlauts only in the polite introductory verb.
        key = "koenntest" if tokens[1] == "du" else "koennten"
        if distance(tokens[0], key.replace("oe", "o")) <= 1:
            tokens[0] = key
    if not VERB.match(text) and (INTENT.search(text) or tokens[-1] in ENDING or tokens[-1] in DIRECTION):
        tokens[0] = repair(tokens[0], LEADING)
    tokens[-1] = repair(tokens[-1], ENDING)
    polite = POLITE_COMMAND.fullmatch(" ".join(tokens))
    if "?" in raw and not polite:
        return original
    if polite:
        tokens = polite[1].split()
    if (
        len(tokens) >= 3
        and tokens[-1]
        in {"einschalten", "ausschalten", "anmachen", "ausmachen", "anknipsen", "ausknipsen", "abschalten"}
        and polite
    ):
        tokens = _power_subject(" ".join(tokens[:-1]), known, continuation).split() + tokens[-1:]
    elif (
        len(tokens) >= 4
        and tokens[0] in {"mach", "mache", "schalt", "schalte", "knips", "knipse"}
        and tokens[-1] in {"ein", "an", "aus"}
    ):
        tokens = (
            tokens[:1] + _power_subject(" ".join(tokens[1:-1]), known, continuation).split() + tokens[-1:]
        )
    # Modal particles immediately before the infinitive. Keep literal names.
    if len(tokens) >= 3 and tokens[-1] in ENDING:
        if tokens[-3:-1] == ["mal", "eben"]:
            del tokens[-3:-1]
        elif tokens[-2] in {"mal", "einmal"}:
            del tokens[-2]
    if polite and tokens and tokens[-1] in ENDING:
        # Only a dative beneficiary preceding an explicitly named object.
        # Do not strip arbitrary words from the middle of a label.
        if (
            len(tokens) >= 4
            and tokens[0] == "mir"
            and tokens[1] in {"die", "das", "den"}
            and " ".join(tokens[2:-1]) in known
        ):
            tokens.pop(0)
        if continuation and tokens[:-1] in (["sie", "wieder"], ["ihn", "wieder"], ["es", "wieder"]):
            tokens = ["es", tokens[-1]]
    if not tokens:
        return original
    verb = VERB.match(" ".join(tokens))
    if verb or polite or tokens[-1] in ENDING:
        tokens = [t for t in tokens if repair(t, FILLER) not in FILLER]
    if not tokens:
        return original
    if (
        verb
        or polite
        or len(tokens) <= 4
        or re.search(r"\b(?:ein|einen|etwas|a) (?:tick|wenig|bisschen|bit|little) ", text)
    ):
        slot = -2 if len(tokens) > 1 and tokens[-1] in {"machen", "stellen", "einstellen"} else -1
        tokens[slot] = repair(tokens[slot], DIRECTION)
    if verb or polite or "auf" in tokens:
        tokens = [repair(t, PROPERTIES) if t.startswith(("he", "la", "br", "vo")) else t for t in tokens]
    text = " ".join(tokens)
    if verb:
        start = verb[0]
        body = text[len(start) :].strip()
        body = re.sub(r"^(?:(?:mir|doch|mal|jetzt|nun) )+", "", body)
        body = re.sub(
            r" (?:doch |jetzt |nun |mal |wieder |nochmal )+(?=(?:aus|an|ein|ab|off|on)$|auf |um |to |(?:etwas )?(?:heller|dunkler|leiser|lauter|waermer|kaelter)$)",
            " ",
            body,
        )
        body = re.sub(r"^(?:meine?n?|my) ", "", body)
        body = re.sub(r"^(on|off) my ", r"\1 ", body)
        if start in {"stellen sie", "machen sie"}:
            start = "stell" if start.startswith("stell") else "mach"
        body = re.sub(r" (?:hier )?im haus (?=\w+ (?:an|ein|aus)$)", " ", body)
        body = re.sub(r"^im haus (?=(?:die |das |den )?\w+ (?:an|ein|aus)$)", "", body)
        body = re.sub(r"^(?:die |the )?(?:helligkeit|brightness) (?:der|von|des|of) ", "", body)
        body = re.sub(r"^the volume (?:of |on )?", "volume of ", body)
        body = re.sub(r"^mal ", "", body)
        if continuation:
            body = re.sub(r"^(die|sie|es|ihn|das) gleich (?=(?:wieder )?(?:an|ein|aus)$)", r"\1 ", body)
        body = (
            re.sub(r"^(?:ihre|seine|its) (?:current |aktuelle )?(?:helligkeit|brightness)$", "es", body)
            if start.startswith(("halbier", "halve"))
            else body
        )
        body = re.sub(
            r"^(?:die|den|ihn|sie|es|it|them|das) (?:wieder |back )?(?=aus$|an$|ein$|on$|off$)", "es ", body
        )
        body = re.sub(r"^(?:den|die|das|ihn|sie|es|it) (?:jetzt |nun |wieder |doch |noch )+", "es ", body)
        body = re.sub(r" (?:aufs|auf das) (maximum|minimum)$", r" auf \1", body)
        if start.startswith(("schalt", "knips")):
            body = re.sub(r" ab$", " aus", body)
        text = start + " " + body
    text = re.sub(r" hier (?=im |in der |in the )", " ", text)
    text = re.sub(r"^ein klein wenig ", "ein wenig ", text)
    text = re.sub(
        r"^(?:noch |wieder )+(?=(?:auf |ein |einen |etwas |heller|dunkler|leiser|lauter))", "", text
    )
    text = re.sub(
        r"^(?:wieder |noch einmal |nochmal |erneut |einmal )?(abschalten|ausschalten|ausmachen|ausknipsen|anschalten|einschalten|anmachen|anknipsen)$",
        lambda m: "aus" if m[1].startswith(("ab", "aus")) else "ein",
        text,
    )
    text = re.sub(r"^(?:die |the )?(lautstaerke|volume) (?:auf|to) ", r"stell \1 auf ", text)
    if re.fullmatch(r"(?:auf )?\d{1,3} (?:prozent|percent) (?:einstellen|stellen|setzen)", text):
        text = "stell sie " + text.rsplit(" ", 1)[0]
    if match := re.fullmatch(
        r"(.+?) (auf \d{1,3} prozent|auf \d{3,5} kelvin|auf (?:maximale|volle|minimale|halbe) helligkeit) (?:stellen|einstellen|setzen|dimmen)",
        text,
    ):
        text = "stell " + match[1] + " " + match[2]
    elif re.fullmatch(
        r"auf (?:maximale|volle|minimale|halbe) helligkeit (?:stellen|einstellen|setzen)", text
    ):
        text = "stell sie " + text.rsplit(" ", 1)[0]
    if re.fullmatch(r"(?:(?:die |das |den )?[\w.]+ )?auf \d{3,5} kelvin", text):
        text = "stell " + text
    if not verb and re.fullmatch(
        r"(?:[a-z.]+ ){0,3}(?:etwas |ein wenig |ein bisschen |a bit )?(?:heller|dunkler|waermer|kaelter|leiser|lauter) machen",
        text,
    ):
        text = "mach " + text.removesuffix(" machen")
    if polite and text.endswith((" runterdrehen", " aufdrehen")):
        text = text.rsplit(" ", 1)[0] + (" leiser" if text.endswith(" runterdrehen") else " lauter")
    if polite:
        text = re.sub(r"^(?:(?:mir|mal|einmal) ){1,3}(?=im |in der )", "", text)
        if location := re.fullmatch(
            r"(im|in der) (.+?) (?:mal )?(?:das )?licht (anmachen|machen|einschalten|anschalten|ausschalten|ausmachen)",
            text,
        ):
            direction = "aus" if location[3].startswith("aus") else "ein"
            text = f"schalte das licht {location[1]} {location[2]} {direction}"
    if polite:
        text = polite[0].removesuffix(polite[1]) + text
    if text != original and preserved(original, text, known):
        return text.strip()
    return original


CLIMATE = frozenset(
    "temperatur raumtemperatur lufttemperatur luftfeuchtigkeit luftfeuchte feuchtigkeit feuchte kohlendioxid kohlenstoffdioxid temperature humidity".split()
)
READ_PARTICLES = re.compile(
    r"\b(?:gerade|aktuell|momentan|derzeit|jetzt|nun|immer noch|noch|schon|wirklich|tatsaechlich|wieder|denn|im moment|currently|still|right now|now|at the moment)\b"
)


# Separate speech acts from object labels. In particular an embedded question
# ending in "an ist" must never be treated as an instruction to switch on.
READ_FRAME = re.compile(
    r"(?:(?:waerst du so (?:nett|lieb|freundlich) und (?:wuerdest|koenntest)(?: du)?|"
    r"kannste|kannst du|koenntest du|wuerdest du) (?:mir )?(?:mal |einmal )?"
    r"(?:sagen|nachsehen|nachschauen|pruefen|gucken|schauen)"
    r"|weisst du|(?:guckst du|schaust du|(?:guck|schau|sieh|pruef|sag)e?)(?: mal mir| mir mal| mir| mal)?(?: nach)?) ob (.+)"
)
READ_STATE = r"(?:an|ein|aus|eingeschaltet|ausgeschaltet|angeschaltet|abgeschaltet)"
READ_VERB = r"(?:brennt|leuchtet|laeuft|leuchten|brennen|laufen)"


def embedded_state(clause: str) -> str | None:
    """Return a direct state question, preserving the subject and the predicate."""
    if m := re.fullmatch(rf"(.+?) ({READ_STATE}(?: oder {READ_STATE})?) (ist|sind)", clause):
        return f"{m[3]} {m[1]} {m[2]}"
    if m := re.fullmatch(rf"(.+?) ({READ_VERB})", clause):
        return f"{m[2]} {m[1]}"
    return None


def state_clause(s):
    """Project one whole current-state question onto its grammatical subject."""
    s = re.sub(r"^ist s ", "ist das ", s)
    if embedded := READ_FRAME.fullmatch(s):
        s = embedded_state(embedded[1]) or s
    if m := re.fullmatch(r"wie sieht(?: s| es) (?:beim|bei) (.+?) aus", s):
        return "welchen zustand hat " + m[1]
    if m := re.fullmatch(rf"({READ_VERB}) (.+?) oder ist (?:das|es|sie) (?:an|aus)", s):
        return f"{m[1]} {m[2]}"
    if m := re.fullmatch(rf"(ist|sind) (.+?) ({READ_STATE}) oder ({READ_STATE})", s):
        return f"{m[1]} {m[2]} {m[3]}"
    return s


def state_target(text, known):
    """Recognize a question about an observed state. Never return an action."""
    if len(text) > 200 or re.search(
        r"\b(?:gestern|heute|yesterday|morgen|war|wann|nachts|when|warum|why|waere|would|wenn|if)\b", text
    ):
        return None
    if not re.match(
        r"^(?:(?:sag mal|und) )?(?:ist|sind|welche\w*|leu\w+|laeuft|brennt|is|are|does|did|hat|wie|waerst|weisst|kannste?|koenntest|wuerdest|gucke?|guckst|schaust|schaue?|sieh|pruefe?|sage?)\b",
        text,
    ):
        return None
    s = re.sub(r"^(?:sag mal |und )", "", text)
    s = " ".join(repair(w, READ_WORDS) for w in split_words(s.split(), READ_WORDS | {"tatsaechlich"}))
    if s.startswith(
        (
            "ist ",
            "sind ",
            "leuchtet ",
            "brennt ",
            "wie ",
            "weisst ",
            "kann",
            "sag",
            "guck",
            "schau",
            "waerst ",
            "koenntest ",
            "wuerdest ",
            "pruef",
            "sieh",
        )
    ):
        s = " ".join(
            w
            for w in s.split()
            if w != "zufaellig" and not (w.startswith("eig") and distance(w, "eigentlich") <= 1)
        )
    s = state_clause(" ".join(READ_PARTICLES.sub(" ", s).split()))
    if not preserved(text, s, known):
        return None
    if m := re.fullmatch(
        rf"(?:{READ_VERB}|welchen (?:zustand|status) hat|what is the (?:state|status) of) (.+)", s
    ):
        return m[1]
    if re.fullmatch(
        r"(?:wie ist (?:ihr|sein|der) (?:zustand|status)|hat das (?:ein|aus)schalten geklappt|did it (?:turn|switch) (?:on|off))",
        s,
    ):
        return "es"
    if m := re.fullmatch(
        rf"(?:ist|sind|is|are) (.+?) (?:{READ_STATE}|(?:switched |turned )?(?:on|off))",
        s,
    ):
        if room := re.fullmatch(
            r"(im|in der|in the) (.+?) (?:die |das |the )?(licht|lampe|beleuchtung|light|lamp)", m[1]
        ):
            return f"{room[3]} {room[1]} {room[2]}"
        return m[1]
    return None


def measurement(text, known):
    """Read-only spelling pass. Preserve explicit IDs and all names."""
    if len(text) > 200 or re.search(
        r"\b(?:wie funktioniert|erkl\w*|how does|what is a|was ist eine?)\b", text
    ):
        return text
    parts = split_words(text.split(), CLIMATE | {"messwert", "zimmer"})
    s = " ".join(
        repair(w, CLIMATE) if w.startswith(("t", "f", "k", "r", "l", "h")) and len(w) >= 6 else w
        for w in parts
    )
    if (
        (m := re.match(r"^wie (w[a-z]{3,4}) ist ", s))
        and m[1] not in {"wahr", "wann", "weit"}
        and distance(m[1], "warm") == 1
    ):
        s = "wie warm ist " + s[m.end() :]
    s = re.sub(r"^wieviel grad\b", "wie viel grad", s)
    s = re.sub(r"^how hot (?:is|are)\b", "how warm is", s)
    s = re.sub(r"\b(?:im (?:gleichen|selben) raum|in dem zimmer|in the same room)\b", "dort", s)
    if m := re.fullmatch(
        r"(im|in der) (.+?) haette ich gern (?:die |den )?(?:aktuelle[n]? )?(temperatur|luftfeuchtigkeit|feuchte|co2)",
        s,
    ):
        s = f"{m[3]} {m[1]} {m[2]}"
    if s and distance(s.split()[-1], "zimmer") <= 1:
        if s.rsplit(" ", 1)[0].endswith(" in dem"):
            s = s.rsplit(" ", 3)[0] + " dort"
    return s if preserved(text, s, known) else text


TIME_LABELS = frozenset(
    "minute minuten minutes sekunde sekunden second seconds stunde stunden hour hours tage tagen days".split()
)
SETTING_LABELS = frozenset("kelvin prozent prozentpunkte percent percentage".split())
VALUE_LABELS = TIME_LABELS | SETTING_LABELS
UNIT_CONTEXT = re.compile(
    r"\b(?:timer|timers|remind|reminder|erinner\w*|schalt\w*|knips\w*|stell\w*|setz\w*|dimm\w*|mach\w*|dreh\w*|turn|set|switch|increase|reduce|extend|shorten|verlaenger\w*|verkuerz\w*|auf|um|by|in|nach|for|after)\b"
)


def unit_candidates(token):
    """Candidates are only evidence of a possible typo, never a corrected parameter."""
    if " " in token:
        joined = token.replace(" ", "")
        return {joined} if joined in VALUE_LABELS else set()
    if not token.isalpha() or not 4 <= len(token) <= 14 or token in VALUE_LABELS:
        return set()
    return {
        label
        for label in VALUE_LABELS
        if len(label) >= 5 and token[:1] == label[:1] and distance(token, label) == 1
    }


def uncertain_unit(text, known):
    """Veto an apparent unit error after a quantity, without choosing a corrected value."""
    if len(text) > 350 or not UNIT_CONTEXT.search(text):
        return False
    from .durations import FRACTIONS, SMALL

    parts = text.split()
    for i in range(1, len(parts)):
        quantity = parts[i - 1]
        if not (quantity.isdecimal() or quantity in SMALL or quantity in FRACTIONS):
            continue
        token = parts[i]
        if token in VALUE_LABELS or token in known:
            continue
        if not token.isalpha():
            continue
        if (i + 1 < len(parts) and unit_candidates(token + " " + parts[i + 1])) or unit_candidates(token):
            return True
    return False
