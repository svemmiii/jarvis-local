"""Private, bounded provenance for complete general-knowledge pairs in HA's ChatLog."""

from __future__ import annotations

import re
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from hashlib import sha256
from time import monotonic
from typing import TYPE_CHECKING
from uuid import uuid4

if TYPE_CHECKING:
    from homeassistant.components.conversation import ChatLog, UserContent

from . import trace_data
from .model import Rejected, words
from .public_questions import TOPICS, eligible

FOLLOW = re.compile(
    r"^(?:und|and)\s+(?:(?:in|auf|aus|mit|von|zu|for|in|from|on)\s+)?(?:welch\w*|wie|wo|wer|wann|was|warum|wieso|what|which|where|why|how|when|who|wieviel\w*)\b"
    r"|^(?:wo|was|wann|warum|wie)\s+(?:liegt|ist|war|wurde|lebt|wird|hat|entstand)\s+(?:er|sie|es)\b"
    r"|^(?:where|what|when|why|how)\s+(?:is|was|did|does)\s+(?:it|that|he|she|they)\b"
    r"|^(?:wer|wann) (?:hat|entdeckte|fand) (?:ihn|sie|es)\b"
    r"|^(?:was|wie|warum) (?:ist|war|wurde) (?:das|dies)(?: genau| denn| eigentlich)?$"
    r"|^(?:und (?:er|sie|es|dort)|and (?:there|that one))$"
)
COMPLEX = re.compile(
    r"\b(?:ausfuehrlich|detailliert|im detail|eingehend|in detail|detailed|thoroughly|step by step)\b"
)
COMMON = frozenset(
    "welche welcher welches warum wieso wessen woher hoch groesser groesste tell where what about explain genau bitte erklaere nenne koennen haben how which waere liegt biggest largest bedeutung bedeutete etwas this that current information".split()
)


def general_followup(raw: str) -> bool:
    text = re.sub(r"^wieviel", "wie viel", words(raw))
    return bool(
        FOLLOW.search(text)
        or re.fullmatch(
            r"(?:und )?(?:erklaer\w*|erlaeuter\w*|beschreib\w*) (?:mir )?(?:das|dies|es)(?: (?:noch |etwas )?(?:genauer|ausfuehrlicher|naeher|im detail))?",
            text,
        )
        or re.search(
            r"^(?:(?:in|aus|auf|an|mit|zu) welch\w* .{0,55}\b(?:er|sie|es|dieser|diese|dieses)\b"
            r"|wie (?:viel |weit )?\w+ (?:ist|war) (?:dieser|diese|dieses|(?:der|die|das)$|er|sie|es)\b"
            r"|(?:kannst du|koennen sie|could you|can you) (?:mir |uns )?(?:das|dies|that|it) .{0,50}(?:erklaer\w*|explain\w*|detail\w*)"
            r"|(?:explain|elaborate on) (?:it|that)\b|how much (?:lower|higher|smaller|bigger) is (?:it|this|that)\b)",
            text,
        )
    )


def complex_question(raw: str) -> bool:
    return bool(
        COMPLEX.search(words(raw))
        or re.search(r"laenger\w*|longer|genauer|ausfuehr\w*|mehr details|in depth", words(raw))
    )


@dataclass(frozen=True, slots=True)
class Mark:
    scope: bytes
    pair: bytes
    chain: str
    prefix: str = ""
    unresolved: bool = False
    creative: bool = False
    omitted: bool = False


@dataclass(slots=True)
class Turn:
    log: ChatLog
    user: UserContent | None
    position: int
    entry_id: str
    agent_id: str
    epoch: str
    mark: Mark | None = None
    creative_hint: tuple = ()
    progress_key: str = "answer_notice"
    progress_handle: object = None
    progress: object = None
    progress_sent: bool = False
    history_limit: int = 6

    def scope(self, actor, lang):
        value = "\0".join(
            (
                self.epoch,
                self.entry_id,
                self.agent_id,
                self.log.conversation_id,
                actor.key,
                actor.channel,
                actor.users[0].id if actor.shared else "",
                lang,
            )
        )
        return sha256(value.encode()).digest()

    def previous(self, scope, *, across_topics=False, creative_only=False):
        """Read at most six complete adjacent pairs, all stamped by our authenticated route."""
        content = self.log.content
        if self.user is None or self.position >= len(content) or content[self.position] is not self.user:
            return [], ""
        pairs = []
        size = 0
        chain = ""
        for pos in range(self.position - 1, max(-1, self.position - 2 * self.history_limit - 1), -2):
            if pos < 1:
                break
            q, a = content[pos - 1], content[pos]
            mark = getattr(a, "native", None)
            if (
                q.role != "user"
                or a.role != "assistant"
                or a.agent_id != self.agent_id
                or not isinstance(mark, Mark)
                or mark.scope != scope
                or creative_only
                and not mark.creative
                or mark.omitted
                and not creative_only
                or across_topics
                and mark.creative
                or chain
                and not across_topics
                and mark.chain != chain
                or getattr(q, "attachments", None)
                or getattr(a, "tool_calls", None)
                or not isinstance(q.content, str)
                or not isinstance(a.content, str)
                or mark.pair != digest(q, a.content)
            ):
                break
            size += len(q.content.encode()) + len(a.content.encode())
            if size > 12288:
                break
            chain = mark.chain
            if mark.omitted:
                continue
            pairs.append((q.content, a.content.removeprefix(mark.prefix)))
        return list(reversed(pairs)), chain


