"""Registry-backed functions and state semantics. Classification does not grant access."""

import re
from dataclasses import dataclass

from .metadata import contains, correction, description, tags
from .model import words

NATIVE = {"light": "lighting", "fan": "comfort_fan", "media_player": "media", "remote": "remote"}
FUNCTION_DOMAINS = {"lighting": "light", "comfort_fan": "fan", "media": "media_player"}
VOCABULARY = {
    "light": "licht lichter lampen lampe leuchte leuchten beleuchtung light lights lamp lamps lighting",
    "media_player": "tv fernseher fernsehgeraet television player lautsprecher speaker",
    "fan": "luefter ventilator belueftung abluft fan fans ventilation",
    "switch": "steckdose schalter switch switches outlet plug",
}
SWITCH_FUNCTIONS = ("lighting", "comfort_fan", "decoration")


def function(item, grant=None):
    if item.domain == "switch":
        if grant and grant.identity == item.identity and grant.level:
            return grant.function or grant.purpose
        return ""
    return NATIVE.get(item.domain, "")


def default_control(item):
    """Only automatic control purposes already supported by the access policy."""
    if (
        item.domain == "light"
        or item.domain == "media_player"
        and item.kind in {"tv", "speaker", "receiver"}
    ):
        return NATIVE[item.domain]
    return ""


def terms(item, grant=None):
    primary = VOCABULARY.get(item.domain, "").split()
    if item.domain == "switch" and (role := FUNCTION_DOMAINS.get(function(item, grant))):
        primary.extend(VOCABULARY[role].split())
    return primary


def requested(text, known=()):
    """Read questions may use compounds. Never repair a control direction or a number."""
    found = set()
    for token in text.split():
        for domain, vocab in VOCABULARY.items():
            if token in vocab.split() or any(len(w) >= 4 and token.endswith(w) for w in vocab.split()):
                found.add(NATIVE.get(domain, "switch"))
        if (
            token.endswith("lich")
            and len(token) > 5
            and any(words(room).replace(" ", "") == token[:-4] for room in known)
        ):
            found.add("lighting")
    return found.pop() if len(found) == 1 else ""


def activity(domain, status):
    if domain == "media_player":
        if status in {"playing", "on"}:
            return "on"
        if status in {"off", "standby", "paused", "idle"}:
            return "off"
        return "unknown"
    if domain in {"light", "fan", "switch", "input_boolean", "binary_sensor"}:
        return status if status in ("on", "off") else "unknown"
    if domain in {"person", "device_tracker"}:
        return status if status in ("home", "not_home") else "unknown"
    return "unknown"


@dataclass(frozen=True, slots=True)
class Source:
    item: object
    function: str
    area: str
    site: str
    names: str
    labels: str
    meaning: object
    alias: str

    def named(self, text):
        return any(
            contains(text, label)
            for label in (self.item.name, self.alias, self.item.entity_id, *self.item.aliases)
        )

    def matches(self, requested_function):
        return (
            self.item.domain == "switch"
            if requested_function == "switch"
            else self.function == requested_function
        )


def source(item, grant, known, state):
    area, names, site, labels = tags(item, known, grant)
    return Source(
        item,
        function(item, grant),
        area,
        site,
        names,
        labels,
        description(item, grant, state),
        correction(item, grant)[0],
    )


def one_per_device(items):
    """A player and its remote may share one device. Independent channels remain distinct."""
    players = {i.device_id for i in items if i.device_id and i.domain == "media_player"}
    return [i for i in items if i.domain != "remote" or i.device_id not in players]


def source_labels(items):
    names = [f"{i.name} ({i.area})" if i.area else i.name for i in items]
    return ", ".join(
        f"{n}. {label}" + (f" [{i.entity_id}]" if names.count(label) > 1 else "")
        for n, (label, i) in enumerate(zip(names, items, strict=True), 1)
    )


def choose(items, text, *, write=False):
    """A short answer may narrow the presented list, never introduce another target."""
    match = re.fullmatch(r"(?:(?:nummer|number|option|nr) )?([1-9])", text)
    if match:
        index = int(match[1]) - 1
        return items[index] if index < len(items) else None
    text = re.sub(r"^(?:den |die |das |the |im |in der |in the )", "", text)
    if not text:
        return None
    exact = []
    partial = []
    for i in items:
        aliases = {words(v) for v in (i.name, i.area, i.entity_id, *i.aliases, *i.area_aliases) if v}
        if text in aliases:
            exact.append(i)
        elif len(text) >= 3 and any(contains(alias, text) for alias in aliases):
            partial.append(i)
    choices = exact or partial
    if write and re.search(
        r"\b(?:an|ein|aus|on|off|nicht|kein\w*|not|never|oder|or|wenn|if|und|and)\b", text
    ):
        return None
    return choices[0] if len(choices) == 1 else None


def fragment(text):
    """A fresh intent leaves an old choice. A bare noun or an ordinal stays in it."""
    return len(text.split()) <= 8 and not re.search(
        r"^(?:und wann|wo|wer|wie|was|wann|warum|ist|sind|zeige?|sage?|schalte?|mache?|stelle?|dimme?|erinnere|schreib\w*|erzaehl\w*|suche?|turn|switch|set|what|how|where|when|who|why|show|is|are|tell|write|play|stop|start|cancel|danke|thanks|hallo|hi|ja|nein|yes|no)\b",
        text,
    )


def rooms(text, known):
    return {
        room for room, aliases in known.items() if any(contains(text, label) for label in (room, *aliases))
    }


def guard_read(rt, actor, text):
    """Check explicitly named registry targets before considering any lower-ranked source."""
    from .access import permitted
    from .model import Rejected

    tokens = text.split()
    if len(tokens) > 100:
        raise Rejected("too_long")
    for start in range(len(tokens)):
        for end in range(min(start + 12, len(tokens)), start, -1):
            name = " ".join(tokens[start:end])
            matches = rt.catalog.exact_names.get(name)
            if not matches or name in {
                "temperatur",
                "temperature",
                "luftfeuchtigkeit",
                "humidity",
                "co2",
                "licht",
                "light",
                "luefter",
                "fan",
                "tv",
                "fernseher",
            }:
                continue
            for eid in matches:
                item = rt.catalog.items.get(eid)
                if item and not permitted(rt, actor, item, 1):
                    raise Rejected("read_grant_missing")
            break


def restore(rt, actor, choices):
    from .access import require
    from .model import Rejected

    result = []
    for eid, identity in choices:
        item = rt.catalog.live(eid)
        if not item or item.identity != identity:
            raise Rejected("targets_changed")
        require(rt, actor, item)
        result.append(item)
    return result
