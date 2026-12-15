"""Small offline intent classifier. Its output can only select read-only replies."""

import math
import re
from collections import Counter

from . import trace_data

# Short bilingual examples describe speech acts. Character features generalize across
# spelling and inflection; ambiguous or out-of-domain input is left to the router.
EXAMPLES = {
    "greeting": (
        "hey",
        "hallo",
        "halli hallo",
        "na ihr",
        "na du",
        "guten tag",
        "guten abend",
        "moin zusammen",
        "servus",
        "hello there",
        "good evening",
        "hi there",
    ),
    "chat": (
        "wie geht es dir",
        "wie gehts heute",
        "geht es ihnen gut",
        "alles gut bei dir",
        "alles klar bei dir",
        "wie laeufts",
        "how are you doing",
        "how is it going",
        "are you well",
    ),
    "praise": (
        "das war gut gemacht",
        "gut gemacht",
        "das war klasse",
        "super gemacht",
        "tolle arbeit",
        "schoen geloest",
        "great job",
        "well done",
        "nice work",
    ),
    "thanks": (
        "danke fuer die hilfe",
        "vielen dank",
        "dankeschoen",
        "besten dank",
        "danke vielmals",
        "thank you for helping",
        "thanks for your help",
    ),
    "bye": (
        "bis bald",
        "bis spaeter",
        "auf wiedersehen",
        "tschuess",
        "gute nacht",
        "see you later",
        "goodbye",
        "bye bye",
    ),
    "bored": (
        "ich langweile mich",
        "mir ist so langweilig",
        "langeweile",
        "nichts los",
        "i am bored",
        "i feel bored",
    ),
    "joke": (
        "hast du einen witz",
        "erzaehl einen witz",
        "kennst du einen guten witz",
        "sag etwas witziges",
        "tell a joke",
        "make me laugh",
    ),
}


def features(text):
    result = Counter()
    for word in text.split():
        result["w:" + word] += 2
        padded = "^" + word + "$"
        for size in (2, 3):
            result.update(padded[i : i + size] for i in range(len(padded) - size + 1))
    return result


def vector(text):
    f = features(text)
    return f, math.sqrt(sum(n * n for n in f.values()))


TRAINED = [(intent, *vector(example)) for intent, examples in EXAMPLES.items() for example in examples]


# An inverted index of the immutable training examples. Integer products,
# floating point division, tie order, anchors and thresholds are unchanged.
def _postings():
    result = {}
    for index, (_, example, _) in enumerate(TRAINED):
        for feature, count in example.items():
            result.setdefault(feature, []).append((index, count))
    return {key: tuple(value) for key, value in result.items()}


_POSTINGS = _postings()
OBJECTS = re.compile(
    r"\b(?:licht\w*|light\w*|lampe\w*|schalt\w*|mach(?:e|en)?|turn|switch|timer|sensor\w*|co2|nicht|kein\w*|not|never|wenn|if|wetter|weather)\b"
)


# A speech act needs a matching topic as well as a statistical score.
ANCHOR = {
    "greeting": r"\b(?:hallo|halli|hello|hi|hey|guten|gute[rm]|good|moin\w*|servus|na)\b",
    "chat": r"\b(?:geht\w*|laeuft\w*|fit|gut|klar|doing|going|well|how are)\b",
    "praise": r"\b(?:gemacht|geloest|klasse|arbeit|job|done|work|prima)\b",
    "thanks": r"\b(?:dank\w*|thank\w*)\b",
    "bye": r"\b(?:bis|wiedersehen|tschu\w*|nacht|later|bye|goodbye)\b",
    "bored": r"\b(?:langweil\w*|langeweil\w*|bored|nichts los)\b",
    "joke": r"\b(?:witz\w*|spass|jokes?|laugh)\b",
}
ANCHOR = {k: re.compile(v) for k, v in ANCHOR.items()}


def social(text):
    if len(text) > 112 or len(text.split()) > 14 or OBJECTS.search(text) or any(c.isdigit() for c in text):
        return ""
    if re.fullmatch(r"h[ae]+y+(?:h?o+)?(?: h?o+)?", text):
        return "greeting"
    if len(text) <= 3:
        # A short edit-distance match is safe only in this read-only greeting class.
        return "greeting" if re.fullmatch(r"h[aei][yi]|hey|hi|na", text) else ""
    if not text.strip():
        return ""
    sample, length = vector(text)
    scores = {}
    products = [0] * len(TRAINED)
    for feature, count in sample.items():
        for index, weight in _POSTINGS.get(feature, ()):
            products[index] += count * weight
    for dot, (intent, _, norm) in zip(products, TRAINED, strict=True):
        scores[intent] = max(scores.get(intent, 0), dot / (norm * length))
    best, second = sorted(scores, key=scores.get, reverse=True)[:2]
    trace_data.record(classifier_confidence=round(scores[best], 2))
    return (
        best
        if ANCHOR[best].search(text) and scores[best] >= 0.53 and scores[best] - scores[second] >= 0.09
        else ""
    )


