"""Read-only German predicates for a single Home Assistant area.

Keep structural evidence separate from the model. Nothing in this module
rewrites a command, a number, a registry name or an area.
"""

import re

from .intents import BLOCK, MULTI
from .language import PROTECTED, frame_word

AREA = re.compile(r"\b(?:im|in (?:der|dem)) ")
NOUNS = frozenset(
    "lichter licht lampen luefter ventilatoren schalter steckdosen fenster tueren schiebetueren".split()
)
GROUP = re.compile(r"\b(?:" + "|".join(sorted(NOUNS)) + r")\b")
_WHICH = frozenset({"welche", "welcher", "welchen", "liste", "ueberblick", "uebersicht"})
_COUNT = re.compile(r"\b(?:anzahl|wie ?viele?)\b")
_QUESTION = frozenset({"welche", "wieviele", "viele", "anzahl", "uebersicht", "ueberblick"})
_VERBS = {
    "light": frozenset(
        "leuchten leuchtet leuchtende leuchtenden brennt brennen brennende brennenden".split()
    ),
    "fan": frozenset("laufen laeuft laufende laufenden".split()),
}
_ACTIVE = frozenset().union(*_VERBS.values())
# A finite vocabulary of grammatical roles. In particular there is no
# permission to hide arbitrary unknown text as part of the room name.
_READ_WORDS = frozenset(
    "was welche welchen welcher wie viele wieviele wieviel ob anzahl uebersicht ueberblick liste "
    "sag sage sagen gib geben verrate verrat verraten verraetst erzaehl erzaehle nenn nenne nennen zeig zeige zeigen einmal "
    "hast weisst weisste kannst koenntest magst du ich mir mich mal eben kurz schnell bitte gerne gern wuesste moechte "
    "braeuchte brauche wissen rausfinden herausfinden nachsehen nachschauen nachgucken schau guck nach pruefe pruefen "
    "die der das den dem ein eine einen einer von an es noch momentan aktuell gerade derzeit jetzt zurzeit "
    "denn eigentlich schon da so sind ist gibt stehen steht irgendwelche irgendein irgendeine".split()
)
_OPENINGS = frozenset(
    "offen offene offenen auf geoeffnet zu geschlossen geschlossene geschlossenen".split()
)
_CUES = {
    **dict.fromkeys(
        "an eingeschaltet angeschaltet aktiv aktive aktiven betrieb eingeschalteten eingeschaltete angeschaltete angeschalteten offen geoeffnet auf offenen offene".split(),
        True,
    ),
    **dict.fromkeys(
        "aus ausgeschaltet inaktiv inaktive inaktiven ausgeschalteten ausgeschaltete zu geschlossen geschlossenen geschlossene".split(),
        False,
    ),
}
# 'würde' elsewhere keeps its original veto. A question embedded in a
# statement of interest can be read locally if its entire remainder is proven.
_INTEREST = re.compile(
    r"\b(?:wuerde mich|mich wuerde) (?:mal |noch |sehr )?interessieren (?=ob |wie |welche )"
)
_WISH = re.compile(r"^ich (?:wuerd|wuerde) (?:gerne? |mal ){1,2}wissen (?=ob |wie |welche |wo )")
# A view change is a complete, bounded fragment. No device, location, number,
# negation, order or additional condition may be left over.
_VIEW = re.compile(
    r"(?:und )?(wie ?viele|welche)"
    r"(?: (?:davon|von denen|genau|konkret|denn|jetzt|nochmal)){0,2}"
    r"(?: (?:(?:sind|waeren) (?:das|es|s)|sinds|macht das|ergibt das))?"
    r"(?: (?:davon|genau|konkret|denn|jetzt|nochmal|insgesamt)){0,2}"
)
_RESTATED = re.compile(
    r"(?:und )?(wie ?viele|welche) (?:sind )?(?:(?:denn|jetzt|noch|gerade|aktuell) ){0,2}([a-z]+)"
)
_ENUMERATE = re.compile(
    r"(?:und )?(?:(?:nenn[e]?|zeig[e]?) (?:sie mir|mir die|sie)|"
    r"(?:kannst|koenntest) du (?:sie mir|mir die|sie) (?:mal )?(?:nennen|zeigen|aufzaehlen))"
    r"(?: (?:nochmal|einzeln|genau|mal))?"
)
_MOVE = re.compile(
    r"(?:(?:und|auch|und auch|(?:und )?(?:das (?:gleiche|ganze)|dasselbe|nochmal|noch mal))(?: jetzt)? |"
    r"(?:und )?(?P<survey>wie sieht (?:es|s) (?:denn )?))"
    r"(?:(?:auch )?(?:im|in der|in dem|fuers|fuer das|fuer die|fuer den)) (?P<room>.{1,100})"
)
_RAW_READ = re.compile(r"[a-zäöüß0-9 ,'\-’]+[.!?]?", re.I)


