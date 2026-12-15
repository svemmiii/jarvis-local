"""Conservative surface forms for a literal light or a single verified reference.

Return a form for the existing action parser. Nothing here chooses a service,
authorizes a device, resolves a fuzzy name or edits a numeric setting.
"""

import re

from .intents import BLOCK, MULTI, POLITE_COMMAND, QUESTION, invalid_setting
from .language import distance, frame_word, umlaut_word
from .levels import DIRECTIONS, SMALL, Relative
from .model import Rejected, words
from .spoken import FINITE, NO_REQUEST, POWER_STEMS, repair, split_words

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


def literal_span(tokens, known):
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
    found = literal_span(tokens, catalog.exact_names)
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


_SPOKEN_STEP = re.compile(
    r"(?:(?:sie|es|die|das ganze) )?(?:(?:fuer mich|mal eben|mal|doch|noch|wieder|jetzt|nun) ){0,4}"
    r"(?:" + SMALL + r"|ein (?:kleines )?stueck(?:chen)?|(?:einen|nen) (?:tick(?:en)?|hauch)) "
    r"(heller|dunkler|waermer|kuehler|kaelter|runter|rauf|runterdimmen|raufdimmen)"
    r"(?: (machen|stellen|dimmen))?"
)


def small_step(raw, text, known):
    """Only for the current confirmed lamp. Distinguish dimming from a plain direction."""
    if len(raw) > 125 or not re.fullmatch(
        r"[a-zäöüß ,]+[?!.]?", re.sub(r"(?<= )['’](?=nen )", "", raw.strip()), re.I
    ):
        return None
    if BLOCK.search(text) or len(text.split()) > 18:
        return None
    body = re.sub(r"^(?:und )?(?:dann |jetzt |nun )?", "", text)
    polite = POLITE_COMMAND.fullmatch(body)
    if "?" in raw and not polite:
        return None
    verb = re.match(r"^(mache?|stelle?|dimme?) ", body)
    if polite:
        body = polite[1]
    elif verb:
        body = body[verb.end() :]
    elif "bitte" not in words(raw).split():
        return None
    if not (match := _SPOKEN_STEP.fullmatch(body)):
        return None
    if literal_span(words(raw).split(), known) is not None:
        raise Rejected("which_target")
    direction, ending = match.groups()
    if bool(polite) != bool(ending or direction.endswith("dimmen")):
        return None
    if direction.startswith(("runter", "rauf")):
        if not (
            verb
            and verb[1].startswith("dimm")
            or polite
            and (direction.endswith("dimmen") or ending == "dimmen")
        ):
            return None
        return "brightness", Relative(5 if direction.startswith("rauf") else -5)
    metric, sign = DIRECTIONS[direction]
    return metric, Relative(sign * 5)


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


_HEAD = frozenset({"mach", "mache", "schalte", "schalt", "knipse", "knips"})
_MODAL = frozenset({"kannst", "koenntest"})
_PARTICLES = frozenset({"jetzt", "bitte"})
_FINAL = frozenset({"anmachen", "ausmachen", "einschalten", "anschalten", "ausschalten", "abschalten"})
_WRITTEN = re.compile(r"(?:(?:(?:hey |hallo )?friday|ok|okay),\s*)?[a-zäöüß0-9 ]+[?!.]?", re.I)


def ambiguous_power(raw, text):
    """Ask for a fresh instruction without parsing any target."""
    if (
        len(text) > 165
        or BLOCK.search(text)
        or not re.fullmatch(r"[a-zäöüß0-9 ,]+[?!.]?", raw.strip(), re.I)
    ):
        return False
    if raw.strip().endswith("?") and re.fullmatch(
        r"und (?:jetzt |nun )?(?:wieder |erneut |noch ?mal )?(?:an|ein|aus)", text
    ):
        return True
    return bool(
        text.startswith(("mach ", "mache ", "schalt ", "schalte ", "knips ", "knipse ", "soll ", "sollen "))
        and re.search(
            r" (?:(?:an|ein) oder (?:lieber |doch )?aus|aus oder (?:lieber |doch )?(?:an|ein))(?: lassen)?$",
            text,
        )
    )


