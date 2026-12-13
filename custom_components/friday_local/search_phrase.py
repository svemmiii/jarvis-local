"""Find the intact subject of an explicit dictionary or web lookup.

The returned phrase is only a candidate for the existing privacy and consent
checks. Never use the normalized command words as the subject.
"""

import re

from .intents import BLOCK
from .language import distance, frame_word

# Closed vocabulary. Tolerate one typing error only in the framing words.
FRAME = frozenset(
    "suche suchen nachschlagen nachsehen recherchieren recherchiere finden finde "
    "kannst koenntest wuerdest heraus nutze wikipedia internet online onlinelexikon "
    "websuche webrecherche internetsuche internetrecherche onlinesuche "
    "eintrag artikel begriff suchbegriff stichwort ausdruck lexikonartikel "
    "recherche informationen search research".split()
)
CHANNEL = re.compile(
    r"\b(?:wikipedia|internet|online|im (?:netz|web)|(?:web|internet|online)(?:suche|recherche)|"
    r"recherchier(?:e|en)?|research|the web|web search|on the internet)\b"
)
START = re.compile(
    r"^(?:(?:bei|auf|in) wikipedia recherchieren|kannst du|koenntest du|wuerdest du|can you|could you|would you|"
    r"recherchier(?:e|en)?|suche?|schlag(?:e)?|schau(?:e)?|sieh|gucke?|"
    r"mach dich|starte?|oeffne|ruf(?:e)?|finde?|lies|frage?|zeige?|nutze?|mach(?:e)?|fuehre|"
    r"was (?:steht|schreibt|sagt|weiss)|look up|search|research|find|what does|run a web search) "
)
END = re.compile(
    r" (?:eine suche|heraussuchen|schlau|nachschlagen|nachsehen|suchen|finden|recherchieren|nach|heraus|auf|durch|"
    r"steht|sagt|schreibt|say|say about|for me|fuer mich)$"
)
SOURCE = (
    r"(?:(?:bei|auf|in|ueber|on|im onlinelexikon) wikipedia|im (?:internet|web|netz)|"
    r"online|on the (?:web|internet)|the web)"
)
HEADER = re.compile(
    r"^(?:" + SOURCE + r"|(?:und zwar |jetzt )?fuer mich|for me|mir|mal|doch|kurz|"
    r"(?:eine[nr]? |de[nmrs] |das |die |the |a |an )?(?:wikipedia )?"
    r"(?:lexikonartikel|artikel|seite|beitrag|eintrag|suchbegriff|stichwort|begriff|"
    r"ausdruck|wort|thema|recherche|vorschau|abfrage|(?:web|online|internet)?suche|"
    r"(?:web|online|internet)recherche|informationen|(?:ein paar )?fakten|article|entry)|"
    r"etwas ueber|mit dem titel|nach dem|zum|zu|ueber|unter|nach|for|about|on|wikipedia|"
    r"information about|the topic of|a web search|fuer eine recherche|"
    r"heraus was) "
)
TRAILER = re.compile(r" (?:" + SOURCE + r")$")
CUE = re.compile(r"wi{1,2}k|wki|inter|inet|netz|recher|research|onli|olni|onll|web|nachschla|nachseh")
UNSAFE = re.compile(
    r"\b(?:und|oder|or|and|dann|danach|schalte?|stelle?|loesche?|sende?|"
    r"abbrechen|stop|stopp|nein|no|ja|yes|turn|set|cancel|switch)\b"
)


def _frame_word(token):
    if (
        token in FRAME
        or token in {"such", "find", "suche", "suchet", "frag", "frage", "schau"}
        or not 5 <= len(token) <= 21
        or not token.isalpha()
    ):
        return token
    hits = [
        word
        for word in FRAME
        if word[0] == token[0] and abs(len(word) - len(token)) <= 1 and distance(token, word) == 1
    ]
    return hits[0] if len(hits) == 1 else token


def lookup_request(text):
    """Recognize a polite request for a preview, with no free-form verb slot.

    Remove conditional words only as part of these complete constructions.
    The original request still undergoes privacy and household-name checks.
    """
    if len(text) > 150 or not CUE.search(text) or UNSAFE.search(text):
        return text
    if m := re.fullmatch(
        r"ich (haette gerne?|benoetige|\w+ mir) eine ((?:wikipedia suche|abfrage bei wikipedia|onlinesuche|internetsuche|websuche) (?:nach|zu|zum thema|zum stichwort) .+)",
        text,
    ):
        if m[1].endswith(" mir") and frame_word(m[1].split()[0], frozenset({"wuensche"})) != "wuensche":
            return text
        return "starte eine " + m[2]
    if m := re.fullmatch(
        r"nach welchem (?:artikel|eintrag) wuerde wikipedia (?:bei|zu) (.+?) suchen schau(?:e)? nach", text
    ):
        return "suche bei wikipedia nach " + m[1]
    if m := re.fullmatch(
        r"den (?:ausdruck|begriff|suchbegriff) (.+?) moechte ich (online|im netz|im internet) nachschlagen lassen",
        text,
    ):
        return "suche " + m[2] + " nach " + m[1]
    if m := re.fullmatch(
        r"darf ich dich bitten (.+?) (?:im netz|im internet|online) zu recherchieren", text
    ):
        return "recherchiere online " + m[1]
    return text


def lookup_phrase(text):
    """Match only at the two boundaries. Keep the original inner words verbatim."""
    if len(text) > 150 or not CUE.search(text) or BLOCK.search(text) or UNSAFE.search(text):
        return None
    original = text.split()
    if not 2 <= len(original) <= 24:
        return None
    frame = " ".join(map(_frame_word, original))
    if not CHANNEL.search(frame):
        return None
    start = START.match(frame)
    if not start and not re.search(r" (?:recherchieren|nachschlagen|nachsehen|suchen|finden)$", frame):
        return None
    left = start[0].count(" ") if start else 0
    right = len(original)
    frame = frame[start.end() :] if start else frame
    if start and start[0].endswith("you "):
        verb = re.match(r"(?:find|look up|search|research|run) ", frame)
        if verb:
            frame = frame[verb.end() :]
            left += verb[0].count(" ")
    # Strip whole grammatical groups only. A source may follow the subject.
    for _ in range(4):
        suffix = END.search(frame) or TRAILER.search(frame)
        if not suffix:
            break
        right -= suffix[0].count(" ")
        frame = frame[: suffix.start()]
    for _ in range(8):
        if frame.startswith("nach was "):
            break
        prefix = HEADER.match(frame)
        if not prefix:
            break
        left += prefix[0].count(" ")
        frame = frame[prefix.end() :]
    for opening, closing in (("nach was ", " bedeutet"), ("was es zu ", " gibt"), ("was ", " bedeutet")):
        if frame.startswith(opening) and frame.endswith(closing):
            left += opening.count(" ")
            right -= closing.count(" ")
            break
    if left >= right or CHANNEL.search(frame):
        return None
    return " ".join(original[left:right])
