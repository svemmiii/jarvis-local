"""Bounded scalar changes. Interpret direction and amount, never authorize a target."""

import re
from dataclasses import dataclass
from math import floor

from .durations import integer
from .intents import BLOCK, POLITE_COMMAND, QUESTION
from .model import Rejected

DIRECTIONS = {
    "heller": ("brightness", 1),
    "brighter": ("brightness", 1),
    "dunkler": ("brightness", -1),
    "dimmer": ("brightness", -1),
    "waermer": ("kelvin", -1),
    "warmer": ("kelvin", -1),
    "kaelter": ("kelvin", 1),
    "kuehler": ("kelvin", 1),
    "cooler": ("kelvin", 1),
    "colder": ("kelvin", 1),
    "leiser": ("step", -1),
    "quieter": ("step", -1),
    "softer": ("step", -1),
    "lauter": ("step", 1),
    "louder": ("step", 1),
}
SMALL = r"(?:etwas|ein wenig|ein klein wenig|ein bisschen|ein kleines bisschen|ein stueck|ein tick|einen tick|leicht|bisschen|a bit|a little(?: bit)?|slightly)"
CHANGE = re.compile(
    r"(?:(.+?) )??(?:noch |wieder |again )?(?:(" + SMALL + r") )?(" + "|".join(DIRECTIONS) + r")"
)
LEVEL_VERB = re.compile(r"^(?:(?:mach[e]?|stell[e]?|setz[e]?|dimm[e]?|schalte?|make|set|turn|dim) )")
EXTREME = re.compile(
    r"(?:(.+?) )??(?:auf |to )?(?:die |der |the )?(?:helligkeit |brightness )?(?:auf |to )?"
    r"(so hell (?:wie )?(?:es geht|moeglich|es nur geht)|maximal hell|maximal(?:e|en)?(?: helligkeit)?|maximum(?: brightness)?|ganz hell|volle? helligkeit|voll auf|as bright as possible|full brightness"
    r"|so dunkel (?:wie )?(?:es geht|moeglich)|minimal(?:e|en)?(?: helligkeit)?|minimum(?: brightness)?|ganz dunkel"
    r"|haelfte|halbe helligkeit|half brightness|half)"
)
IDENTIFIER = re.compile(r"(?<![\w.])(?:light|fan|switch|media_player|remote)\.[a-z0-9_]+\b", re.I)
INFORMATION = re.compile(
    r"\b(?:wissen|erzaehl\w*|erkl[a-z]*|sag\w*|frag\w*|ob|wieso|weshalb|warum|zeigen|hast|jemand|ich|will|soll\w*|kann|tell|explain|why|whether|show|should|say|asked|might)\b"
)


@dataclass(frozen=True, slots=True)
class Relative:
    points: int = 0
    halve: bool = False


def adjust(value, low, high, change):
    """Use commercial rounding on the delta, then clamp. No implicit switch-off."""
    if not low <= value <= high:
        raise Rejected("feature")
    if change.halve:
        return max(low, floor(value / 2 + 0.5))
    span = 100 if (low, high) == (1, 100) else high - low
    step = max(1, floor(span * abs(change.points) / 100 + 0.5))
    return max(low, min(high, floor(value + 0.5) + (step if change.points > 0 else -step)))


