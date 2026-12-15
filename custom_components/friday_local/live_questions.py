"""Small, read-only grammars. Preserve device and room names verbatim."""

import re
import unicodedata

from . import memory, relations, trace_data
from .intents import BLOCK
from .language import PROTECTED, distance, frame_word, umlaut_word
from .light_phrases import literal_span
from .metadata import known_rooms
from .model import Rejected, words
from .policy import effective
from .spoken import embedded_state

# Common state inquiries should not need the scheduling and control parsers.
# A single literal indexed name is necessary, never a partial or fuzzy match.
_DIRECT = re.compile(
    r"(?:ist|is) (?:(?:die|das|der|the) )?([a-z][a-z0-9]{2,62}) "
    r"(?:an|ein|aus|eingeschaltet|ausgeschaltet|on|off)"
)
_STATE = re.compile(
    r"(?:ist @ (?:in betrieb|am leuchten|eingeschaltet|an|aus|ausgeschaltet|angeschaltet|abgeschaltet)|"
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


# Separate the request for information from the observed predicate. Only
# consume this grammar after replacing the single literal light by @.
_INQUIRY = re.compile(
    r"(?:(?:ich wuesste gerne?|ich (?:will|moechte) wissen|mich wuerde interessieren|weisst du) (ob) |"
    r"(?:sage?(?: mir)?(?: mal)?|(?:kannst|koenntest|wuerdest) du (?:mir )?"
    r"(?:(?:mal|kurz|eben|einmal) ){0,2}(?:sagen|sehen|schauen|nachsehen|nachschauen|pruefen|gucken)) "
    r"(?:(ob) )?)(.+)"
)
_STATE_WORDS = frozenset({"eingeschaltet", "ausgeschaltet", "angeschaltet", "abgeschaltet"})


def _state_frame(frame: str, raw: str, *, alternative: bool = False) -> bool:
    """Parse only the anonymous frame. No repaired text leaves this reader."""
    if alternative:
        # Only a complete polar question may end in "oder nicht". Require
        # the same literal target and a closed present-tense predicate.
        if not frame.endswith(" oder nicht"):
            return False
        frame = frame.removesuffix(" oder nicht")
    parts = _property_words(frame.split(), raw=raw, state=True)
    # Inspect the repaired predicate only inside a closed, read-only frame.
    # An isolated "no", punctuation and a negated instruction stay untouched.
    if parts[:1] in (["leuchtet"], ["brennt"]) and parts[-2:] == ["no", "ch"]:
        if re.search(r"\bno +ch[?!.]?\s*$", raw, re.I):
            parts[-2:] = ["noch"]
    frame = _ARTICLE.sub("@", _plain(" ".join(parts)))
    frame = " ".join(w for w in frame.split() if w not in {"denn", "eigentlich", "noch", "schon"})
    if inquiry := _INQUIRY.fullmatch(frame):
        frame = inquiry[3]
        if inquiry[1] or inquiry[2]:
            return bool(_STATE.fullmatch(embedded_state(frame) or ""))
    if alternative and not frame.startswith(("ist @ ", "leuchtet @", "brennt @")):
        return False
    return bool(_STATE.fullmatch(frame))


_OPENING = re.compile(
    r"(?:ist|steht|meldet) (?:(?:mein(?:e|er)?|die|der|das) )?@ "
    r"(?:(?:noch|schon|derzeit|jetzt|aktuell|gerade|denn|wieder) ){0,3}"
    r"(?:(?:auf|offen|geoeffnet)(?: oder (?:zu|geschlossen))?|"
    r"(?:zu|geschlossen)(?: oder (?:auf|offen|geoeffnet))?)"
)
_NEXT_OPENING = re.compile(r"und (?:(?:die|der|das|mein|meine) )?@")


_REPORT = re.compile(
    r"(?:(?:die|der|das) )?@ (?:ist|steht) (?:also |gerade |noch )?(?:zu|geschlossen|auf|offen|geoeffnet)"
)
_CONTACT_INQUIRY = re.compile(
    r"(?:kannst|koenntest|wuerdest) du (?:mir )?(?:mal |kurz |eben )?"
    r"(?:nachsehen|schauen|nachschauen|pruefen|sagen) ob (?:die |der |das )?"
    r"([a-z]{7,26}) (?:gerade |noch )?(?:offen|auf|zu|geschlossen|geoeffnet) (?:ist|steht)"
)


def _contact_inquiry(raw, text, known):
    """Only a complete indirect state question may repair one internal transposition."""
    match = _CONTACT_INQUIRY.fullmatch(text)
    if not match:
        return None
    term = match[1]
    if term not in words(raw).split() or term in _RESERVED:
        raise Rejected("which_source")
    found = literal_span(words(raw).split(), known)
    if found is not None:
        if not found or found[2] != term:
            raise Rejected("which_source")
        return term
    # Consult the complete index, including blocked devices and aliases.
    # Enumerating at most 23 alternatives is independent of household size.
    hits = {
        altered
        for i in range(1, len(term) - 2)
        if term[i] != term[i + 1] and (altered := term[:i] + term[i + 1] + term[i] + term[i + 2 :]) in known
    }
    if len(hits) > 1:
        raise Rejected("which_source")
    if not hits:
        return None
    name = hits.pop()
    if not any(k.startswith("binary_sensor.") for k in known[name]):
        return None
    return name


def named_contact(rt, actor, raw, text, continuation):
    """Keep repair inside a complete read. Never pass a candidate to device control."""
    if (
        len(text) > 150
        or rt.catalog.over_limit
        or not text.startswith(
            (
                "ist ",
                "steht ",
                "meldet ",
                "und ",
                "kannst ",
                "koenntest ",
                "wuerdest ",
                "das ",
                "die ",
                "der ",
            )
        )
        or (text.startswith("und ") and not continuation)
        or BLOCK.search(text)
        or not re.fullmatch(r"[a-zäöüß0-9 ,\-]+[?!.]?", raw.strip(), re.I)
    ):
        return None
    parts = text.split()
    if len(parts) > 16:
        return None
    known = rt.catalog.exact_names
    name = _contact_inquiry(raw, text, known)
    if name and name not in parts and not rt.catalog.selection_ready:
        raise Rejected("targets_changed")
    if not name:
        hit = literal_span(parts, known)
        if not hit:
            return None
        lo, hi, name = hit
        frame = " ".join([*parts[:lo], "@", *parts[hi:]])
        if not (
            _OPENING.fullmatch(frame)
            or continuation
            and _NEXT_OPENING.fullmatch(frame)
            or raw.rstrip().endswith("?")
            and _REPORT.fullmatch(frame)
        ):
            return None
        original = words(raw).split()
        if len(original) > 21 or not (source := literal_span(original, known)) or source[2] != name:
            return None
    keys = known[name]
    if not any(k.startswith("binary_sensor.") for k in keys):
        return None
    if (
        len(keys) != 1
        or name in _RESERVED
        or rt.db.has_aliases
        or relations.graph(rt)
        or any(f["type"] == "alias" for f in memory.rows(rt, actor))
    ):
        raise Rejected("which_source")
    item = rt.catalog.items.get(next(iter(keys)))
    if not item or name not in {words(item.name), *(words(a) for a in item.aliases)}:
        return None
    return item


def named_light(rt, actor, raw, text):
    """Only return metadata. sensor_reply still checks live identity and grants."""
    if (
        len(text) > 150
        or rt.catalog.over_limit
        or not text.startswith(
            (
                "ist ",
                "ich wuesste ",
                "ich will wissen ",
                "ich moechte wissen ",
                "mich wuerde interessieren ob ",
                "weisst du ob ",
                "sage ",
                "sag ",
                "wuerdest du ",
                "is ",
                "l",
                "b",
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
    # Keep the canonical spelling local. A keyboard can send a combining
    # diaeresis after the vowel instead of one precomposed character.
    raw = unicodedata.normalize("NFC", raw)
    # In this one preface the conditional describes the desire to know.
    # Never remove a conditional or negation from the clause itself.
    alternative = text.endswith(" oder nicht") and (
        " ob " in text or text.startswith(("ist ", "leuchtet ", "brennt "))
    )
    clause = text.removeprefix("mich wuerde interessieren ob ")
    if not re.fullmatch(r"[\w\s,']+[?!.]?", raw.strip()) or BLOCK.search(
        clause.removesuffix(" oder nicht") if alternative else clause
    ):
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
        hit = literal_span(tokens, known)
        if not hit:
            return None
        i, j, name = hit
        original = words(raw).split()
        if original != tokens:
            # clean() can remove an address or polite word inside a label.
            if len(original) > 24 or not (source := literal_span(original, known)) or source[2] != name:
                return None
        if not _state_frame(" ".join([*tokens[:i], "@", *tokens[j:]]), raw, alternative=alternative):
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
    if not item or name != words(item.name):
        return None
    if item.domain != "light" and not (
        item.domain == "switch"
        and (grant := effective(rt, item))
        and grant.identity == item.identity
        and grant.purpose == "lighting"
    ):
        return None
    trace_data.record(target_index="exact", mapping="local")
    return item


# Read cues are independent of word order in direct and embedded questions.
# Resolve one literal object before stripping particles or interpreting adjectives.
_PROPERTY = {
    **dict.fromkeys(
        "hell helligkeit helligkeitsstufe dimmstufe leuchtkraft lichtstaerke prozent gedimmt".split(),
        "brightness",
    ),
    **dict.fromkeys("warm kalt kelvin kelvinzahl lichtfarbe farbtemperatur".split(), "kelvin"),
}
_READ_HEAD = re.compile(
    r"^(?:und )?(?:(?:wie|wieviel|welche\w*|was (?:zeigt|hat|fuer)|auf wie|auf wieviel|auf welcher|mit welcher|"
    r"weisst du|weisste|sag[e]?|nenn[e]?|zeig[e]?|kannst du|koenntest du|wuerdest du)\b)"
)
_READ_LINKS = frozenset(
    "wie viel wieviel welche welchen welcher was auf hoch stark mit die der dem das ist hat "
    "steht sind zeigt an von vom bei beim am dieses davon leuchtet strahlt eingestellt "
    "und mir mal du sagen nennen zeigen nachsehen nachschauen ablesen aktuell aktuelle "
    "gegenwaertige derzeitige denn eigentlich nun jetzt momentan gerade derzeit im moment "
    "zurzeit genau stufe laeuft".split()
)
_READ_START = re.compile(
    r"^(?:(?:weisst du|weisste|sage?|nenne?|zeige?|kannst du|koenntest du|wuerdest du)"
    r"(?: mir)?(?: mal)?(?: sagen| nennen| zeigen| nachsehen| nachschauen)? )"
)


# German possession, including dative after "mit". Remove only the surrounding
# question frame after exact device lookup, keeping all other words for validation.
_PROPERTY_SURVEY = re.compile(
    r"wie sieht (?:es|s) (?:(?:denn|eigentlich|momentan|gerade|aktuell|derzeit|jetzt) ){0,3}mit (.+) aus"
)
_PROPERTY_WHAT = re.compile(r"was hat (.+?) fuer (?:eine )?(.+)")


# Only in an explicit question with an exact light. The original object has
# already been replaced by @. Never repair units, values, names or negations.
_READ_EDIT = frozenset(
    "hell warm helligkeit helligkeitsstufe dimmstufe leuchtkraft lichtfarbe "
    "farbtemperatur leuchtet brennt viel steht aktuell momentan "
    "derzeit gerade jetzt eigentlich denn noch".split()
)


# The state reader is the only caller that can repair a participle.
# Do not use any of these terms in the control or scheduling parsers.
_STATE_EDIT = _READ_EDIT | _STATE_WORDS
# One insertion can be a two-character transliteration of one umlaut.
_MAX_READ_WORD = max(map(len, _STATE_EDIT)) + 2


def _property_words(parts, *, raw="", state=False):
    choices = _STATE_EDIT if state else _READ_EDIT
    repaired = []  # type: list[str]
    edits = 0
    i = 0
    while i < len(parts):
        token = parts[i]
        i += 1
        # Exact reassembly, never polarity inference. A split "momentan"
        # must leave an independent predicate. "im Moment an" stays intact.
        if (
            i < len(parts)
            and token + parts[i] in {"derzeit", "zurzeit"}
            and "@" in parts
            and re.search(rf"\b{re.escape(token)} +{re.escape(parts[i])}\b", raw, re.I)
        ):
            # The article "der" is protected by the general spelling guard.
            # Only reassemble an exact temporal adverb after hiding the label.
            token += parts[i]
            i += 1
            edits += 1
        elif (
            state
            and i < len(parts)
            and (
                token + parts[i] in _STATE_WORDS
                or (
                    token == "moment"
                    and parts[i] == "an"
                    and i + 1 < len(parts)
                    and repaired[-1:] != ["im"]
                )
            )
        ):
            token += parts[i]
            i += 1
            edits += 1
        elif not PROTECTED.fullmatch(token):
            if i < len(parts) and token + parts[i] in _READ_EDIT and not PROTECTED.fullmatch(parts[i]):
                token += parts[i]
                i += 1
                edits += 1
            elif (
                token not in choices
                and 3 <= len(token) <= _MAX_READ_WORD
                and token.isalpha()
                and token not in _READ_LINKS
                and token not in _PROPERTY
                and token not in {"war", "wann", "wer", "welt", "kalt", "mehr", "sieht"}
            ):
                candidates = [
                    term
                    for term in choices
                    if term[0] == token[0]
                    and (term[-1] == token[-1] or term[-2:] == token[-2:][::-1])
                    and distance(token, term) == 1
                ]
                if len(candidates) == 1:
                    token = candidates[0]
                    edits += 1
                elif raw and not candidates:
                    # Tokenization expands ä/ö/ü to ae/oe/ue. Count the
                    # actual character in the raw word, never a digraph in
                    # a typed ASCII label. Ambiguous source spellings fail.
                    corrected = umlaut_word(raw, token, choices)
                    edits += corrected != token
                    token = corrected
        repaired.append(token)
    return repaired if edits <= 2 else parts


def lamp_properties(raw, text, catalog, *, focused):
    """Return one exact light or a request for the immediate focus, never a write."""
    raw = unicodedata.normalize("NFC", raw)
    if len(raw) > 160 or not re.fullmatch(
        r"[a-zäöüß0-9 ,]+[?!.]?", re.sub(r"(?<=sieht)['’](?=s\b)", " ", raw.strip(), flags=re.I), re.I
    ):
        return None
    if focused and text.startswith("mich wuerde interessieren wie "):
        # The conditional belongs to the wish to know, never to an action.
        # Only the closed property grammar below sees this isolated clause.
        if literal_span(text.split(), catalog.exact_names) is not None:
            return None
        text = text.removeprefix("mich wuerde interessieren ")
    parts = text.split()
    if not 1 <= len(parts) <= 23 or BLOCK.search(text):
        return None
    if not _READ_HEAD.match(text) and not text.startswith("und ") and "?" not in raw:
        return None
    explicit_question = text.startswith(("wie ", "welche ", "auf wie ", "und wie "))
    implicit_read = focused and text.startswith(("und ", "wie ", "welche ", "auf wie", "wieviel "))
    if not explicit_question and not implicit_read and not _PROPERTY.keys() & set(parts):
        return None
    hit = literal_span(parts, catalog.exact_names)
    if hit is False:
        return None
    label = ""
    if hit:
        begin, end, label = hit
        keys = catalog.exact_names[label]
        if not _PROPERTY.keys() & set(parts) and (len(keys) != 1 or label in _RESERVED):
            return None
        if label in _RESERVED or len(keys) != 1:
            raise Rejected("which_target")
        if not next(iter(keys)).startswith("light."):
            return None
        parts[begin:end] = ["@"]
        if explicit_question:
            repaired = _property_words(parts, raw=raw)
            if repaired != parts:
                # A filler stripped by clean() may itself be part of a name.
                # A newly produced property word may also name a second lamp.
                source = literal_span(words(raw).split(), catalog.exact_names)
                if not source or source[2] != label:
                    return None
                if literal_span(repaired, catalog.exact_names) is not None:
                    return None
            parts = repaired
    elif not focused:
        return None
    elif implicit_read:
        # Only in a question about a single, already verified light. Keep
        # repairs local to the read grammar. Never feed them to a writer.
        repaired = _property_words(parts, raw=raw)
        if repaired != parts and literal_span(repaired, catalog.exact_names) is not None:
            return None
        parts = repaired
    body = _READ_START.sub("", " ".join(parts).removeprefix("und "))
    if label:
        body = re.sub(r"^wie (hell|warm) isses ", r"wie \1 ist ", body)
        body = re.sub(
            r"^was fuer eine (lichtfarbe|farbtemperatur|helligkeit) hat ", r"welche \1 hat ", body
        )
    elif focused:
        body = re.sub(r"^wie (?:schaut|schauts|schaut s) mit ", "wie sieht es mit ", body)
        body = re.sub(r"^wie (hell|warm|kalt) is (sie|die|es)\b", r"wie \1 ist \2", body)
    if survey := _PROPERTY_SURVEY.fullmatch(body):
        body = survey[1]
    elif what := _PROPERTY_WHAT.fullmatch(body):
        body = f"{what[1]} {what[2]}"
    if body.startswith(("wie warm ist es", "wie kalt ist es")) and "leuchtet" not in body:
        return None  # Impersonal weather/room inquiry.
    tokens = body.split()
    if not tokens or tokens.count("und") > 1:
        return None
    subjects = [w for w in tokens if w in {"@", "sie", "es", "ihre", "ihrer", "ihren", "seine", "seiner"}]
    groups = body.split(" und ")
    if len(subjects) > 1 and not (
        focused
        and not label
        and subjects in (["sie", "sie"], ["es", "es"])
        and len(groups) == 2
        and all(part.split().count(subjects[0]) == 1 for part in groups)
        and not any(re.search(r"\b(?:warm|kalt) ist es\b", part) for part in groups)
    ):
        return None
    if set(tokens) - _PROPERTY.keys() - _READ_LINKS - set(subjects):
        return None
    metrics = []
    for group in groups:
        terms = _PROPERTY.keys() & set(group.split())
        roles = {_PROPERTY[t] for t in terms}
        if len(roles) != 1 or ("warm" in terms and "kalt" in terms):
            return None
        role = roles.pop()
        if role in metrics:
            return None
        metrics.append(role)
    if (
        not label
        and metrics == ["kelvin"]
        and not (
            "kelvin" in body
            or "farbtemperatur" in body
            or "lichtfarbe" in body
            or "leuchtet" in body
            or "strahlt" in body
            or "sie" in tokens
            or "die" in tokens
        )
    ):
        return None
    return label, metrics[0] if len(metrics) == 1 else "brightness_kelvin"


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


def named_light_level(text, known):
    """Distinguish a named lamp from an ambient measurement or a pronoun."""
    if not text.startswith(("wie ", "welche ", "und ")):
        return None
    match = re.fullmatch(
        r"(?:und )?(?:wie (warm|kalt|hell) (leuchtet|ist)|welche (farbtemperatur|helligkeit) hat) (?:das |die |der )?(.+?)(?: jetzt| gerade| aktuell)?",
        text,
    )
    if not match:
        return None
    label = match[4]
    # Let the existing, name-guarded follow-up parser resolve the previous lamp.
    # A time adverb inside the question does not introduce a new device.
    if label not in known and light_metric(text, known):
        return None
    if label not in known:
        label = label.removesuffix(" im moment").removesuffix(" eingestellt")
    if label in {"sie", "es", "die", "lampe", "leuchte", "licht"}:
        return None
    if match[2] == "ist" and label not in known and not re.search(r"\b\w*(?:lampe|licht|leuchte)\b", label):
        return None
    return label, ("brightness" if (match[1] or match[3]) in {"hell", "helligkeit"} else "kelvin")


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


_CLIMATE_NOUN = re.compile(r"wie hoch ist (?:die )?([a-z]{9,18}) @")
_METRIC_NOUNS = {"temperatur": "temperature", "luftfeuchtigkeit": "humidity"}


def _repaired_climate(frame, known):
    """Repair only a long metric noun after one literal area is masked."""
    if not (match := _CLIMATE_NOUN.fullmatch(frame)):
        return None
    token = match[1]
    if token in known or token in _METRIC_NOUNS or PROTECTED.fullmatch(token):
        return None
    hits = {
        role
        for word, role in _METRIC_NOUNS.items()
        if token.startswith(word[:4]) and distance(token, word, limit=2) <= (2 if len(word) >= 14 else 1)
    }
    return hits.pop() if len(hits) == 1 else None


_SPOKEN_METRIC = re.compile(
    r"wie hoch ist (?:der |die |das )?(co2(?: wert)?|temperatur|luftfeuchtigkeit) "
    r"(?:im|in der|in dem) ([a-z]{6,21})"
)


def _metric_room(text, rooms, known):
    """Narrow read-only repair. A room candidate is never an action target."""
    match = _SPOKEN_METRIC.fullmatch(text)
    if not match:
        return None
    metric, token = match.groups()
    if token in known or PROTECTED.fullmatch(token):
        return None
    hits = set()
    for room, aliases in rooms.items():
        for name in (room, *aliases):
            label = words(name)
            if token == label:
                return None  # The literal reader takes precedence.
            if distance(token, label) == 1:
                hits.add((room, label))
    if not hits:
        return None
    if len(hits) != 1 or literal_span(text.split(), known) is not None:
        raise Rejected("ask_location")
    room, label = hits.pop()
    # Restrict the single edit to a doubled letter or two adjacent swapped
    # characters. Never add, remove or change a location number.
    if not (
        label.isalpha()
        and label not in known
        and (
            sorted(token) == sorted(label)
            or re.sub(r"(.)\1", r"\1", label) == re.sub(r"(.)\1", r"\1", token)
        )
    ):
        raise Rejected("ask_location")
    role = "carbon_dioxide" if metric.startswith("co2") else _METRIC_NOUNS[metric]
    return room, role, False, _ROLES[role] + " im " + label


def room_question(hass, text, previous, known=()):
    """Resolve the entire room phrase first. Do not copy a previous reading."""
    if len(text) > 160 or not text.startswith(
        (
            "wie sieht ",
            "wie hoch ist ",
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
    rooms = known_rooms(hass)
    if repaired := _metric_room(text, rooms, known):
        return repaired
    matched = []
    for room, aliases in rooms.items():
        for label in {words(r) for r in (room, *aliases)}:
            if not label:
                continue
            if intro:
                if text == f"was ist mit dem {label} wie warm ist es dort":
                    matched.append((room, label, "temperature", False))
                continue
            if location is None:
                return None
            term = location[2]
            if term != label and not term.startswith(label + " "):
                continue
            frame = _plain(text[: location.start()] + "@" + term[len(label) :])
            follow = False
            if _TEMP.fullmatch(frame):
                role = "temperature"
            elif _HUM.fullmatch(frame):
                role = "humidity"
            elif frame.startswith("wie hoch ist "):
                role = _repaired_climate(frame, known)
                if not role:
                    continue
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