def uncertain_direction(text):
    """Stop a fuzzy infinitive before another parser infers an action.

    A prefix like ein-, an- or aus- and the first letter of its stem must be
    intact. A clarification is stateless and cannot be accepted by just 'yes'.
    """
    if len(text) > 220 or not text.endswith(("n", "e")):
        return False
    parts = text.split()
    if not 2 <= len(parts) <= 32 or parts[-1] in POWER_STEMS:
        return False
    ending = parts[-1]
    if not ending.startswith(("a", "e")) or not ending.isalpha() or not 6 <= len(ending) <= 13:
        return False
    if BLOCK.search(text) or MULTI.search(text) or NO_REQUEST.search(text) or UNSAFE.search(text):
        return False
    return any(
        not ending.startswith(stem) and distance(ending, verb) <= 1 for verb, stem in POWER_STEMS.items()
    )


def located_swap(raw, text, catalog):
    """Keep the original area-qualified light parser for a unique adjacent swap.

    The usual spelling corrector may never infer a direction here. Require two
    literal bindings, no pronoun and an intact letter inventory. The original
    parser must independently consume the entire request, including the area.
    """
    tokens = text.split()
    ending = tokens[-1]
    corrected = frame_word(ending, _FINAL)
    if corrected == ending or len(corrected) != len(ending) or not POLITE_COMMAND.fullmatch(text):
        return None
    match = literal_span(tokens, catalog.exact_names)
    if not match:
        return None
    start, end, label = match
    keys = catalog.exact_names[label]
    if end != len(tokens) - 1 or len(keys) != 1:
        return None
    item = catalog.items.get(next(iter(keys)))
    if not item or not item.area or item.domain != "light" or words(item.name) != label:
        return None
    if not re.fullmatch(
        r"\w+ (?:du|sie) (?:im|in der|in dem) " + re.escape(words(item.area)) + r"(?: (?:die|das|den))?",
        " ".join(tokens[:start]),
    ):
        return None
    return light_form(raw, text, catalog)


def rephrase_power(text, known, *, raw=""):
    """Offer a fresh start for a failed local parse, never a confirmable action."""
    if len(text) > 165 or BLOCK.search(text) or NO_REQUEST.search(text) or UNSAFE.search(text):
        return False
    parts = text.split()
    if not 3 <= len(parts) <= 16:
        return False
    ending = parts[-1]
    if not (
        FINITE.fullmatch(text)
        or MULTI.search(text)
        and ending in {"an", "ein", "aus"}
        and re.search(r"\b(?:mache?|schalte?|knipse?)\b", text)
        or parts[0].startswith("k")
        and "du" in parts[:3]
        and ending not in _FINAL
        and (
            any(distance(ending, verb) <= 1 for verb in _FINAL)
            # A single umlaut becomes two letters during normalisation.
            # Only improve the request to repeat. The original, unchanged
            # text still has to qualify independently for any reference.
            or raw
            and _WRITTEN.fullmatch(raw.strip())
            and umlaut_word(raw, ending, _FINAL) in _FINAL
        )
    ):
        return False
    return bool(literal_span(parts, known))


def _modal_question(head, tail):
    """Recognize the grammar of a rejected request, never its polarity.

    Permit up to two damaged tokens, including the unresolved infinitive.
    No part of this comparison can yield an executable verb.
    """
    modal, sep, pronoun = head.partition(" ")
    if not sep or pronoun != "du":
        return False
    if modal != "wuerdest" and repair(modal, _MODAL) not in _MODAL:
        return False
    ending = tail[-1]
    if ending in {"abmachen", "aufmachen", "zumachen"}:
        return False
    # Keep a complete stem or its exact letter inventory in an adjacent
    # swap. A different verb like "auslachen" establishes no reference.
    if not any(
        distance(ending, word) <= 1
        and (ending.endswith(("machen", "schalten")) or sorted(ending) == sorted(word))
        for word in _FINAL
    ):
        return False
    particles = split_words(tail[:-1], _PARTICLES)
    repaired = [repair(word, _PARTICLES) for word in particles]
    edits = (modal not in _MODAL and modal != "wuerdest") + (ending not in _FINAL)
    edits += len(tail) - 1 - len(particles)
    edits += sum(a != b for a, b in zip(particles, repaired, strict=True))
    return edits <= 2 and bool(
        re.fullmatch(
            r"(?:(?:doch|mal|eben|jetzt|nun|bitte|fuer mich) ){0,4}", "".join(w + " " for w in repaired)
        )
    )


_PREFACE = re.compile(r"gehe? (?:mal )?hin und ")


