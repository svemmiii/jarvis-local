"""Registry-backed functions and state semantics. Classification does not grant access."""

import re
from dataclasses import dataclass

from .language import frame_word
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
# Only these fixed domain words can match a compound. No user text or
# registry names are kept in the vocabulary.
_REQUEST_WORDS = tuple(
    (NATIVE.get(domain, "switch"), frozenset(terms.split()), tuple(w for w in terms.split() if len(w) >= 4))
    for domain, terms in VOCABULARY.items()
)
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


def display_light(item):
    return item.domain == "light" and item.platform in {"browser_mod", "fully_kiosk"}


def terms(item, grant=None):
    if display_light(item):
        return []
    primary = VOCABULARY.get(item.domain, "").split()
    if item.domain == "media_player":
        tv = {"tv", "fernseher", "fernsehgeraet", "television"}
        if item.kind != "tv":
            primary = [word for word in primary if word not in tv]
        if item.kind == "tv":
            primary = [word for word in primary if word not in {"lautsprecher", "speaker"}]
    if item.domain == "switch" and (role := FUNCTION_DOMAINS.get(function(item, grant))):
        primary.extend(VOCABULARY[role].split())
    return primary


def requested(text, known=()):
    """Read questions may use compounds. Never repair a control direction or a number."""
    found = set()
    for token in text.split():
        for function_name, exact, suffix in _REQUEST_WORDS:
            if token in exact or token.endswith(suffix):
                found.add(function_name)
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


ORDINALS = {
    "erste": 1,
    "erster": 1,
    "erstes": 1,
    "ersten": 1,
    "first": 1,
    "zweite": 2,
    "zweiter": 2,
    "zweiten": 2,
    "second": 2,
    "dritte": 3,
    "dritten": 3,
    "dritter": 3,
    "third": 3,
    "vierte": 4,
    "vierter": 4,
    "fourth": 4,
    "vierten": 4,
    **{
        word: n
        for n, forms in enumerate(
            (
                "fuenfte fuenften fifth",
                "sechste sechsten sixth",
                "siebte siebten seventh",
                "achte achten eighth",
            ),
            5,
        )
        for word in forms.split()
    },
}


# Spoken cardinal numbers are common in Assist and must refer to an
# existing printed position only. Reject competing device names below.
CARDINALS = {
    word: n
    for n, pair in enumerate(
        (
            "eins one",
            "zwei two",
            "drei three",
            "vier four",
            "fuenf five",
            "sechs six",
            "sieben seven",
            "acht eight",
            "neun nine",
        ),
        1,
    )
    for word in pair.split()
}
CARDINAL_WORD = re.compile(r"(?:(?:der|die|das|den|the) )?(?:(?:nummer|number|option|nr\.?) )?([a-z]+)")
ORDINAL_NUMBER = re.compile(r"(?:(?:der|die|das|den|the) )?(?:(?:nummer|number|option|nr\.?) )?([1-9])")
ORDINAL_WORD = re.compile(r"(?:(?:der|die|das|den|the) )?([a-z]+)(?: one)?")
RAW_NUMBER = re.compile(
    r"(?:(?:der|die|das|den|the)\s+)?(?:(?:nummer|number|option|nr\.?)\s+)?[0-9]+[.!]?", re.I
)


def choice_number(text):
    """Only these replies can refer to an explicitly numbered list."""
    if match := ORDINAL_NUMBER.fullmatch(text):
        return int(match[1])
    if match := CARDINAL_WORD.fullmatch(text):
        if match[1] in CARDINALS:
            return CARDINALS[match[1]]
    if match := ORDINAL_WORD.fullmatch(text):
        return ORDINALS.get(match[1])
    return None


def choice_labels(text):
    """Treat every level of an ordinal phrase as a potential conflicting name."""
    bare = re.sub(r"^(?:der|den|die|das|the) ", "", text)
    return {text, bare, re.sub(r"^(?:nummer|number|option|nr\.?) ", "", bare)}


def choice_body(raw):
    """Strip only boundary courtesy words, keeping original digits and signs."""
    body = re.sub(r"^(?:bitte|please)\s*,?\s+", "", raw.strip(), flags=re.I)
    return re.sub(r"(?:,\s*|\s+)(?:bitte|please)[.!]?$", "", body, flags=re.I)


