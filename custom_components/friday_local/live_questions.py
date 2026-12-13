"""Small, read-only grammars. Preserve device and room names verbatim."""

import re

from . import memory, relations, trace_data
from .intents import BLOCK
from .language import frame_word
from .metadata import known_rooms
from .model import Rejected, words

# Common state inquiries should not need the scheduling and control parsers.
# A single literal indexed name is necessary, never a partial or fuzzy match.
_DIRECT = re.compile(
    r"(?:ist|is) (?:(?:die|das|der|the) )?([a-z][a-z0-9]{2,62}) "
    r"(?:an|ein|aus|eingeschaltet|ausgeschaltet|on|off)"
)
_STATE = re.compile(
    r"(?:ist @ (?:in betrieb|eingeschaltet|an|aus|ausgeschaltet)|"
    r"(?:ist )?bei @ (?:der strom|das licht) (?:eingeschaltet|ausgeschaltet|an|aus)|"
    r"(?:kannst du |koenntest du )?(?:nachsehen|nachschauen|pruef(?:e|en)?) ob @ (?:an|aus|eingeschaltet|ausgeschaltet) ist|"
    r"(?:leuchtet|brennt) @|welchen (?:schaltzustand|status|zustand) hat @|"
    r"(?:check|tell me) (?:whether|if) @ is (?:lit|on|off)|"
    r"what (?:s|is) the (?:current )?(?:state|status) of @)"
)
_FRAME = frozenset(
    "welchen welche momentan zurzeit derzeit gerade aktuell strahlt leuchtet "
    "derzeitige gegenwaertige helligkeit farbtemperatur lichtfarbe kelvinzahl "
    "schaltzustand nachsehen eingeschaltet gemessene ablesen vorlesen damit".split()
)
_TIME = re.compile(
    r"\b(?:jetzt|aktuell|momentan|gerade|derzeit|zurzeit|im moment|right now|currently|now)\b"
)
_ARTICLE = re.compile(r"\b(?:die|der|das|the) @")
_RESERVED = frozenset(
    "alle beide es sie ihm das die der den ein ihn nicht all both the this that one".split()
)


def _plain(text):
    return " ".join(
        _TIME.sub(
            " ",
            " ".join(
                frame_word(w, _FRAME)
                if not w.startswith("gemes") or not text.endswith(w)
                else frame_word(w, frozenset({"gemessen"}))
                for w in text.split()
            ),
        ).split()
    )


def named_light(rt, actor, raw, text):
    """Only return metadata. sensor_reply still checks live identity and grants."""
    if (
        len(text) > 150
        or rt.catalog.over_limit
        or not text.startswith(
            (
                "ist ",
                "is ",
                "leuchtet ",
                "brennt ",
                "kannst ",
                "koenntest ",
                "pruef",
                "nachsehen ",
                "wel",
                "wec",
                "what ",
                "check ",
                "tell me ",
            )
        )
    ):
        return None
    if not re.fullmatch(r"[\w\s,']+[?!.]?", raw.strip()) or BLOCK.search(text):
        return None
    known = rt.catalog.exact_names
    if m := _DIRECT.fullmatch(text):
        name = m[1]
        if name not in known:
            return None
    else:
        tokens = text.split()
        if len(tokens) > 15:
            return None
        # Find exactly one literal name before touching any surrounding word.
        hits = [
            (i, j, key)
            for i in range(len(tokens))
            for j in range(i + 1, len(tokens) + 1)
            if (key := " ".join(tokens[i:j])) in known
        ]
        if len(hits) != 1:
            return None
        i, j, name = hits[0]
        frame = _plain(" ".join([*tokens[:i], "@", *tokens[j:]]))
        if not _STATE.fullmatch(_ARTICLE.sub("@", frame)):
            return None
    keys = known[name]
    if (
        len(keys) != 1
        or name in _RESERVED
        or rt.db.has_aliases
        or relations.graph(rt)
        or any(f["type"] == "alias" for f in memory.rows(rt, actor))
    ):
        return None
    item = rt.catalog.items.get(next(iter(keys)))
    if not item or item.domain != "light" or name != words(item.name):
        return None
    trace_data.record(target_index="exact", mapping="local")
    return item