def adjustment(s, raw):
    """Match only graded requests, retaining percent signs and the original question form."""
    if BLOCK.search(s) or QUESTION.match(s) or INFORMATION.search(s) or re.search(r'["„“”«»‹›;:]', raw):
        return None
    polite = POLITE_COMMAND.fullmatch(s)
    if "?" in raw and not polite:
        return None
    if polite:
        s = re.sub(r" (?:machen|stellen|einstellen|setzen|dimmen)$", "", polite[1])
    if re.search(r"\b(?:oder|or|dann|danach|then|und|and)\b", s):
        return None
    # A description of glare is not a request unless an explicit imperative follows.
    s = re.sub(
        r"^(?:(?:die|sie|es|das|das licht|die lampe) (?:blendet(?: mich)?|ist (?:mir )?zu hell) )(?=mach[e]? |dimm[e]? )",
        "",
        s,
    )
    # "was" is a small increment only in the adverb position of a command.
    s = re.sub(
        r"^((?:mache?|dimme?) (?:(?:sie|es|die) )?(?:mal )?)was (?=(?:heller|dunkler)$)", r"\1etwas ", s
    )
    verb = LEVEL_VERB.match(s)
    body = LEVEL_VERB.sub("", s, count=1)
    body = re.sub(r"^(?:mal |doch mal |doch )", "", body)
    body = re.sub(
        r" (?:mal|doch|doch mal) (?=(?:noch |etwas |ein |heller|dunkler|leiser|lauter|waermer|kaelter))",
        " ",
        body,
    )
    if verb or polite:
        if half := re.fullmatch(r"(?:(.+?) )?halb so hell", body):
            return half[1] or "es", "brightness", Relative(halve=True)
        amount = r"(\d{1,3}|[a-z]{3,30}) (?:prozent(?:punkte)?|percent(?:age points)?)"
        prefix = r"(?:(.+?) )?"
        direction = r"(heller|dunkler|brighter|dimmer|runter|rauf)"
        after = re.fullmatch(prefix + r"(?:um |by )" + amount + " " + direction, body)
        before = re.fullmatch(prefix + r"(?:" + SMALL + " )?" + direction + r" (?:um |by )" + amount, body)
        if after or before:
            label, quantity, way = after.groups() if after else (before[1], before[3], before[2])
            step = integer(quantity)
            if step is None or not 1 <= step <= 100:
                raise Rejected("feature")
            if way in {"runter", "rauf"} and not s.startswith(("dimm", "dim ")):
                return None
            return (
                label or "es",
                "brightness",
                Relative(step * (1 if way in {"heller", "brighter", "rauf"} else -1)),
            )
    if match := CHANGE.fullmatch(body):
        label, little, direction = match.groups()
        op, sign = DIRECTIONS[direction]
        if (
            label == "und"
            or label
            and re.search(
                r"\b(?:ist|sind|war|waren|is|was|were|als|than|zu|too|viel|sehr|mehr|laeuft|wird)\b", label
            )
        ):
            return None
        if (
            not (verb or polite)
            and label
            and not re.fullmatch(r"(?:[\w.]+|(?:der |die |das |den |the )?[\w.]+)", label)
        ):
            return None
        return label or "es", op, sign if op == "step" else Relative(sign * (5 if little else 10))
    if m := re.fullmatch(
        r"(?:halbier[e]?|halve) (?:die helligkeit (?:von |der |des )?|the brightness (?:of )?)?(.+)", s
    ):
        return m[1], "brightness", Relative(halve=True)
    body = re.sub(r"^(?:die |the )?(?:helligkeit|brightness) (?:von |vom |der |des |of )", "", body)
    body = re.sub(r" (auf|to) (?:das|the) (maximum|minimum)$", r" \1 \2", body)
    if m := EXTREME.fullmatch(body):
        label, mode = m.groups()
        if label and not (verb or polite):
            return None
        value = (
            1
            if mode.startswith(("minimal", "minimum")) or "dunkel" in mode
            else 50
            if mode.startswith(("haelfte", "halb", "half"))
            else 100
        )
        return label or "es", "brightness", value
    if verb or polite:
        m = re.fullmatch(
            r"(?:(?:sie|es|die|it|them) )?(?:(?:auf|to) )?(\d{1,3})(?: prozent| percent)?", body
        )
        if m and ("%" in raw or body.endswith((" prozent", " percent"))):
            return "es", "brightness", int(m[1])
        if m := re.fullmatch(
            r"(?:(?:die |the )?(?:lautstaerke|volume) )?(?:auf |to )?(\d{1,3})(?: prozent| percent)?", body
        ):
            if re.search(r"lautstaerke|volume", body):
                return "es", "volume", int(m[1])
    return None