def frame(text):
    """Return a change of room or answer format. Never remove a final 'aus' on its own."""
    if len(text) > 150:
        return None
    if re.fullmatch(
        r"(?:und )?(?:ist|steht) (?:jetzt |gerade |aktuell )?noch (?:eins|eines|eins davon) (?:offen|auf|geoeffnet)",
        text,
    ):
        return ("open_count", True)
    if match := re.fullmatch(
        r"(?:und )?(?:(?:jetzt|aktuell|gerade|nun) )?(welche|wie ?viele) (?:davon|von denen) "
        r"(?:sind|stehen) (?:(?:jetzt|aktuell|gerade|noch) ){0,2}(?:offen|auf|geoeffnet)",
        text,
    ):
        return ("open_count", match[1] != "welche")
    if m := _VIEW.fullmatch(text):
        return ("view", m[1] != "welche")
    if _RESTATED.fullmatch(text) and not AREA.search(text):
        return ("restated", text)
    if _ENUMERATE.fullmatch(text):
        return ("view", False)
    if (scope := AREA.search(text)) and not GROUP.search(text):
        prefix = text[: scope.start()].strip()
        # Preserve *all* residual words for validation after exact scope binding.
        # Even an incomplete follow-up should not start a fresh device search.
        if (
            _VIEW.fullmatch(prefix)
            or re.fullmatch(
                r"(?:und )?(?:wie ?viele|welche) sind(?: (?:jetzt|denn|gerade|noch|aktuell)){0,2}", prefix
            )
            or (prefix in {"", "und"} and re.search(r"\b(?:wie ?viele|welche)\b", text[scope.end() :]))
        ):
            return ("combined", scope)
    if not (m := _MOVE.fullmatch(text)):
        return None
    room = m["room"]
    if m["survey"]:
        if not room.endswith(" aus"):
            return ("room", "")
        room = room[:-4]
    return ("room", room)


def projection(text, kind, wanted, contacts):
    """After eliding one exact room, allow a view and at most a repeated predicate."""
    if set(text.split()).intersection({"davon", "denen"}):
        return None
    if m := _VIEW.fullmatch(text):
        return m[1] != "welche"
    if not (m := _RESTATED.fullmatch(text)):
        return None
    state = m[2]
    if _CUES.get(state) is not wanted or (state in _OPENINGS) != (kind in contacts):
        return None
    return m[1] != "welche"


def opening_predicate(parts):
    """A global opening survey needs an explicit contact state."""
    return not _OPENINGS.isdisjoint(parts)


def literal_read(raw):
    return len(raw) <= 260 and _RAW_READ.fullmatch(raw.strip()) is not None


def may_be_group(text):
    """Do not let unresolved room questions fall through to an unscoped model."""
    return bool(
        AREA.search(text)
        and (GROUP.search(text) or "leuchtet" in text.split())
        and (
            _COUNT.search(text)
            or _WHICH.intersection(text.split())
            or re.search(r"\b(?:wo|was|steht|sind|ob|irgendein|irgendeine|laufen|wieviel)\b", text)
        )
    )


def filtered_read(text):
    """An unresolved group filter must not become an unfiltered enumeration."""
    if not may_be_group(text):
        return False
    tokens = set(text.split())
    if not (_COUNT.search(text) or _WHICH & tokens or "sind" in tokens):
        return False
    if not tokens.intersection(NOUNS - {"licht"}):
        return False
    if tokens.intersection(
        {
            "war",
            "waren",
            "gestern",
            "heute",
            "immer",
            "sonst",
            "normalerweise",
            "wann",
            "letzte",
            "letzten",
            "stunden",
            "seit",
            "durchschnitt",
        }
    ):
        return False
    return bool(tokens.intersection(_CUES) or tokens.intersection(_ACTIVE))