def direction_subject(raw, text, catalog):
    """Keep only an exact single light for a new, explicit direction.

    Called for an already rejected order. A device, its location or a
    direction may not be inferred from a repair. In particular 'auslachen'
    has no intact switching stem. Never extract a target from a quote.
    """
    if (
        len(raw) > 165
        or not _WRITTEN.fullmatch(raw.strip())
        or BLOCK.search(text)
        or NO_REQUEST.search(text)
        or UNSAFE.search(text)
        or not 3 <= len(parts := text.split()) <= 16
    ):
        return None
    known = catalog.exact_names
    source = literal_span(words(raw).split(), known)
    span = literal_span(parts, known)
    if not span or not source or span[2] != source[2]:
        return None
    start, end, label = span
    if label in {"licht", "lampe", "es", "sie", "ihn", "das", "die"} or not start or end >= len(parts):
        return None
    head = " ".join(parts[:start])
    head = re.sub(r" (?:die|das|den)$", "", head)
    # A finite verb without enough evidence of direct address, or a motion
    # preface. A second device action is never an admissible preface.
    if parts[-1] in {"an", "ein", "aus"}:
        prefix = _PREFACE.match(head)
        if prefix:
            if not re.fullmatch(r"mache?|schalte?|knipse?", head[prefix.end() :]) or MULTI.search(label):
                return None
        elif not re.fullmatch(r"(?:mach|schalte|knips)(?:st du|ste)", head):
            return None
        if not re.fullmatch(
            r"(?:(?:doch|mal|eben|jetzt|nun|fuer mich) ){0,4}", "".join(w + " " for w in parts[end:-1])
        ):
            return None
    elif not _modal_question(head, parts[end:]):
        return None
    keys = known[label]
    item = catalog.items.get(next(iter(keys))) if len(keys) == 1 else None
    if not item or not item.physical or words(item.name) != label:
        return None
    # The router must additionally verify the current lighting purpose of
    # a switch. Never infer that purpose from its name.
    if item.domain == "light" or item.domain == "switch" and _PREFACE.match(text):
        return item
    return None


# Only the very next turn after a question with one verified light can
# use this grammar. Never repair a direction, strip a negation or treat
# a generic assent as an instruction. Parse punctuation before normalizing.
_DIRECT_ANSWER = re.compile(
    r"(?:(?:ich meint?e|dann|jetzt|sofort) )?(?:bitte,? )?"
    r"(?:(?:(?:schalte?|mache?) (?:es|sie|das)|mach['’]s) (?:bitte )?(an|ein|aus)"
    r"|(an|ein|aus|(?:ein|an|aus|ab) ?schalten|(?:an|aus) ?machen))"
    r"(?:,? (?:bitte|danke))?[.!]?",
    re.I | re.ASCII,
)
_WITHDRAW = re.compile(
    r"(?:ach )?(?:(?:nee?|nein) )?(?:bitte )?"
    r"(?:lass (?:es |sie |das )?(?:so|mal|sein)|vergiss (?:es|das)|auf keinen fall|"
    r"(?:mach|schalte?) (?:bitte )?nichts|(?:doch )?nicht|nein|nee?)"
    r"(?: bitte| danke)?"
)
_POWER_STATE = re.compile(
    r"(?:und )?(?:wie ist (?:denn )?(?:der |ihr |sein )?(?:aktueller? )?(?:zustand|status)"
    r"|macht (?:es|sie|die|das) (?:denn )?(?:noch |gerade |jetzt |schon )?licht"
    r"|(?:leuchtet|brennt) (?:sie|es|die) (?:jetzt |gerade |noch )?oder ist (?:die|sie|es) aus"
    r"|verraetst du mir den (?:momentanen |aktuellen )?(?:zustand|status) von ihr"
    r"|ist (?:es|sie|die|das) (?:denn )?(?:noch |gerade |jetzt |schon )?"
    r"(?:an|ein|aus|eingeschaltet|angeschaltet|ausgeschaltet|an oder aus|aus oder an))"
)