def plain_choice(raw):
    """A name can contain a hyphen, an apostrophe or a qualified entity ID.
    Never promote a quotation, an edit marker or a decorated digit to a write.
    """
    raw = choice_body(raw)
    if any(c.isnumeric() and c not in "0123456789" for c in raw):
        return False
    return bool(RAW_NUMBER.fullmatch(raw) or re.fullmatch(r"[\w]+(?:[.'’\-][\w]+|\s+[\w]+)*[.!]?", raw))


# The marker stands for an entire, unmodified area label from the offered
# choices. No group, position, arbitrary target or new action is a slot.
ROOM_ANSWER = re.compile(
    r"(?:(?:ich meine |ich moechte |nimm |waehle |ich nehme )?"
    r"(?:diejenige|die|das|die leuchte|die lampe|das licht) (?:im|in der|in dem|aus dem|aus der) @"
    r"|(?:im|in der|in dem) @ (?:soll es sein|meine ich)"
    r"|(?:choose |pick |i mean )?the (?:one|light|lamp) in (?:the )?@)"
)
ROOM_WORDS = frozenset({"diejenige", "leuchte", "lampe", "waehle", "choose"})


def offered_light(items, text):
    """Narrow a write to one exact offered area, rejecting competing names."""
    if not 2 <= len(items) <= 8 or not all(item.domain == "light" for item in items):
        return None
    if (
        len(text) > 120
        or len(text.split()) > 10
        or re.search(
            r"\b(?:an|ein|on|off|nicht|nie|kein\w*|not|never|oder|or|wenn|if|und|and|dann|beide|alle|all)\b",
            text,
        )
    ):
        return None
    areas = {words(a) for item in items for a in (item.area, *item.area_aliases) if a}
    found = set()
    padded = " " + text + " "
    for area in areas:
        if not area or " " + area + " " not in padded:
            continue
        marked = padded.replace(" " + area + " ", " @ ", 1).split()
        if ROOM_ANSWER.fullmatch(" ".join(frame_word(w, ROOM_WORDS) for w in marked)):
            found.add(area)
    if len(found) != 1:
        return None
    area = found.pop()
    matches = []
    for item in items:
        if any(words(a) == area for a in (item.area, *item.area_aliases) if a):
            matches.append(item)
        elif any(
            " " + words(a) + " " in padded
            for a in (item.name, *item.aliases, item.area, *item.area_aliases)
            if a
        ):
            return None
    return matches[0] if len(matches) == 1 else None


def choose(items, text, *, write=False, raw=None):
    """A short answer may narrow the presented list, never introduce another target."""
    if write and (not raw or not plain_choice(raw)):
        return None
    if write and " " in text and (area_hit := offered_light(items, text)):
        return area_hit
    index = choice_number(text)
    if index is not None:
        if index > len(items):
            return None
        candidate = items[index - 1]
        # An ordinal can itself be another device's name. Do not select by
        # position in case of a competing exact binding, even on a read.
        possible_names = choice_labels(text)
        for item in items:
            if item is candidate:
                continue
            labels = (item.name, item.area, *item.aliases, *item.area_aliases)
            if item.domain == "media_player" and item.device:
                labels += (item.device,)
            if any(words(label) in possible_names for label in labels if label):
                return None
        return candidate
    text = re.sub(r"^(?:den |die |das |the |im |in der |in the )", "", text)
    if not text:
        return None
    exact = []
    partial = []
    for i in items:
        aliases = {words(v) for v in (i.name, i.area, i.entity_id, *i.aliases, *i.area_aliases) if v}
        if i.domain == "media_player" and i.device:
            aliases.add(words(i.device))
        if text in aliases:
            exact.append(i)
        elif len(text) >= 3 and any(contains(alias, text) for alias in aliases):
            partial.append(i)
    choices = exact if write else exact or partial
    if write and re.search(
        r"\b(?:an|ein|aus|on|off|nicht|kein\w*|not|never|oder|or|wenn|if|und|and)\b", text
    ):
        return None
    return choices[0] if len(choices) == 1 else None


def fragment(text):
    """A fresh intent leaves an old choice. A bare noun or an ordinal stays in it."""
    return len(text.split()) <= 8 and not re.search(
        r"^(?:und wann|wo|wer|wie|was|wann|warum|ist|sind|zeige?|sage?|schalte?|mache?|stelle?|setze?|dimme?|erinnere|merk[e]?|vergiss|recherchier[e]?|stornier[e]?|brich|sag[e]?|kannst|koenntest|koennen|koennten|wuerdest|wuerden|schreib\w*|erzaehl\w*|suche?|turn|switch|set|what|how|where|when|who|why|show|is|are|tell|write|play|stop|start|cancel|can|could|would|remember|forget|research|danke|thanks|hallo|hi|ja|nein|yes|no)\b",
        text,
    )