def repair(parts):
    """Repair at most two closed slots, only after the actual area is removed."""
    seen = set(parts)
    edits = 0
    result = []
    for word in parts:
        new = word
        if (
            word not in NOUNS
            and word not in _READ_WORDS
            and word not in _CUES
            and not PROTECTED.fullmatch(word)
        ):
            if word == "grade":
                new = "gerade"
            elif (
                word == "ofen"
                and {"welche", "sind"} <= seen
                and seen.intersection({"fenster", "tueren", "schiebetueren"})
            ):
                # Only a plural opening question. The caller vetoes a real
                # label in the original text, including an inaccessible oven.
                new = "offen"
            else:
                new = frame_word(word, _QUESTION)
                if new == word and ("welche" in seen or "viele" in seen):
                    new = frame_word(word, NOUNS)
        edits += new != word
        result.append(new)
    return result if edits <= 2 else parts


def describe(masked, types, contacts):
    """Infer an independently checkable predicate, never a set of devices."""
    unwrapped, n = _INTEREST.subn("", masked)
    unwrapped, wish = _WISH.subn("", unwrapped)
    if n + wish > 1 or BLOCK.search(unwrapped) or MULTI.search(unwrapped):
        return None
    unwrapped = re.sub(r"\bfuer mich\b", "mir", unwrapped)
    parts = re.sub(r"\bim moment\b", "gerade", unwrapped).split()
    fixed = repair(parts)
    names = [w for w in fixed if w in NOUNS]
    # A finite form can supply the domain without an explicit noun.
    # "brennt" could also mean fire, "läuft" is not specific to a fan.
    emission = not names and fixed.count("leuchtet") == 1
    if emission:
        if not {"wo", "was", "ob"}.intersection(fixed):
            return None
        names = ["licht"]
    if len(names) != 1:
        return None
    name = names[0]
    kind = types[name]
    corrected = " ".join(fixed)
    direct = bool(n or wish or parts != fixed)
    # "an" can mark the category in "was ... an Lampen" rather than
    # a second polarity. This does not turn a count request into a list.
    bare = AREA.sub("", corrected).replace("in betrieb", "betrieb")
    if emission:
        bare = re.sub(r"\b(?:etwas|irgendwas)\b", "", bare)
    # Do not translate consumption, voltage or current into switch state.
    # For colloquial availability, only give an explicitly qualified proxy.
    if kind == "outlet" and name == "steckdosen" and fixed.count("strom") == fixed.count("haben") == 1:
        if not ({"welche", "wieviele", "viele", "anzahl", "ob"} & set(fixed)):
            return None
        bare = re.sub(r"\bhaben\b", "", re.sub(r"\bstrom\b", "eingeschaltet", bare))
        direct = True
    where = fixed.count("wo") == 1
    if where:
        bare = re.sub(r"\bwo\b", "", bare)
    category = "an " + name
    category_what = "was" in fixed and (" " + category + " ") in (" " + bare + " ")
    if category_what:
        bare = bare.replace(category, name, 1)
    cues = []
    for word in bare.split():
        if word in _CUES:
            if (word in _OPENINGS) != (kind in contacts):
                return None
            cues.append(_CUES[word])
        elif word in _ACTIVE:
            if word not in _VERBS.get(kind, ()):
                return None
            cues.append(True)
        elif word not in _READ_WORDS and word not in (name, "raum"):
            return None
    if len(cues) != 1:
        return None
    count = bool(_COUNT.search(corrected))
    # 'Licht' is a mass noun. A bare singular does not request names.
    plural_what = category_what and name in {
        "lichter",
        "lampen",
        "tueren",
        "steckdosen",
        "ventilatoren",
        "schiebetueren",
    }
    asks_what = "was" in fixed and (plural_what or emission and "ob" not in fixed)
    listing = bool(_WHICH.intersection(fixed) or asks_what or where)
    any_match = "ob" in fixed or "gibt es" in corrected or "was" in fixed and not asks_what
    if not (count or listing or any_match) and {"irgendein", "irgendeine", "irgendwelche"}.intersection(
        fixed
    ):
        any_match = True
        direct = True
    if count + listing + any_match != 1:
        return None
    operation = "count" if count else "list" if listing else "any"
    return kind, cues[0], operation, direct