DEFINITION = re.compile(
    r"^(?:(?:was|what) (?:ist|sind|is|are|bedeutet)|(?:warum|wieso|weshalb|why) (?:ist|sind|is|are)|(?:erklaer\w*|beschreib\w*|define|explain)|wie (?:funktioniert|entsteht)|how (?:does|do))\b"
)
LIVE_TOPIC = re.compile(
    r"\b(?:nachrichten|news|boerse\w*|aktienkurs\w*|preis\w*|prices?|aktien|sportresultat\w*|wahlergebnis\w*|gesetze?|laws?|latest|neuest\w*|recherch\w*|internet|online|search)\b"
)
TIME_FRAME = re.compile(
    r"\b(?:heute|gestern|morgen|today|yesterday|tomorrow|aktuell\w*|current\w*|jetzt|now)\b"
)
LIVE_QUESTION = re.compile(
    r"\b(?:gewinnt|gewonnen|spielt|praesident\w*|bundeskanzler\w*|president|won|winning|opening hours|oeffnungszeiten|passiert|geschah|happening|happened)\b"
)


def knowledge(text):
    anchored = re.search(
        r"\b(?:mein\w*|unser\w*|my|our|hier|here|zuhause|wohnung|wohnzimmer|kueche|badezimmer|im|daheim)\b|(?:sensor|light|switch|fan)\.",
        text,
    )
    conceptual = re.search(
        r"\b(?:erfunden|funktionsweise|entsteh\w*|ursprung|definition|bedeutung|allgemein|prinzip|unterschied zwischen|wozu dient|wofuer braucht man|wie (?:misst|erkennt|berechnet) man|invented|what makes|difference between|how (?:to|can one) measure|chemisch\w*)\b",
        text,
    )
    causal = re.search(
        r"^(?:weshalb|wieso|warum|wodurch|wie kommt es dass|was passiert wenn|wie kann es sein dass|why|what causes|how come)\b",
        text,
    ) and not re.search(
        r"\b(?:an|ein|aus|off|on|offen|geoeffnet|geschlossen|gestern|heute|yesterday|now|jetzt|sensor|status|unavailable|verfuegbar|erreichbar|schalt\w*|switch\w*)\b",
        text,
    )
    return bool((DEFINITION.search(text) or conceptual or causal) and not anchored)


def needs_live(text):
    return bool(LIVE_TOPIC.search(text) or TIME_FRAME.search(text) and LIVE_QUESTION.search(text))


def identity(text):
    text = re.sub(r"\bwieviel(e[rns]?)?\b", r"wie viel\1", text)
    if re.search(
        r"\b(?:wer (?:bin )?ich|wer ich bin|who am i|who i am|(?:mein(?:en)?|my) (?:name[n]?|nahme)|(?:wie )?(?:hei+s{1,3}[et]?|heisze|hiesse) i(?:ch|hc)|ich hei+s{1,3}e?|wie werd[e]? ich genannt|what am i called)\b",
        text,
    ):
        return "profile"
    if not re.search(r"\b(du|sie|deine?\w*|ihre?\w*|dir|friday|you|your)\b", text):
        return ""
    if re.search(r"\b(version|versionsnummer)\b", text):
        return "version"
    if re.search(r"\b(entitaet\w*|entit(?:y|ies)|eintraege)\b", text) and re.search(
        r"wie viel|anzahl|how many|count", text
    ):
        return "entities"
    if re.search(r"\b(ki|modell|model|ai)\b", text) and re.search(
        r"status|funktioniert|verfuegbar|erreichbar|online|working|available", text
    ):
        return "model"
    if re.search(r"(?:wie ich heisse|meinen namen|mein name|my name)", text):
        return "profile"
    if re.search(r"(?:geraete\w*|devices|berechtigungen|permissions)", text) and re.search(
        r"zugreifen|zugriff|access|hast|have", text
    ):
        return "permissions"
    if re.search(
        r"was (?:kannst du|koennen sie)|what can you do|deine faehigkeiten|your capabilities", text
    ):
        return "capabilities"
    if re.search(
        r"wer (?:bist du|sind sie)|wie (?:heis{1,3}t du|heissen sie)|who are you|what is your name", text
    ):
        return "identity"
    return ""


def self_reply(rt, actor, msg, intent, items):
    from .access import permitted
    from .const import VERSION

    if intent == "version":
        return msg.reply("self_version", value=VERSION)
    if intent == "profile":
        name = msg.settings["profile_name"] if actor.owner or actor.personal else ""
        if not name and (actor.owner or actor.personal) and actor.users:
            name = actor.users[0].name or ""
        return msg.reply("self_profile", name=name) if name else msg.reply("self_no_profile")
    if intent == "model":
        status = rt.provider.status if rt.settings["local_url"] else "not_configured"
        return msg.reply("self_model", value=msg.table.get("model_" + str(status), msg.say("unknown")))
    if intent in {"permissions", "entities"}:
        if not actor.users:
            return msg.reply("unidentified" if not actor.context.user_id else "profile_denied")
        if not items:
            return msg.reply("zero_effective")
        return (
            msg.reply("self_one_entity")
            if len(items) == 1
            else msg.reply("self_entities", count=len(items))
        )
    if intent == "capabilities":
        options = [msg.say("self_basic")]
        if items:
            options.append(msg.say("self_read"))
        if any(i.physical and permitted(rt, actor, i, 2) for i in items):
            options.append(msg.say("self_control"))
        from .delivery import job_rights

        rights = job_rights(rt, actor)
        for key in ("timer", "reminder"):
            if rights[key + "_delivery"]:
                options.append(msg.say("self_" + key))
            elif rights[key]:
                options.append(msg.say("self_" + key + "_limited"))
        return msg.reply("self_can", abilities=", ".join(options))
    return msg.reply("self_identity")