def digest(user, answer):
    content = "\0".join((user.created.isoformat(), user.content, answer))
    return sha256(content.encode()).digest()


CURRENT: ContextVar[Turn | None] = ContextVar("friday_local_general_turn", default=None)


@contextmanager
def chat_turn(log, raw, entry_id, agent_id, epoch):
    pos = len(log.content) - 1
    user = log.content[pos] if pos >= 0 else None
    if not user or user.role != "user" or user.content != raw or getattr(user, "attachments", None):
        user = None
    turn = Turn(log, user, pos, entry_id, agent_id, epoch)
    token = CURRENT.set(turn)
    try:
        yield turn
    finally:
        if turn.progress_handle:
            turn.progress_handle.cancel()
        CURRENT.reset(token)


PERSONAL = re.compile(
    r"\b(?:mein(?:e|em|en|er|es)?|unser(?:e|em|en|er|es)?|my|our|passwort|password|token|kennwort|"
    r"api[-_ ]?key|wohnzimmer|schlafzimmer|badezimmer|kueche|device_tracker|homeassistant)\b"
    r"|\b(?:light|sensor|binary_sensor|switch|fan|person|climate|weather)\.[a-z0-9_]+"
    r"|\b(?:\d{1,3}\.){3}\d{1,3}\b|[\w+.%-]+@[\w.-]+\.[a-z]{2,}|\b(?:[0-9a-f]{2}:){5}[0-9a-f]{2}\b"
    r"|\b(?:sk-|eyJ)[A-Za-z0-9_-]{10,}",
    re.IGNORECASE,
)


def topical_overlap(a, b):
    def terms(s):
        return {k for k in words(s).split() if len(k) >= 5 and k not in COMMON}

    return bool(terms(a) & terms(b))


# A shared room has a device/profile identity but no reliable speaker identity.
# Retain only public factual exchanges whose actual words pass these closed lists.
SHARED_FOLLOW = re.compile(
    r"(?:und )?(?:in welchem land (?:liegt|ist) (?:er|sie|es)|wo liegt (?:er|sie|es)|"
    r"wie (?:hoch|gross|alt|tief|weit|schnell|schwer) ist (?:er|sie|es))"
    r"|(?:and )?(?:which country is it in|where is it located|"
    r"how (?:high|tall|large|big|old|deep|far|fast|heavy) is it)"
)
SHARED_WORDS = frozenset(" ".join(TOPICS).split()) | frozenset(
    "der die das den dem des ein eine einer eines er sie es und oder zwischen von zu zum zur "
    "an am auf im in ist sind liegt hat mit ueber rund etwa ungefaehr ca genau fast hoch tief gross "
    "hoch gelegene gipfel berg gebirge hoechste hoechster der welt meeresspiegel grenze nepal china "
    "tibet region autonomen volksrepublik deutschland oesterreich europa asien kilometer meter metern "
    "kilometern m km grad jahre jahren sekunden the a an of it is are in on at and or between to with "
    "about around approximately above sea level highest high mountain summit border germany austria "
    "europe asia world located tall deep years degrees metres meters kilometres kilometers feet".split()
)
SHARED_UNITS = frozenset(
    "kilometer meter metern kilometern m km grad jahre jahren sekunden years degrees metres "
    "meters kilometres kilometers feet".split()
)


def shared_followup(raw):
    question = raw.strip().removesuffix("?").strip()
    return bool(all(c.isalpha() or c == " " for c in question) and SHARED_FOLLOW.fullmatch(words(question)))


