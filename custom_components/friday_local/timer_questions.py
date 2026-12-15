"""Separate questions about timing and activity from explicit timer operations."""

import re
from dataclasses import dataclass

from .intents import BLOCK, MULTI
from .meaning import Intent, Request
from .model import Rejected, words

# State describes a set, never a timer name. Keep the operation separate:
# a count cannot turn into a selection or a cancellation on a later "yes".
_RUNNING_READ = re.compile(
    r"(?:wie ?viele (?:meiner )?timer (?:laufen|sind (?:noch )?aktiv)(?: @)?(?: noch)?|"
    r"ist (?:@ )?(?:noch )?irgendein timer(?: @)?(?: noch)? aktiv|"
    r"laeuft (?:@ )?(?:noch )?irgendein timer(?: @)?)"
)
_CLOCK = re.compile(r"\b(?:gerade|aktuell|momentan|jetzt|zurzeit|derzeit)\b")
_RUNNING_CANCEL = re.compile(
    r"(?:brich (?:jetzt |nun )?(?:den|meinen) (?:laufenden|aktiven) timer(?: jetzt| nun)? ab|"
    r"(?:stoppe?|beende?) (?:jetzt |nun )?(?:den|meinen) (?:laufenden|aktiven) timer(?: jetzt| nun)?)"
)


def running_request(raw, text):
    if "timer" not in text or len(raw) > 140:
        return None
    if _RUNNING_CANCEL.fullmatch(text):
        # Do not let a question or quoted order fall through to a label match.
        if not re.fullmatch(r"[a-zäöüß ]+[.!]?", raw.strip(), re.I):
            raise Rejected("unsupported")
        return Request(Intent.TIMER, "cancel", metric="active", scope="self")
    if _RUNNING_READ.fullmatch(_CLOCK.sub("@", text)) and re.fullmatch(
        r"[a-zäöüß ]+[?!.]?", raw.strip(), re.I
    ):
        return Request(Intent.TIMER, "list", metric="active", scope="self", aggregation="count")
    return None


@dataclass(frozen=True, slots=True)
class TimerQuestion:
    """An explicit label or a reference to the conversation. Neither grants authority."""

    names: tuple[str, ...] = ()
    last: bool = False


_PREFIX = re.compile(r"^(?:und )?(?:(?:sag[e]?|nenn[e]?|zeig[e]?)(?: mir)?(?: mal)? )?")
_RETURN = re.compile(
    r"^(?:noch ?mal )?zurueck (?:zum|zu dem) (.+?)\.? (?:wie lang(?:e)? (?:laeuft|geht|braucht) (?:der|er) noch|wann klingelt (?:der|er))$"
)
# Isolate the object first. A name is never keyword-corrected or passed to the command parser.
_FRAMES = tuple(
    re.compile(frame)
    for frame in (
        r"wie (?:lang(?:e)? (?:laeuft|braucht|geht|dauert)|viel (?:zeit|restzeit) hat) (.+?)(?: noch(?: uebrig)?)?",
        r"wie viel zeit (?:hab(?:e)? ich|ich|(?:ver)?bleibt(?: mir| uns)?|ist) (?:bei dem|beim|auf dem) (.+?) noch(?: habe| uebrig)?",
        r"(?:(?:wie sieht (?:es|s) mit der )|(?:wie ist )?(?:die )?)restzeit (?:von dem |vom |des )?(.+?)(?: aus)?",
    )
)
_ARTICLE = re.compile(r"^(?:der|den|mein(?:en|es)?|dem|meinem|dieser|diesem|das) ")
_RELATIVE = re.compile(
    r"(?:timer von (?:eben|vorhin)|zuletzt (?:genannt|besprochen|erwaehnt)(?:e|en) timers?)"
)
_LAST = re.compile(r"letzt(?:e|en|er) timers?")
_NOUN = re.compile(r"([a-z]{2,36}(?: [a-z]{2,36})?) ?timers?")
_RESERVED = frozenset(
    "timer timers der den letztes letzter letzten letzte ersten erste zweiter zweiten weitere "
    "naechste neuen laufenden anderen alten vorigen vorherigen zuletzt aktiven meine meines mein "
    "meinen dem ein einem alle beide neuer alte naechster anderer laeuft von fuer noch".split()
)


def timer_question(raw, text, known):
    """Match only complete, unquoted questions with one object. No duration or write."""
    if (
        "timer" not in text
        or len(raw) > 160
        or not re.fullmatch(r"[a-zäöüß ,’'‐‑-]+(?:\. [a-zäöüß ,]+)?[?!.]?", raw.strip(), re.I)
    ):
        return None
    body = _PREFIX.sub("", text).replace("wieviel ", "wie viel ", 1)
    if BLOCK.search(body) or MULTI.search(body):
        return None
    back = _RETURN.fullmatch(body)
    match = back or next((m for pattern in _FRAMES if (m := pattern.fullmatch(body))), None)
    if not match:
        return None
    target = _ARTICLE.sub("", match[1])
    if not re.search(r"timers?\b", target):
        return None
    if "timer" in known or target in known:
        raise Rejected("which_target")
    if back and target == "timer" or _RELATIVE.fullmatch(target):
        return TimerQuestion()
    if _LAST.fullmatch(target):
        return TimerQuestion(last=True)
    label = _NOUN.fullmatch(target)
    if not label:
        return None
    name = label[1]
    if set(name.split()) & _RESERVED:
        return None
    if name in known:
        raise Rejected("which_target")
    # Keep both interpretations of a compound when both are actual labels.
    if name not in words(raw):
        return None
    return TimerQuestion((name, target))
