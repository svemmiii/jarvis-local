"""Language-neutral operations. A meaning carries evidence, never authority."""

import re
from dataclasses import dataclass
from enum import StrEnum

from .model import Rejected, words
from .provider import structured_message


class Intent(StrEnum):
    READ = "read"
    CONTROL = "control"
    AGGREGATE = "aggregate"
    HISTORY = "history"
    HABIT = "habit"
    PRESENCE = "presence"
    PERSONAL_DEVICE = "personal_device"
    MEMORY = "memory"
    TIMER = "timer"
    REMINDER = "reminder"
    PLAN = "plan"
    RESEARCH = "research"
    CALCULATION = "calculation"
    GENERAL = "general"
    CREATIVE = "creative"
    SOCIAL = "social"
    CLARIFY = "clarify"
    STOP = "stop"


# Vocabulary for local handlers. Only a smaller, explicitly bound projection
# is exposed to the interpreter. Adding an operation here never enables it.
OPERATIONS = {
    Intent.READ: {"state", "level", "measure"},
    Intent.CONTROL: {"on", "off", "level", "brightness", "kelvin", "volume", "step"},
    Intent.AGGREGATE: {"count", "any", "list"},
    Intent.HISTORY: {"measure", "compare", "when"},
    Intent.HABIT: {"list", "describe"},
    Intent.PRESENCE: {"status", "arrival", "quiet"},
    Intent.PERSONAL_DEVICE: {"overview", "battery", "charge"},
    Intent.MEMORY: {"list", "recall", "save", "forget"},
    Intent.TIMER: {
        "create",
        "list",
        "remaining",
        "pause",
        "resume",
        "extend",
        "shorten",
        "cancel",
        "archive",
    },
    Intent.REMINDER: {"create", "list", "status", "cancel", "archive"},
    Intent.PLAN: {"create", "list", "status", "cancel", "extend", "shorten"},
    Intent.RESEARCH: {"ask_topic", "lookup", "follow"},
    Intent.CALCULATION: {"convert", "difference", "calculate"},
    Intent.GENERAL: {"explain", "follow"},
    Intent.CREATIVE: {"create", "revise", "continue"},
    Intent.SOCIAL: {"greeting", "thanks", "chat"},
    Intent.CLARIFY: {"ask"},
    Intent.STOP: {"stop"},
}


@dataclass(frozen=True, slots=True)
class Request:
    intent: Intent
    operation: str
    target_refs: tuple[str, ...] = ()
    target_description: str = ""
    metric: str = ""
    scope: str = ""
    period: str = ""
    aggregation: str = ""
    value: int | None = None
    unit: str = ""
    relative_direction: str = ""
    negation_scope: str = "none"
    reference_type: str = ""
    slot_update: str = ""
    question: str = ""

    def __post_init__(self):
        if not isinstance(self.intent, Intent) or self.operation not in OPERATIONS[self.intent]:
            raise Rejected("schema")

    @classmethod
    def from_command(cls, cmd):
        return cls(
            Intent.CONTROL,
            cmd.action,
            target_description=cmd.target,
            value=cmd.percent,
            unit="percent" if cmd.percent is not None else "",
        )


# The network schema is a positive list, not the dataclass constructor.
# No model-provided values, units, owners, service names, slot answers, dates
# or free-form replies. A new handler needs its own independent evidence check.
DEVICE = {Intent.READ, Intent.CONTROL}
BASE = {"intent", "operation", "negation_scope"}
LEVELS = {"brightness", "kelvin", "volume"}


def literal_percent(original):
    """One unsigned, absolute light level, extracted exclusively from the speaker's words."""
    if len(original) > 200:
        return None
    match = re.fullmatch(
        r"[a-zäöüß ]+ ([1-9][0-9]?|100) *(?:%|prozent)(?: [a-zäöüß ]+)?[.!]?",
        original.strip(),
        re.I,
    )
    return int(match[1]) if match else None


def decode_request(payload, original, allowed, refs):
    doc = structured_message(payload)
    if not BASE <= doc.keys() or doc["negation_scope"] != "none":
        raise Rejected("schema")
    if type(doc["intent"]) is not str or type(doc["operation"]) is not str:
        raise Rejected("schema")
    operation = doc["operation"]
    if operation not in allowed.get(doc["intent"], ()):
        raise Rejected("schema")
    intent = Intent(doc["intent"])
    extra = doc.keys() - BASE
    if intent == Intent.CLARIFY:
        if extra - {"question"} or doc.get("question", "action") not in ("action", "target", "metric"):
            raise Rejected("schema")
        return Request(intent, operation, question=doc.get("question", "action"))
    if intent == Intent.AGGREGATE:
        if (
            refs
            or extra != {"metric", "state"}
            or doc["metric"] not in ("light", "fan", "switch", "outlet", "window", "door", "sliding")
            or doc["state"] not in ("on", "off", "open", "closed")
        ):
            raise Rejected("schema")
        return Request(intent, operation, metric=doc["metric"], aggregation=doc["state"])
    if intent not in DEVICE:
        if extra:
            raise Rejected("schema")
        return Request(intent, operation, reference_type="current" if intent == Intent.TIMER else "")
    if intent == Intent.CONTROL and operation in {"level", "step"}:
        # Exactly one request-bound target. No freely supplied value, unit or step size.
        if (
            len(refs) != 1
            or set(refs) - {"e1", "previous"}
            or doc.get("target_refs") != list(refs)
            or doc.get("metric") != "brightness"
        ):
            raise Rejected("schema")
        if operation == "step":
            if extra != {"metric", "target_refs", "relative_direction"} or doc[
                "relative_direction"
            ] not in ("up", "down"):
                raise Rejected("schema")
            return Request(
                intent,
                operation,
                target_refs=tuple(refs),
                metric="brightness",
                relative_direction=doc["relative_direction"],
            )
        value = literal_percent(original)
        if value is None or extra != {"metric", "target_refs", "value_ref"} or doc["value_ref"] != "p1":
            raise Rejected("schema")
        return Request(
            intent, operation, target_refs=tuple(refs), metric="brightness", value=value, unit="percent"
        )
    if intent == Intent.READ and operation == "level":
        metric = doc.get("metric")
        if type(metric) is not str or metric not in LEVELS:
            raise Rejected("schema")
        extra = extra - {"metric"}
    else:
        metric = ""
    if extra == {"target_refs"}:
        selected = doc["target_refs"]
        if (
            type(selected) is not list
            or len(selected) != 1
            or type(selected[0]) is not str
            or selected[0] not in refs
        ):
            raise Rejected("schema")
        return Request(intent, operation, target_refs=tuple(selected), metric=metric)
    if extra == {"target_description"}:
        hint = doc["target_description"]
        if (
            type(hint) is not str
            or not re.fullmatch(r"[^\W_][^\W_ -]*(?:[ -][^\W_]+)*", hint)
            or len(hint) > 72
            or f" {words(hint)} " not in f" {words(original)} "
        ):
            raise Rejected("schema")
        return Request(intent, operation, target_description=words(hint), metric=metric)
    raise Rejected("schema")