def rooms(text, known):
    terms = text.split()
    suffixes = ("licht", "lich", "lampe", "beleuchtung", "luefter", "ventilator", "abluft", "schalter")
    return {
        room
        for room, aliases in known.items()
        if any(
            contains(text, label)
            or any(
                t.endswith(suffixes) and t.removeprefix(words(label).replace(" ", "")) in suffixes
                for t in terms
            )
            for label in (room, *aliases)
            if label
        )
    }


def guard_read(rt, actor, text):
    """IDs are binding. A generic role/room label is not a request for a private namesake."""
    from .access import permitted
    from .metadata import known_rooms
    from .model import Rejected

    tokens = text.split()
    if len(tokens) > 100:
        raise Rejected("too_long")
    vocabulary = {
        "temperatur",
        "temperature",
        "luftfeuchtigkeit",
        "feuchtigkeit",
        "humidity",
        "co2",
        "licht",
        "light",
        "luefter",
        "fan",
        "tv",
        "fernseher",
        "raumtemperatur",
        "feuchte",
        "raumklima",
        "luftfeuchte",
    }
    allowed_ids = set()
    covered = 0
    known = None
    for start in range(len(tokens)):
        if start < covered and "." not in tokens[start]:
            continue
        for end in range(min(start + 12, len(tokens)), start, -1):
            name = " ".join(tokens[start:end])
            matches = rt.catalog.exact_names.get(name)
            if not matches:
                continue
            explicit = {key for key in matches if "." in name and words(key) == name}
            if explicit:
                for eid in explicit:
                    item = rt.catalog.items.get(eid)
                    if not item or not permitted(rt, actor, item, 1):
                        raise Rejected("read_grant_missing")
                allowed_ids.update(explicit)
            elif name not in vocabulary and not any(
                (i := rt.catalog.items.get(eid)) and permitted(rt, actor, i, 1) for eid in matches
            ):
                if known is None:
                    known = {
                        words(label)
                        for area, aliases in known_rooms(rt.hass).items()
                        for label in (area, *aliases)
                    }
                general = name in known or any(
                    name in {area + " " + role, role + " " + area} for area in known for role in vocabulary
                )
                if not general:
                    raise Rejected("read_grant_missing")
            covered = end
            break
    return allowed_ids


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


def running_sensor(item):
    """Only HA's running class represents operation. Power and connectivity are different roles."""
    return (
        item.domain == "binary_sensor"
        and item.kind == "running"
        and item.platform not in {"group", "template", "mobile_app", "remote_homeassistant"}
        and not item.restricted
        and not item.excluded
    )


def operating_sources(rt, actor, targets, text, explicit=()):
    """Prefer one authorized running indicator on a single-channel device for runtime questions."""
    from homeassistant.helpers import entity_registry as er

    from .access import permitted

    if explicit or not re.search(
        r"\b(?:laeuft|lief|laufen|liefen|laufzeit|betrieb|running|runs?|ran|runtime|operate[sd]?)\b", text
    ):
        return targets
    if re.search(r"\b(?:schalter|switch|relais|relay|steckdose|eingeschaltet|geschaltet|switched)\b", text):
        return targets
    registry = er.async_get(rt.hass)
    selected = {}
    for item in targets:
        chosen = item
        if item.device_id and item.domain in {"fan", "light", "switch"} and item.physical:
            entries = er.async_entries_for_device(registry, item.device_id, True)
            channels = [
                r
                for r in entries
                if r.domain in {"fan", "light", "switch", "climate", "cover", "media_player"}
            ]
            indicators = [
                r
                for r in entries
                if r.domain == "binary_sensor" and (r.device_class or r.original_device_class) == "running"
            ]
            if (
                len(channels) == len(indicators) == 1
                and channels[0].config_entry_id == indicators[0].config_entry_id
            ):
                sensor = rt.catalog.live(indicators[0].entity_id)
                if (
                    sensor
                    and running_sensor(sensor)
                    and sensor.platform == item.platform
                    and (not sensor.area or not item.area or sensor.area == item.area)
                    and permitted(rt, actor, sensor, 1, fresh=True)
                ):
                    chosen = sensor
        selected[chosen.entity_id] = chosen
    return list(selected.values())