_BRIGHT = re.compile(
    r"(?:wie hell (?:ist|leuchtet|strahlt) (?:sie|es|die)(?: genau| eingestellt)?|"
    r"auf wie ?viel prozent ist (?:sie|es|die) eingestellt|"
    r"(?:sag|sage|nenne|zeig|zeige)(?: mir)? (?:ihre|seine|die) (?:(?:derzeitige|gegenwaertige|aktuelle) )?helligkeit|"
    r"wie steht es (?:bei ihr |bei ihm )?um die helligkeit|"
    r"mit welcher helligkeit (?:leuchtet|strahlt) (?:sie|es|die))"
)
_KELVIN = re.compile(
    r"(?:wie ist (?:ihre|seine|die) (?:lichtfarbe|farbtemperatur) in kelvin|"
    r"(?:welche kelvinzahl|wie ?viel kelvin) hat (?:sie|es|die)|"
    r"(?:sag|sage|nenne|zeig|zeige)(?: mir)? (?:ihre|seine|die) (?:(?:derzeitige|gegenwaertige|aktuelle) )?farbtemperatur|"
    r"was ist (?:die|ihre|seine) farbtemperatur(?: davon)?|"
    r"auf welche farbtemperatur ist (?:sie|es|die) eingestellt)"
)


def light_metric(text, known):
    """No new target, value or operation is allowed in a follow-up."""
    if len(text) > 135 or not text.startswith(
        ("wie ", "was ", "welche ", "mit ", "auf ", "sag", "zeig", "nenne", "und ")
    ):
        return None
    text = text.removeprefix("und ")
    frame = _plain(text)
    result = "brightness" if _BRIGHT.fullmatch(frame) else "kelvin" if _KELVIN.fullmatch(frame) else None
    if result:
        tokens = text.split()
        if any(
            " ".join(tokens[i:j]) in known
            for i in range(len(tokens))
            for j in range(i + 1, len(tokens) + 1)
        ):
            raise Rejected("which_target")
    return result


_ROOM = re.compile(r"\b(im|in der|in dem|in the|fuer die|fuer den|fuer das) (.+)")
_TEMP = re.compile(
    r"(?:was (?:zeigt|meldet)(?: mir)? das thermometer @(?: an)?|"
    r"(?:lies|lese|sag|nenne|zeige)(?: mir)? die (?:gemessene )?temperatur @(?: ab)?)"
)
_HUM = re.compile(r"@ (?:wuerde ich gern[e]?|moechte ich) die (?:luftfeuchtigkeit|feuchte) wissen")
_SAME = re.compile(
    r"(?:wie sieht (?:es|das) damit @ aus|"
    r"(?:noch mal |nochmal )?(?:dasselbe|das gleiche|denselben wert)(?: aber)? @(?: sagen| vorlesen)?|"
    r"(?:wuerde mich|interessiert mich) das @(?:(?: auch)? interessieren)?|"
    r"(?:kannst|koenntest) du das (?:auch )?@ (?:nachsehen|nachschauen|ablesen)|"
    r"@ (?:auch )?(?:diesen|denselben) (?:wert|messwert) (?:vorlesen|ablesen)|"
    r"was wird (?:stattdessen )?@ gemessen)"
)
_ROLES = {"temperature": "temperatur", "humidity": "luftfeuchtigkeit", "carbon_dioxide": "co2"}


def room_question(hass, text, previous):
    """Resolve the entire room phrase first. Do not copy a previous reading."""
    if len(text) > 160 or not text.startswith(
        (
            "wie sieht ",
            "dasselbe ",
            "das gleiche ",
            "denselben ",
            "was zeigt ",
            "was meldet ",
            "lies ",
            "lese ",
            "sag ",
            "zeige ",
            "nenne ",
            "was ist mit dem ",
            "was wird ",
            "im ",
            "in der ",
            "in dem ",
            "wuerde mich ",
            "jetzt wuerde ",
            "interessiert mich ",
            "kannst du das ",
            "koenntest du das ",
            "noch mal ",
            "nochmal ",
            "read out ",
        )
    ):
        return None
    intro = text.startswith("was ist mit dem ")
    location = _ROOM.search(text)
    if not intro and not location:
        return None
    matched = []
    for room, aliases in known_rooms(hass).items():
        for label in {words(r) for r in (room, *aliases)}:
            if not label:
                continue
            if intro:
                if text == f"was ist mit dem {label} wie warm ist es dort":
                    matched.append((room, label, "temperature", False))
                continue
            term = location[2]
            if term != label and not term.startswith(label + " "):
                continue
            frame = _plain(text[: location.start()] + "@" + term[len(label) :])
            follow = False
            if _TEMP.fullmatch(frame):
                role = "temperature"
            elif _HUM.fullmatch(frame):
                role = "humidity"
            elif frame == "read out the co2 value @":
                role = "carbon_dioxide"
            elif _SAME.fullmatch(frame):
                if not previous or previous[0] not in _ROLES:
                    raise Rejected("which_target")
                role = previous[0]
                follow = True
            else:
                continue
            matched.append((room, label, role, follow))
    if not matched:
        return None
    if len(matched) != 1:
        raise Rejected("ask_location")
    room, label, role, follow = matched[0]
    return room, role, follow, (_ROLES[role] + " im " + label)