def new_direction(raw):
    """Recognize a complete answer to an either/or question, without a target."""
    if len(raw) > 96:
        return None
    if match := _DIRECT_ANSWER.fullmatch(re.sub(" +", " ", raw.strip())):
        choice = (match[1] or match[2]).replace(" ", "").lower()
        if choice in ON:
            return "on"
        if choice in {"aus", "ausmachen", "ausschalten", "abschalten"}:
            return "off"
        return "unclear"
    text = words(raw)
    if _WITHDRAW.fullmatch(text):
        return "withdraw"
    if re.fullmatch(r"was (?:genau )?meinst du(?: damit)?", text):
        return "unclear"
    if _POWER_STATE.fullmatch(text):
        return "state"
    if re.fullmatch(
        r"(?:(?:ja|nein|nee|bitte|nicht|doch|und|oder|an|ein|aus|abschalten|ausschalten|"
        r"einschalten|anschalten|anmachen|ausmachen) )*"
        r"(?:an|ein|aus|abschalten|ausschalten|einschalten|anschalten|anmachen|ausmachen)(?: bitte)?",
        text,
    ):
        return "unclear"
    return None


def _spelled_power(raw, text, catalog):
    """Repair at most two grammatical slots around a single literal light.

    Do not generate a target from the edited text. In particular a damaged
    direction prefix, a second label or an unexpected modifier is not evidence.
    """
    if (
        not text.startswith(("m", "s", "k"))
        or not _WRITTEN.fullmatch(raw.strip())
        or MULTI.search(text)
        or not 3 <= len(parts := text.split()) <= 16
    ):
        return None
    known = catalog.exact_names
    match = literal_span(words(raw).split(), known)
    found = literal_span(parts, known)
    if not match or not found or found[2] != match[2]:
        return None
    start, end, label = found
    if label in {"lampe", "licht", "es", "sie", "die", "das", "ihn"} or not start or end == len(parts):
        return None
    keys = known[label]
    item = catalog.items.get(next(iter(keys))) if len(keys) == 1 else None
    if not item or item.domain != "light" or words(item.name) != label:
        return None
    before, after = parts[:start], parts[end:]
    if before[-1] in {"die", "das", "den"}:
        before.pop()
    # Only the complete second-person modal immediately followed by du.
    # "kann" alone is intentionally protected by split_words.
    if len(before) == 3 and before[2] == "du" and before[0] + before[1] == "kannst":
        head = ["kannst", "du"]
    else:
        head = split_words(before, _HEAD | _MODAL)
    tail = split_words(after, _PARTICLES | _FINAL)
    edits = len(before) + len(after) - len(head) - len(tail)
    polite = head[1:] == ["du"]
    if polite:
        verb = repair(head[0], _MODAL)
        if verb not in _MODAL:
            verb = umlaut_word(raw, head[0], ("kannst", "könntest"))
        if len(tail) >= 2 and tail[-2] in {"ein", "aus", "an", "ab"} and tail[-2] + tail[-1] in _FINAL:
            tail[-2:] = [tail[-2] + tail[-1]]
            edits += 1
        ending = repair(tail[-1], _FINAL)
        if verb not in _MODAL or ending not in _FINAL:
            return None
        # The complete direction and the start of the stem are immutable.
        if not tail[-1].startswith(POWER_STEMS[ending]):
            return None
    elif len(head) == 1 and tail[-1] in {"an", "ein", "aus"} and "?" not in raw:
        verb = head[0]
        if verb in {"macht", "machst", "schaltet", "schalter", "knipst", "match"}:
            return None
        if len(verb) == 3 and verb[0] == "m" and verb[-1] == "h" and verb[1] in "ac":
            verb = "mach"
        else:
            verb = repair(verb, _HEAD)
            if verb not in _HEAD:
                verb = frame_word(verb, _HEAD)
            if verb not in _HEAD:
                verb = umlaut_word(raw, verb, ("schalte", "knipse", "mache"))
        if verb not in _HEAD:
            return None
        ending = tail[-1]
    else:
        return None
    edits += (head[0] != verb) + (tail[-1] != ending)
    fillers = [repair(word, _PARTICLES) for word in tail[:-1]]
    edits += sum(a != b for a, b in zip(fillers, tail[:-1], strict=True))
    if not 1 <= edits <= 2 or not re.fullmatch(
        r"(?:(?:bitte|jetzt|doch|mal eben|mal|nun|fuer mich) ){0,4}", "".join(w + " " for w in fillers)
    ):
        return None
    if polite:
        return "kannst du " + label + " " + ending
    return "schalte " + label + (" ein" if ending in ON else " aus")


