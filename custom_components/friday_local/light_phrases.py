"""Conservative surface forms for a literal light or a single verified reference.

Return a form for the existing action parser. Nothing here chooses a service,
authorizes a device, resolves a fuzzy name or edits a numeric setting.
"""

import re

from .intents import BLOCK, MULTI, POLITE_COMMAND, QUESTION, invalid_setting
from .language import frame_word
from .model import Rejected, words
from .spoken import NO_REQUEST

CUE = re.compile(
    r"\b(?:an|ein|aus|on|off|einschalten|anschalten|ausschalten|abschalten|ausmachen|anmachen|"
    r"prozent|percent|kelvin|k|[ae][a-z]{3,8}halten|[ae][a-z]{5,10}tten)\b"
)
FRAME = frozenset(
    "jetzt wieder bitte kannst koenntest wuerdest helligkeit farbtemperatur lichtfarbe "
    "einstellen dimmen dimme regle aendere einschalten anschalten ausschalten abschalten".split()
)
ON = {"an", "ein", "on", "einschalten", "anschalten", "anmachen"}
POWER = re.compile(
    r"(?:(?:schalte?|knipse?|mache?) @ (an|ein|aus)|"
    r"@ (einschalten|anschalten|ausschalten|abschalten|anmachen|ausmachen)|"
    r"(?:turn|switch) @ (on|off)|(?:turn|switch) (on|off) @)"
)
# The target marker appears exactly once. A numeric operand is copied from
# the unmodified token stream after the original spelling has been checked.
LEVEL = re.compile(
    r"(?:(?:(?:stelle?|setze?|dimme?|regle|regele|aendere|mache?) )?"
    r"@ auf (?:exakt |genau )?([0-9]{1,3}) prozent(?: helligkeit)?(?: ein| stellen| setzen| einstellen| dimmen| herunter)?"
    r"|mache? @ ([0-9]{1,3}) prozent hell"
    r"|(?:dim|adjust|set|change) @ to (?:exactly )?([0-9]{1,3}) percent)"
)
TEMP = re.compile(
    r"(?:(?:(?:stelle?|setze?|aendere|regle|gib) )?"
    r"@ (?:auf )?([0-9]{3,5}) (?:kelvin|k)(?: ein| um| einstellen| setzen| stellen)?"
    r"|(?:set|change|adjust) @ to ([0-9]{3,5}) (?:kelvin|k)"
    r"|make @ ([0-9]{3,5}) (?:kelvin|k))"
)
PRONOUN = re.compile(r"\b(?:sie|diese|ihr|es|it|davon)\b")
COURTESY = re.compile(r"\b(?:fuer mich|for me|mir|bitte|please|mal|doch|eben|jetzt|nun|noch einmal|now)\b")
RAW = re.compile(r"[\w\s%]+(?:,\s*(?:bitte|please))?[?!.]?", re.I)
UNSAFE = re.compile(
    r"\b(?:alle|beide|saemtliche|all|both|ich|wir|er|jemand|sagen|zitat|nur|gleichzeitig|"
    r"beispiel|vielleicht|spaeter|morgen|nachher|moechte|koennte|soll|sollen|will|sollte|"
    r"erst|wenn|lassen|whether|they|he|she|might|said|should)\b"
)


def _literal(tokens, known):
    """Match complete names in the index, including blocked names and aliases."""
    hit = None
    for i in range(len(tokens)):
        for end in range(i + 1, len(tokens) + 1):
            label = " ".join(tokens[i:end])
            if label not in known:
                continue
            if hit is not None:
                # A nested or second name might identify another device.
                return False
            hit = (i, end, label)
    return hit


def _target(tokens, catalog, previous):
    found = _literal(tokens, catalog.exact_names)
    if found is False:
        return None
    if found:
        i, end, label = found
        keys = catalog.exact_names[label]
        if len(keys) != 1 or label in {"it", "sie", "die", "es", "ihr", "diese", "davon"}:
            return None
        item = catalog.items.get(next(iter(keys)))
        if not item or item.domain != "light":
            return None
        tokens = tokens[:i] + ["@"] + tokens[end:]
        subject = label
    elif previous:
        item = catalog.items.get(previous[0])
        if not item or item.domain != "light" or item.identity != previous[1]:
            return None
        subject = "es"
        if "es" in catalog.exact_names:
            return None
    else:
        return None
    text = " ".join(tokens)
    if found:
        # Keep the location bound to the named light. A different area,
        # or any additional word, cannot be absorbed into the target.
        for area in (item.area, *item.area_aliases):
            room = words(area)
            if room:
                text = re.sub(
                    r"\b(?:im|in der|in dem|in the) " + re.escape(room) + r" (?=(?:(?:die|das|the) )?@)",
                    "",
                    text,
                    count=1,
                )
                if re.fullmatch(
                    r"(?:please )?(?:turn|switch) (?:the )?@ (?:light )?(?:on|off) in (?:the )?"
                    + re.escape(room)
                    + r"(?: please)?",
                    text,
                ):
                    text = text.rsplit(" in ", 1)[0].replace("@ light ", "@ ")
                    break
    else:
        text = PRONOUN.sub("@", text)
        text = re.sub(r"\bthat one\b", "@", text)
        text = re.sub(r"\bihre (helligkeit|farbtemperatur|lichtfarbe)\b", r"@ \1", text)
    return " ".join(frame_word(w, FRAME) for w in text.split()), subject