def shared_answer(answer):
    if not all(c.isalpha() or c in " .,!?0123456789" for c in answer):
        return False
    tokens = re.findall(r"[^\W\d_]+|[0-9]+(?:[.,][0-9]+)*", answer)
    numbers = 0
    for pos, token in enumerate(tokens):
        if token[0].isdigit():
            numbers += 1
            if (
                numbers > 1
                or not re.fullmatch(r"(?:[0-9]{1,4}|[0-9]{1,2}[.,][0-9]{3})(?:[.,][0-9]{1,2})?", token)
                or pos + 1 == len(tokens)
                or words(tokens[pos + 1]) not in SHARED_UNITS
            ):
                return False
        elif words(token) not in SHARED_WORDS:
            return False
    return bool(tokens)


COMPARE = re.compile(
    r"\b(?:weniger|mehr|less|more|unterschied|differenz|unterscheiden|difference|lower|higher|smaller|bigger|taller|shorter|longer|heavier|niedriger|hoeher|kleiner|groesser|laenger|kuerzer|schwerer)\b"
)
MEASURE = re.compile(
    r"(?<![\w.,+−-])(\d[\d.,]{0,15})\s*(kilometers?|kilometres?|kilometer[n]?|metres?|meters?|metern|kilogramm|kilograms?|kilowatt|watt|km|cm|mm|kg|kw|m|g|w|°c|°f|ppm|sekunden|seconds|jahre|years|%)(?!\w)",
    re.I,
)
LABEL = re.compile(
    r"^(?:(?:Die|Der|Das|The) )?([A-ZÄÖÜ][\w-]*(?: [A-ZÄÖÜ][\w-]*){0,3}) (?:ist|misst|erreicht|hat|wiegt|is|weighs|measures|has) "
)
DIMENSIONS = re.compile(r"\b(?:hoehe|laenge|gewicht|groesse|height|weight|length|size)\b")


def comparison_request(text):
    return bool(
        COMPARE.search(text)
        and re.search(
            r"\b(?:wi?e? ?viel|um wie|wie gross|was ist|unterschied|differenz|wie unterscheiden|how much|how many|difference|by how much)\b",
            text,
        )
    )


def measured(answer, lang):
    from decimal import Decimal

    label = LABEL.match(answer)
    matches = MEASURE.findall(answer)
    if (
        not label
        or len(matches) != 1
        or re.search(
            r"\b(?:rund|ungefaehr|circa|etwa|zwischen|nicht|oder|ca|fast|about|approximately|roughly|between|not|or|around|estimated)\b",
            words(answer),
        )
    ):
        return None
    value, unit = matches[0]
    group, point = (".", ",") if lang == "de" else (",", ".")
    if not re.fullmatch(
        r"(?:\d{1,3}(?:" + re.escape(group) + r"\d{3})+|\d{1,10})(?:" + re.escape(point) + r"\d{1,2})?",
        value,
    ):
        return None
    value = Decimal(value.replace(group, "").replace(point, "."))
    unit = unit.lower()
    for prefix, key in (
        ("kilomet", "km"),
        ("met", "m"),
        ("kilogram", "kg"),
        ("kilowatt", "kW"),
        ("watt", "W"),
        ("sekund", "s"),
        ("second", "s"),
        ("jahre", "Jahre"),
        ("years", "years"),
    ):
        if unit.startswith(prefix):
            unit = key
            break
    unit = {"kw": "kW", "w": "W", "°c": "°C", "°f": "°F"}.get(unit, unit)
    return label[1], value, unit


@dataclass(frozen=True, slots=True)
class Reported:
    subject: str
    dimension: str
    value: Decimal
    unit: str
    places: int
    approximate: bool
    source: str = "prior_answer"


QUALIFY = re.compile(
    r"\b(?:rund|ungefähr|circa|etwa|ca\.?|about|approximately|roughly|around|approx\.?)\s+", re.I
)
SCALES = {
    "length": {"mm": 1, "cm": 10, "m": 1000, "km": 1000000},
    "weight": {"g": 1, "kg": 1000},
    "power": {"W": 1, "kW": 1000},
}


