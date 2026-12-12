"""Exact DE/EN action grammar and target resolution."""

import asyncio
import re
from dataclasses import dataclass

from .metadata import correction
from .model import Rejected, norm, words

STOP = {
    "stopp",
    "stop",
    "danke",
    "danke friday",
    "das war alles",
    "abbrechen",
    "thanks",
    "thank you",
    "that is all",
}
FOLLOW = re.compile(
    r"(?:(?:und |and )?(?:jetzt |now )?)?(?:(?:mach|schalte|schalt|stell|turn|switch) (?:es |sie |ihn |die |it |them )?)?(?:wieder |back |again )?(an|ein|aus|on|off)(?: again)?"
)
GREETINGS = {
    "hey friday",
    "hallo friday",
    "hello friday",
    "hi friday",
    "friday",
    "hey",
    "hallo",
    "hello",
    "hi",
    "moin",
    "guten morgen",
    "good morning",
}
QUESTION = re.compile(
    r"^(?:ist|sind|warum|wieso|weshalb|wie|welch\w*|was|wo|wer|wann|kann ich|soll|is|are|why|what|who|where|when|how|which|does|do i)\b"
)
BLOCK = re.compile(
    r"\b(?:nicht|nichts|nie|weder|kein\w*|niemals|ausser|ohne|statt|wenn|falls|nachdem|sobald|spaeter|vielleicht|eventuell|wuerde|haette|nur falls|nicht mehr|not|nothing|neither|don t|do not|maybe|perhaps|would have|never|except|unless|without|instead|if|when|then)\b"
)
MULTI = re.compile(r"\b(?:und|oder|and|or|dann|danach|anschliessend)\b")
VERB = re.compile(
    r"^(?:schalten sie|schalte?|machen sie|mache?|stellen sie|stelle?|knipse?|turn|switch|set|dim(?:me)?)\b"
)
DOMAIN_WORDS = {
    "light": "licht lichter lampen lampe beleuchtung light lights lamp",
    "media_player": "tv fernseher television player lautsprecher speaker",
    "fan": "luefter ventilator fan fans",
    "switch": "steckdose schalter switch switches",
}


def strip_address(text):
    return (
        re.sub(r"(?:[,!]\s*|\s+)friday[.,!? ]*$", "", text.strip(), flags=re.I)
        if words(text) not in GREETINGS
        else text
    )


def clean(text):
    s = words(strip_address(text))
    s = re.sub(r"^(?:(?:okay|ok|hey friday|hallo friday|hello friday|friday) )+", "", s)
    return " ".join(part for part in s.split() if part not in {"bitte", "please"})


POLITE_COMMAND = re.compile(
    r"^(?:kannst du|koenntest du|koennen sie|koennten sie|can you|could you|would you) (.+)$"
)
GERMAN_ENDING = re.compile(
    r"(.+?) (einschalten|anschalten|ausschalten|anmachen|ausmachen|anknipsen|ausknipsen)"
)


@dataclass(frozen=True, slots=True)
class Command:
    action: str
    target: str
    percent: int | None = None


def parse_command(text):
    s = clean(text)
    polite = POLITE_COMMAND.fullmatch(s)
    if polite:
        s = polite[1]
    if (
        BLOCK.search(s)
        or MULTI.search(s)
        or QUESTION.match(s)
        or "?" in text
        and not polite
        or re.search(r"[-−+]\s*\d|\d[,.]\d", text)
    ):
        return None
    if m := GERMAN_ENDING.fullmatch(s):
        # A plain infinitive can address an exact device ("Flurlicht einschalten").
        # Keep descriptions of another speaker's intentions out of the action path.
        if re.search(
            r"\b(?:ich|du|sie|man|jemand|will|wollte|kann|soll|sagte|fragte|ob|wissen|sagen|hoeren|erklaeren)\b",
            m[1],
        ):
            return None
        return Command("off" if m[2].startswith("aus") else "on", m[1])
    if not VERB.match(s):
        return None
    body = VERB.sub("", s, count=1).strip()

    if m := re.fullmatch(r"(.+?) (?:auf|to) (\d{1,3})(?: prozent| percent)?", body):
        return Command("level", m[1], int(m[2])) if int(m[2]) <= 100 else None
    if m := re.fullmatch(r"(.+?) (an|ein|aus|on|off)", body):
        return Command("on" if m[2] in {"an", "ein", "on"} else "off", m[1])
    if m := re.fullmatch(r"(on|off) (.+)", body):
        return Command(m[1], m[2])
    return None