def _property(text, prop):
    text = re.sub(r"(?:die |the )?" + prop + r"(?: (?:der|des|bei|von|of))? @", "@", text)
    return re.sub(r"@ (?:die )?" + prop + r"\b", "@", text)


def lower_level(raw, text, catalog, previous):
    """An explicit lower endpoint, never a delta or an implicit switch-on."""
    if (
        not previous
        or len(raw) > 100
        or not text.startswith(("reduzier", "senk", "lower ", "reduce "))
        or not RAW.fullmatch(raw.strip())
        or "?" in raw
        or invalid_setting(raw)
    ):
        return None
    target = _target(words(raw.replace("%", " prozent ")).split(), catalog, previous)
    if not target or target[1] != "es":
        return None
    frame = " ".join(w for w in target[0].split() if w not in {"bitte", "please"})
    match = re.fullmatch(
        r"(?:(?:reduziere?|senke?) @ auf ([0-9]{1,3}) prozent(?: helligkeit)?|"
        r"(?:lower|reduce) @ to ([0-9]{1,3}) percent(?: brightness)?)",
        frame,
    )
    if match and 1 <= (value := int(match[1] or match[2])) <= 100:
        return value
    return None


def light_form(raw, text, catalog, previous=None):
    """Consume one complete request and leave all other inputs to the router."""
    if len(raw) > 165 or not CUE.search(text) or not RAW.fullmatch(raw.strip()) or invalid_setting(raw):
        return None
    if BLOCK.search(text) or QUESTION.match(text) or NO_REQUEST.search(text) or UNSAFE.search(text):
        return None
    tokens = words(raw.replace("%", " prozent ")).split()
    if not 2 <= len(tokens) <= 18 or any(ch.isnumeric() and ch not in "0123456789" for ch in raw):
        return None
    target = _target(tokens, catalog, previous)
    if not target:
        return None
    frame, label = target
    frame = re.sub(r"^(?:und jetzt |dann |jetzt |nun |now )", "", frame)
    if MULTI.search(frame):
        return None
    if label == "es":
        frame = re.sub(
            r"^die (kannst|koenntest|wuerdest) du (?:wieder )?((?:ein|an|aus|ab)schalten)$",
            r"\1 du @ \2",
            frame,
        )
    polite = POLITE_COMMAND.fullmatch(frame)
    if "?" in raw and not polite:
        return None
    if polite:
        frame = polite[1]
    frame = " ".join(COURTESY.sub(" ", frame).split())
    frame = re.sub(r"\b(?:bei der|bei dem|die|der|das|dem|den|the) @", "@", frame)
    if label == "es":
        frame = re.sub(
            r"\bdie (?=(?:wieder |gleich )?(?:aus|an|ein|ausmachen|ausschalten|einschalten)$)", "@ ", frame
        )
    frame = re.sub(r"^((?:turn|switch) @ (?:on|off)) again$", r"\1", frame)
    power = frame.replace("@ wieder ", "@ ").replace("@ back ", "@ ")
    if match := POWER.fullmatch(power):
        action = next(x for x in match.groups() if x)
        if polite and action in {"an", "ein", "aus"}:
            return None
        if polite:
            return "kannst du " + label + (" einschalten" if action in ON else " ausschalten")
        if "?" in raw:
            return None
        return "schalte " + label + (" ein" if action in ON else " aus")
    if len(re.findall(r"[0-9]+", raw)) != 1:
        return None
    if label == "es" and "@" not in frame:
        if re.fullmatch(r"(?:die )?helligkeit auf [0-9]{1,3} prozent", frame):
            frame = "@ auf " + frame.split(" auf ")[1]
        elif re.fullmatch(r"[0-9]{3,5} kelvin einstellen", frame):
            frame = "@ auf " + frame
    if "@" not in frame:
        return None
    if m := LEVEL.fullmatch(_property(frame, r"(?:helligkeit|brightness)")):
        value = next(x for x in m.groups() if x)
        if not 1 <= int(value) <= 100:
            return None
        if polite:
            return f"kannst du {label} auf {value} prozent dimmen"
        return f"stell {label} auf {value} prozent"
    if not polite and (
        m := TEMP.fullmatch(_property(frame, r"(?:farbtemperatur|lichtfarbe|colou?r temperature)"))
    ):
        value = next(x for x in m.groups() if x)
        return f"stell {label} auf {value} kelvin"
    return None