def quantity(question, answer, lang):
    """Only parse an assertion with one quantity and an identifiable subject."""
    # A range, bound or alternative is not one reported number. Check raw
    # punctuation before tokenisation removes a dash between two quantities.
    if re.search(r"\d\s*(?:[–—−-]|\.\.\.|\bbis\b|\bto\b)\s*\d|[<>≤≥±]", answer, re.I) or re.search(
        r"\b(?:mindestens|hoechstens|mehr als|weniger als|ueber|unter|knapp|bis zu|"
        r"at least|at most|more than|less than|up to|from|between)\b(?=\s+\d)",
        words(answer),
    ):
        return None
    plain = QUALIFY.sub("", answer)
    approximate = plain != answer
    # Preserve the measured subject of an explicit nominal construction.
    if named := re.fullmatch(
        r"Die (Höhe|Länge|Breite|Tiefe) (?:des|der|von) ([A-ZÄÖÜ][\w-]*(?: [A-ZÄÖÜ][\w-]*){0,3}) beträgt (.+)",
        plain,
    ):
        plain = named[2] + " ist " + named[3]
    if MEASURE.fullmatch(plain.strip(" .")):
        m = re.fullmatch(
            r"(?:wie \w+ ist|how \w+ is) (?:(?:der|die|das|the) )?([\w -]{2,54})[?!. ]*",
            question.strip(),
            re.I,
        )
        if not m:
            return None
        name = m[1].strip()
        if words(name) in {"it", "er", "sie", "es", "das", "that", "this"}:
            return None
        plain = name[0].upper() + name[1:] + " is " + plain
    fact = measured(plain, lang)
    if not fact:
        return None
    name, value, unit = fact
    if words(name) in {"it", "er", "sie", "es", "das", "that", "this"}:
        return None
    dimension = next((group for group, units in SCALES.items() if unit in units), unit)
    if dimension == "length":
        both = words(question + " " + answer)
        if re.search(r"\b(?:hoch|hoehe|hoechst\w*|high|height|tall)\b", both):
            dimension = "height"
        elif re.search(r"\b(?:breit|breite|width|wide)\b", both):
            dimension = "width"
        elif re.search(r"\b(?:tief|tiefe|depth|deep)\b", both):
            dimension = "depth"
    return Reported(name, dimension, value, unit, max(0, -value.as_tuple().exponent), approximate)


def reported_difference(raw, pairs, msg, *, stored=()):
    """Subtract quantities from authenticated conversation pairs, with unit and precision checks."""
    text = words(raw)
    if not comparison_request(text):
        return None
    facts = []
    for q, a in pairs:
        if not MEASURE.search(a):
            continue
        if not (fact := quantity(q, a, msg.lang)):
            return None
        facts.append(fact)
    if stored and any(fact not in stored for fact in facts):
        return None
    if len(facts) != 2:
        return None
    left, right = facts
    if words(left.subject) == words(right.subject) or left.dimension != right.dimension:
        return None
    if re.search(
        r"\b(?:hoehe|hoeher|niedriger|height|taller|high|higher)\b", text
    ) and left.dimension not in {"height", "length"}:
        return None
    if re.search(r"\b(?:gewicht|schwerer|weight|heavier)\b", text) and left.dimension != "weight":
        return None
    if re.search(r"\b(?:laenge|laenger|length|longer)\b", text) and left.dimension not in {"length", "s"}:
        return None
    scale = SCALES.get("length" if left.dimension in {"height", "width", "depth"} else left.dimension, {})
    unit = left.unit
    if unit != right.unit:
        if unit not in scale or right.unit not in scale:
            return None
        unit = min([unit, right.unit], key=scale.get)

    def common(f):
        ratio = Decimal(scale.get(f.unit, 1)) / scale.get(unit, 1)
        return f.value * ratio, Decimal(1).scaleb(-f.places) * ratio

    x, p = common(left)
    y, q = common(right)
    diff = abs(x - y)
    if unit == "%":
        unit = msg.say("percentage_points")
    rounded = diff.quantize(max(p, q).normalize(), rounding=ROUND_HALF_UP)
    if left.approximate or right.approximate:
        return msg.say("approximate_difference", value=msg.number(rounded), unit=unit)
    answer = msg.say(
        "reported_values", left=left.subject, right=right.subject, value=msg.number(diff), unit=unit
    )
    if p != q and rounded != diff:
        answer += " " + msg.say("rounded_values", value=msg.number(rounded), unit=unit)
    return answer