def area_target_terms(target, area):
    """Terms which can combine with this HA area to form the exact normalized target."""
    area = words(area)
    if not area:
        return set()
    terms = set()
    if target.startswith(area):
        terms.add(target[len(area) :].lstrip())
    for connector in (" im ", " in der ", " in dem ", " in ", " in the ", " "):
        ending = connector + area
        if target.endswith(ending):
            terms.add(target[: -len(ending)])
    return terms


async def search_items(items):
    """Give other HA work a turn during broad entity searches."""
    for pos, item in enumerate(items):
        if pos and pos % 64 == 0:
            await asyncio.sleep(0)
        yield item


def functions(item, grants):
    """Match room functions only with explicit semantic evidence, never by area alone."""
    terms = DOMAIN_WORDS.get(item.domain, "").split()
    if item.domain != "switch" or grants is None or not (grant := grants.get(item.entity_id)):
        return terms
    purpose = {"lighting": "light", "comfort_fan": "fan"}.get(grant.purpose)
    if not purpose:
        return terms
    vocabulary = DOMAIN_WORDS[purpose].split()
    labels = words(" ".join((item.name, item.device, item.kind, *item.aliases, correction(item, grant)[0])))
    if any(token.endswith(tuple(vocabulary)) for token in labels.split()):
        return [*terms, *vocabulary]
    return terms


def guard_exact(rt, actor, target, level=2):
    from .access import permitted

    term = re.sub(r"^(?:(?:den|dem|der|das|die|the) )+", "", words(target))
    for eid in getattr(rt.catalog, "exact_names", {}).get(term, ()):
        item = rt.catalog.live(eid)
        if not item or not permitted(rt, actor, item, level):
            raise Rejected("no_target")


async def target_matches(target, items, grants=None):
    """Resolve ID, then exact names, then room/domain terms. Yield during large scans."""
    normalized = norm(target)
    utterance = words(target)
    group = bool(re.search(r"\b(alle|saemtliche|beide|all|both)\b", utterance))
    s = re.sub(r"^(?:(?:den|dem|der|das|die|alle|allen|saemtliche|beide|the|all|both) )+", "", utterance)
    exact_ids, exact_names = [], []
    async for item in search_items(items):
        if "." in normalized and (item.entity_id == normalized or words(item.entity_id) == s):
            exact_ids.append(item)
        if s == words(item.name) or any(s == words(alias) for alias in item.aliases):
            exact_names.append(item)
    if exact_ids:
        return exact_ids, False
    if exact_names:
        return exact_names, group

    hits = []
    by_area = {}
    async for item in search_items(items):
        domain_terms = functions(item, grants)
        if s in domain_terms:
            hits.append(item)
            continue
        for area in (item.area, *item.area_aliases):
            if not area:
                continue
            if area not in by_area:
                by_area[area] = area_target_terms(s, area)
            possible = by_area[area]
            if possible and (
                not possible.isdisjoint(domain_terms)
                or words(item.name) in possible
                or any(words(alias) in possible for alias in item.aliases)
            ):
                hits.append(item)
                break
    return hits, group


def read_target(s):
    state = r"(?:an|ein|aus|eingeschaltet|ausgeschaltet|on|off)"
    moment = r"(?: (?:gerade|aktuell|momentan|jetzt|currently|now))?"
    direct = re.fullmatch(rf"(?:ist|sind|is|are) (.+?){moment} {state}", s)
    indirect = re.fullmatch(
        rf"(?:zeig(?:e)?|sag(?:e)?|pruef(?:e)?)(?: mir)? (?:nach )?ob (.+?){moment} "
        rf"(?:{state} (?:ist|sind)|leuchtet|leuchten|brennt|brennen)", s
    )
    m = direct or indirect or re.fullmatch(r"(?:status von|zustand von|state of|status of|lies|read) (.+)", s)
    return m[1] if m else None