def _named_light(catalog, label):
    """Return one exact primary name. The router must still restore and authorize it."""
    keys = catalog.exact_names[label]
    item = catalog.items.get(next(iter(keys))) if len(keys) == 1 else None
    if not item or item.domain != "light" or words(item.name) != label:
        raise Rejected("which_target")
    return item.entity_id, item.identity


def _english_order(raw, catalog, previous):
    """Keep punctuation and word order intact, including contracted 'would'."""
    match = re.fullmatch(
        r"(?:now )?i(?: need| would like|['’]d like) you to (?:switch|turn) "
        r"(?:(on|off) (.+?)|(.+?) (on|off))(?: now)?[.!]?",
        raw.strip(),
        re.I,
    )
    if not match:
        return None
    target = match[2] or match[3]
    if not re.fullmatch(r"[^\W_]+(?:[ -][^\W_]+){0,7}", target):
        raise Rejected("which_target")
    action = (match[1] or match[4]).lower()
    found = _literal(words(raw).split(), catalog.exact_names)
    if target.lower() == "it":
        # Only the object position ("turn it off") refers to the previous light.
        if match[1] or not previous or found is not None:
            raise Rejected("which_target")
        item = catalog.items.get(previous[0])
        if not item or item.domain != "light" or item.identity != previous[1]:
            raise Rejected("which_target")
        return previous, action
    label = words(target).removeprefix("the ")
    if (
        not found
        or label != found[2]
        or UNSAFE.search(label)
        or label in {"light", "lamp", "licht", "lampe"}
        or re.search(
            r"\b(?:it|this|that|them|these|those|the|one|on|off|now|later|soon|in|after|at|before|"
            r"tomorrow|today|tonight|please|lights|lamps|group|switch|turn|only|again|back)\b",
            label,
        )
    ):
        raise Rejected("which_target")
    return _named_light(catalog, label), action


def addressed_light(raw, text, catalog, previous):
    """Recognize only a direct order for one literal light or a bound follow-up."""
    if len(raw) > 160 or not ("dass du " in text or "gleich wieder " in text or "you to " in text):
        return None
    if BLOCK.search(text) or MULTI.search(text):
        return None
    if "you to " in text:
        return _english_order(raw, catalog, previous)
    if re.fullmatch(
        r"(?:die|sie|es|diese) gleich wieder (?:ausmachen|abschalten|ausschalten|ausknipsen)", text
    ):
        if not re.fullmatch(r"[a-zäöüß ]+[.!]?", raw.strip(), re.I):
            return None
        if not previous or _literal(words(raw).split(), catalog.exact_names) is not None:
            raise Rejected("which_target")
        item = catalog.items.get(previous[0])
        if not item or item.domain != "light" or item.identity != previous[1]:
            raise Rejected("which_target")
        return previous, "off"
    if not re.fullmatch(
        r"ich (?:möchte|moechte|will)(?: gerne?)?,? +dass du [\w -]+[.!]?", raw.strip(), re.I
    ):
        return None
    match = re.fullmatch(
        r"ich (?:moechte|will)(?: gerne?)? dass du (?:(?:die|den|das) )?(.+?) ((?:ein|an|aus|ab)schaltest|(?:an|aus)machst)",
        text,
    )
    if not match:
        return None
    label = match[1]
    found = _literal(words(raw).split(), catalog.exact_names)
    if (
        not found
        or label != found[2]
        or UNSAFE.search(label)
        or label in {"licht", "lampe"}
        or re.search(
            r"\b(?:sie|es|das|die|den|diese|irgendwann|gleich|jetzt|nach|vor|in|um|gruppe|lichter|lampen)\b",
            label,
        )
    ):
        raise Rejected("which_target")
    return _named_light(catalog, label), "on" if match[2].startswith(("ein", "an")) else "off"