async def local_general_answer(
    rt,
    actor,
    msg,
    sess,
    raw,
    *,
    previous_general,
    peer_pair=(),
    creative=False,
    detailed=False,
    continuation=False,
    clarification=False,
):
    """Authenticate the actor, eligible subject and exact native HA conversation pair."""
    turn = CURRENT.get()
    allowed = (
        actor.owner
        or getattr(actor, "personal", False)
        or actor.shared
        and (shared_followup(raw) or eligible(raw))
    )
    scope = turn.scope(actor, msg.lang) if turn and turn.user and allowed else None
    if PERSONAL.search(raw):
        scope = None
    pairs, chain = (
        turn.previous(scope, creative_only=creative) if turn and scope and previous_general else ([], "")
    )
    compare = not creative and not actor.shared and comparison_request(words(raw))
    follow = not creative and (
        general_followup(raw)
        or actor.shared
        and shared_followup(raw)
        or clarification
        or compare
        and bool(pairs)
    )
    if compare and turn and scope and previous_general:
        facts, _ = turn.previous(scope, across_topics=True)
        if facts and (
            computed := reported_difference(raw, facts, msg, stored=sess.recall("reported") or ())
        ):
            sess.kind = "general"
            turn.mark = Mark(scope, digest(turn.user, computed), chain or uuid4().hex)
            trace_data.record(context="reported_values", calculation="difference")
            return computed, False
        if facts:
            pairs = facts
    if follow and not pairs and peer_pair and actor.owner and scope:
        pairs = [peer_pair]
    if follow and not pairs:
        raise Rejected("general_topic")
    if pairs and not creative and not follow:
        same_topic = any(topical_overlap(raw, q + " " + a) for q, a in pairs)
        ordinal = bool(re.search(r"zweit|dritt|naechst|second|third|next", words(raw)))
        dimensions = (
            r"hoch|hoech|hoehe|high|tall|height",
            r"lang|laeng|long|length",
            r"alt|aelt|old|age",
            r"gross|groess|big|large",
        )
        same_dimension = ordinal and any(
            re.search(pattern, words(raw)) and any(re.search(pattern, words(q)) for q, _ in pairs)
            for pattern in dimensions
        )
        if not (same_topic or same_dimension):
            pairs, chain = [], ""
    unresolved = bool(
        pairs
        and turn
        and turn.position
        and getattr(getattr(turn.log.content[turn.position - 1], "native", None), "unresolved", False)
    )
    trace_data.record(context="conversation" if pairs else "new", open_question=unresolved)
    if compare and pairs and (any(MEASURE.search(a) for _, a in pairs) or unresolved):
        sess.kind = "general"
        answer = msg.say(
            "missing_elevation"
            if re.search(r"hoeher|niedriger|hoehe|height", words(raw))
            else "missing_values"
        )
        if turn and scope:
            turn.mark = Mark(scope, digest(turn.user, answer), chain, unresolved=True)
            sess.pending = {"type": "model_question", "expires": monotonic() + 120, "compare": True}
        trace_data.record(context="conversation", calculation="missing_values")
        return answer, True
    settings = {**getattr(msg, "settings", rt.settings), "honorific": ""}
    if re.search(
        r"\b(?:alter|alt|geburtstag|heute|derzeit|heutzutage|age|old|today|currently)\b", words(raw)
    ):
        from homeassistant.util.dt import now

        settings["calendar_date"] = now().date().isoformat()
    if unresolved:
        settings["clarify_topic"] = True
    if creative:
        settings["creative_task"] = True
    if continuation:
        settings["continuation"] = True
    if continuation and not pairs:
        raise Rejected("general_topic")
    complexity = complex_question(raw) or detailed
    if not complexity and (creative or settings.get("length", 40) >= 70):
        complexity = 192 if actor.shared else 256
    answer, ask = await rt.provider.answer(settings, raw, msg.lang, history=pairs, complexity=complexity)
    if creative and any(words(answer) == words(prior) for _, prior in pairs):
        raise Rejected("repeated_creative")
    trace_data.record(model_result="clarify" if ask else "answer")
    sess.kind = "general"
    if turn and scope and not PERSONAL.search(answer) and (not actor.shared or shared_answer(answer)):
        turn.mark = Mark(
            scope, digest(turn.user, answer), chain or uuid4().hex, unresolved=ask, creative=creative
        )
        if not actor.shared and not ask and not creative and (fact := quantity(raw, answer, msg.lang)):
            sess.remember("reported", (*(sess.recall("reported") or ()), fact)[-6:])
        if ask and not creative and not actor.shared:
            sess.pending = {"type": "model_question", "expires": monotonic() + 120, "compare": compare}
        if (
            not ask
            and actor.owner
            and rt.settings.get("handoff")
            and len(raw.encode()) + len(answer.encode()) <= 3072
        ):
            sess.pair = (raw, answer)
    return answer, ask
