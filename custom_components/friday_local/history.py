"""Private, bounded provenance for complete general-knowledge pairs in HA's ChatLog."""

from __future__ import annotations

import re
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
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

    def previous(self, scope, *, across_topics=False):
        """Read at most six complete adjacent pairs, all stamped by our authenticated route."""
        content = self.log.content
        if self.user is None or self.position >= len(content) or content[self.position] is not self.user:
            return [], ""
        pairs = []
        size = 0
        chain = ""
        for pos in range(self.position - 1, max(-1, self.position - 13), -2):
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
    r"\b(?:unterschied|differenz|unterscheiden|difference|lower|higher|smaller|bigger|taller|shorter|longer|heavier|niedriger|hoeher|kleiner|groesser|laenger|kuerzer|schwerer)\b"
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
            r"\b(?:wieviel|wie viel|um wie|wie gross|was ist|unterschied|differenz|wie unterscheiden|how much|how many|difference|by how much)\b",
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


def reported_difference(raw, pairs, msg):
    """Subtraction operates only on explicit, unambiguous reported measurements."""
    text = words(raw)
    if not comparison_request(text):
        return None
    facts = []
    for _, answer in pairs:
        if MEASURE.search(answer):
            if not (fact := measured(answer, msg.lang)):
                return None
            facts.append(fact)
    if len(facts) != 2 or words(facts[0][0]) == words(facts[1][0]) or facts[0][2] != facts[1][2]:
        return None
    unit = facts[0][2]
    if (
        DIMENSIONS.search(text)
        and re.search(r"hoehe|laenge|height|length", text)
        and unit not in {"m", "km", "cm", "mm"}
    ):
        return None
    return msg.say(
        "reported_values",
        left=facts[0][0],
        right=facts[1][0],
        value=msg.number(abs(facts[0][1] - facts[1][1])),
        unit=unit,
    )


def approximate_difference(pairs, lang):
    """Two related rounded quantities can support an approximate answer, never an exact claim."""
    facts = []
    for question, answer in pairs:
        if not MEASURE.search(answer):
            continue
        if not re.search(
            r"\b(?:rund|ungefaehr|ca|etwa|about|approximately|roughly|around)\b", words(answer)
        ):
            return None
        stripped = re.sub(
            r"\b(?:rund|ungefähr|ca\.?|etwa|about|approximately|roughly|around)\s+", "", answer, flags=re.I
        )
        # A standalone figure can use its own directly preceding question as the label.
        if MEASURE.fullmatch(stripped.strip(" .")) and re.search(r"\b(?:wie|how)\b", words(question)):
            stripped = "Quantity is " + stripped
        if not (fact := measured(stripped, lang)):
            return None
        facts.append((question, fact[1], fact[2]))
    if len(facts) != 2 or facts[0][0] == facts[1][0] or facts[0][2] != facts[1][2]:
        return None
    return abs(facts[0][1] - facts[1][1]), facts[0][2]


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
    pairs, chain = turn.previous(scope) if turn and scope and previous_general else ([], "")
    compare = not creative and not actor.shared and comparison_request(words(raw))
    follow = not creative and (
        general_followup(raw)
        or actor.shared
        and shared_followup(raw)
        or clarification
        or compare
        and bool(pairs)
    )
    approximate = None
    if compare and turn and scope and previous_general:
        facts, _ = turn.previous(scope, across_topics=True)
        if facts and (computed := reported_difference(raw, facts, msg)):
            sess.kind = "general"
            turn.mark = Mark(scope, digest(turn.user, computed), chain or uuid4().hex)
            trace_data.record(context="reported_values", calculation="difference")
            return computed, False
        approximate = approximate_difference(facts, msg.lang)
        if approximate:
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
    if compare and not approximate and pairs and (any(MEASURE.search(a) for _, a in pairs) or unresolved):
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
    if approximate and not ask:
        measurements = MEASURE.findall(answer)
        result = (
            measured("Difference is " + " ".join(measurements[0]), msg.lang)
            if len(measurements) == 1
            else None
        )
        if (
            not result
            or result[1:] != approximate
            or not re.search(
                r"\b(?:rund|ungefaehr|ca|etwa|about|approximately|roughly|around)\b", words(answer)
            )
        ):
            answer = msg.say(
                "approximate_difference", value=msg.number(approximate[0]), unit=approximate[1]
            )
        trace_data.record(calculation="approximate_difference")
    if creative and any(words(answer) == words(prior) for _, prior in pairs):
        raise Rejected("repeated_creative")
    trace_data.record(model_result="clarify" if ask else "answer")
    sess.kind = "general"
    if turn and scope and not PERSONAL.search(answer) and (not actor.shared or shared_answer(answer)):
        turn.mark = Mark(
            scope, digest(turn.user, answer), chain or uuid4().hex, unresolved=ask, creative=creative
        )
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