def light_form(raw, text, catalog, previous=None):
    """Consume one complete request and leave all other inputs to the router."""
    # An STT substitution in the comparative is safe only with an imperative,
    # an unambiguous pronoun, a complete superlative and a verified last light.
    if (
        previous
        and previous[0].startswith("light.")
        and len(raw) <= 100
        and re.fullmatch(r"[a-zäöüß ]+[.!]?", raw.strip(), re.I)
        and re.fullmatch(
            r"(?:mache?|stelle?|dimme?) (?:sie|es|die) soll hell (?:wie )?es (?:nur )?geht", text
        )
        and literal_span(text.split(), catalog.exact_names) is None
    ):
        return text.replace(" soll hell ", " so hell ")
    if len(raw) > 165 or invalid_setting(raw):
        return None
    if BLOCK.search(text) or QUESTION.match(text) or NO_REQUEST.search(text) or UNSAFE.search(text):
        return None
    if corrected := _spelled_power(raw, text, catalog):
        return corrected
    if not CUE.search(text) or not RAW.fullmatch(raw.strip()):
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
    found = literal_span(words(raw).split(), catalog.exact_names)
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


def room_order(raw, text, known):
    """Recognize the location before the noun in a single German imperative."""
    if len(raw) > 160 or " licht " not in text:
        return None
    match = re.fullmatch(
        r"(?:bitte )?(?:mache?|schalte?|knipse?) (?:bitte )?(?:mal )?"
        r"(?:im|in der|in dem) ([a-zäöüß]+(?: [a-zäöüß]+){0,3}?) "
        r"(?:das )?licht (?:bitte )?(an|ein|aus)[.!]?",
        " ".join(raw.casefold().split()),
    )
    if not match:
        return None
    room = words(match[1])
    if (
        BLOCK.search(text)
        or MULTI.search(text)
        or UNSAFE.search(text)
        or NO_REQUEST.search(text)
        or re.search(r"\b(?:und|oder|aber|nur|das|bitte|an|ein|aus|morgen|jetzt|dann|nach|vor|um)\b", room)
        or literal_span(words(raw).split(), known) is not None
    ):
        raise Rejected("which_target")
    return room, "on" if match[2] in ON else "off"


def _prefaced_light(raw, text, catalog):
    """Only an empty motion preface can precede one addressed imperative."""
    preface = _PREFACE.match(text)
    if not preface or not catalog.selection_ready or raw.rstrip().endswith("?"):
        return None
    body = text[preface.end() :]
    if MULTI.search(body):
        return None
    item = direction_subject(raw, text, catalog)
    if not item:
        return None
    label = words(item.name)
    if re.search(r"\b(?:an|ein|aus|jetzt|bitte|gruppe|lichter|lampen|nach|vor|um|in|dort)\b", label):
        return None
    order = re.fullmatch(
        r"(?:mache?|schalte?|knipse?) (?:das|die|den) "
        + re.escape(label)
        + r"(?: (jetzt|nun|(?:doch )?mal(?: eben)?|fuer mich))? (an|ein|aus)",
        body,
    )
    if not order:
        return None
    # Require explicit address or a beneficiary. "Okay" is not a name.
    # Verify the original words too. No other omitted prefix or repaired verb.
    address, comma, rest = raw.strip().rpartition(",")
    if comma and not re.fullmatch(r"(?:(?:hey|hallo) )?friday", address, re.I):
        return None
    if not comma and order[1] != "fuer mich":
        return None
    if " ".join(w for w in words(rest).split() if w != "bitte") != text:
        return None
    if catalog.live(item.entity_id) != item:
        return None
    return (item.entity_id, item.identity), "on" if order[2] in ON else "off"


def direct_light(raw, text, catalog):
    """Use an explicit addressee or complete modal, never a corrected direction."""
    if len(raw) > 160 or BLOCK.search(text) or NO_REQUEST.search(text):
        return None
    if MULTI.search(text):
        return _prefaced_light(raw, text, catalog)
    if text.startswith("koennte st du "):
        # A spaced second-person modal must match the raw opening too.
        # Keep "könnte" hypothetical everywhere else. The spelling parser
        # still counts the join as one edit and preserves the exact name.
        if (
            not re.match(
                r"(?:(?:(?:hey |hallo )?friday|ok|okay),\s*)?k(?:ö|oe)nnte +st +du ", raw.strip(), re.I
            )
            or UNSAFE.search(text.removeprefix("koennte st du "))
            or text.split()[-1] not in _FINAL
            or not _spelled_power(raw, text, catalog)
        ):
            return None
        found = literal_span(text.split(), catalog.exact_names)
        if not found:
            return None
        label = found[2]
        action = text.split()[-1]
    else:
        address, comma, request = raw.partition(",")
        if (
            not comma
            or not re.fullmatch(r"(?:(?:hey|hallo) )?friday", address.strip(), re.I)
            or not re.fullmatch(r"[a-zäöüß0-9 ]+[?!.]?", request.strip(), re.I)
            or words(request) != text
            or not (
                order := re.fullmatch(
                    r"((?:mach|schalte)(?:ste|st du)|knips(?:te|t du)) (.+) (an|ein|aus)", text
                )
            )
            # "knipste" can be past tense. Require a direct beneficiary, too.
            or order[1] == "knipste"
            and not order[2].endswith(" fuer mich")
            or UNSAFE.search(text)
        ):
            return None
        found = literal_span(text.split(), catalog.exact_names)
        if not found:
            return None
        label, action = found[2], order[3]
        # Distinguish an immediate request from a question about a habit.
        if not re.fullmatch(
            r"(?:das|die|den) " + re.escape(label) + r" (?:jetzt|nun|(?:doch )?mal(?: eben)?|fuer mich)",
            order[2],
        ):
            return None
    if label in {"licht", "lampe", "sie", "es", "das", "die", "ihn"} or not catalog.selection_ready:
        return None
    original = literal_span(words(raw).split(), catalog.exact_names)
    if not original or original[2] != label:
        return None
    keys = catalog.exact_names[label]
    item = catalog.live(next(iter(keys))) if len(keys) == 1 else None
    if not item or item.domain != "light" or not item.physical or words(item.name) != label:
        return None
    return (item.entity_id, item.identity), "on" if action in ON else "off"


def framed_light(raw, text, catalog):
    """Parse one literal target in a complete German order, without spelling repair."""
    if len(raw) > 160 or not (text.startswith("dann mach") or "," in raw):
        return None
    if BLOCK.search(text) or NO_REQUEST.search(text) or UNSAFE.search(text):
        return None
    # Keep punctuation until the type of clause is known. A bare question
    # about the state, quoted speech or an arbitrary leading clause is not an order.
    name = r"(?:(?:das|die|den) )?([a-zäöüß0-9]+(?: [a-zäöüß0-9]+){0,5})"
    source = " ".join(raw.casefold().split())
    room = None
    if detail := re.fullmatch(
        r"(?:im|in der) ([a-zäöüß0-9 ]+) (?:ist es|ist['’]s|ists) (?:zu )?(dunkel|hell), *"
        r"(?:kannst|könntest|koenntest|würdest|wuerdest) du (?:bitte )?"
        + name
        + r" (?:bitte )?([a-z]+)[?!.]?",
        source,
    ):
        room, observation, label, action = detail.groups()
        if action not in _FINAL or (observation == "dunkel") != (action in ON):
            return None
    elif order := re.fullmatch(
        r"dann mache? (?:bitte )?" + name + r" (an|ein|aus)[.!]?", source
    ) or re.fullmatch(name + r" (an|ein|aus), *bitte[.!]?", source):
        label, action = order.groups()
    else:
        return None
    label = words(label)
    found = literal_span(words(source).split(), catalog.exact_names)
    if not found or found[2] != label or label in {"licht", "lampe", "es", "ihn", "sie", "die", "das"}:
        return None
    if MULTI.search(label) or re.search(
        r"\b(?:an|ein|aus|jetzt|bitte|alle|beide|gruppe|lichter|lampen|morgen|nach|vor|um|in|dort)\b", label
    ):
        return None
    keys = catalog.exact_names[label]
    item = catalog.items.get(next(iter(keys))) if len(keys) == 1 else None
    if not item or item.domain not in {"light", "switch"} or not item.physical or words(item.name) != label:
        return None
    if room and (not item.area or words(room) != words(item.area) or MULTI.search(words(room))):
        return None
    return (item.entity_id, item.identity), "on" if action in ON else "off"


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
        if not previous or literal_span(words(raw).split(), catalog.exact_names) is not None:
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
    found = literal_span(words(raw).split(), catalog.exact_names)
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
