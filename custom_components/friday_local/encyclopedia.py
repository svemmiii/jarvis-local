"""Opt-in public encyclopedia queries. Only approved public terms leave the home."""

import asyncio
import ipaddress
import json
import re
from dataclasses import dataclass
from datetime import date
from difflib import SequenceMatcher
from time import monotonic

import aiohttp
from homeassistant.util.dt import now

from . import people, trace_data
from .access import check_actor
from .const import VERSION
from .intents import BLOCK
from .model import Rejected, original_label, words
from .public_questions import TOPICS
from .search_phrase import UNSAFE, lookup_phrase, lookup_request

HOSTS = {"de": "de.wikipedia.org", "en": "en.wikipedia.org"}
HEADERS = {
    "User-Agent": f"FRIDAY-Local/{VERSION} (https://github.com/svemmiii/jarvis-local)",
    "Accept": "application/json",
    "Accept-Encoding": "identity",
}
SEARCH = re.compile(
    r"(?:recherchier\w*|suche?|such|schlag\w*|search|research|look up) (?:bitte )?(?:(?:bei|auf|in|on) wikipedia |online |im internet )?(?:nach |for )?(.+?)(?: nach)?"
)
PUBLIC = re.compile(r"(?:wer ist|wie alt ist|who is|how old is) (.+)")
PERSON = re.compile(
    r"(?:schauspieler(?:in)?|autor(?:in)?|public figure|actor|actress|author) ([^\W\d_]+(?: [^\W\d_]+){1,2})",
    re.I,
)
PRIVATE = re.compile(
    r"\b(?:mein\w*|unser\w*|my|our|ich|home|user|konto|sensor|zuhause|tracker|adresse|password|token|key|secret|wohnort|standort|telefon|kolleg\w*)\b"
)
MONTHS = "januar january, februar february, märz march, april april, mai may, juni june, juli july, august august, september september, oktober october, november november, dezember december".split(
    ", "
)


class PublicDNS(aiohttp.resolver.ThreadedResolver):
    async def resolve(self, host, port=0, family=0):
        if host not in HOSTS.values() or port != 443:
            raise OSError("Unapproved endpoint")
        rows = await super().resolve(host, port, family)
        for row in rows:
            address = ipaddress.ip_address(row["host"])
            if not address.is_global or address.is_multicast or address.is_reserved:
                raise OSError("Unapproved route")
        if not rows:
            raise OSError("No route")
        return rows


# Public scientific subjects are recognized separately from the paid-provider allowlist.
NATURE = {
    "gewitter": "gewitter",
    "gewittern": "gewitter",
    "regenboegen": "regenbogen",
    "wolken": "wolke",
    "nebel": "nebel",
    "schnee": "schnee",
    "wind": "wind",
    "windes": "wind",
    "vulkanen": "vulkan",
    "vulkane": "vulkan",
    "erdbeben": "erdbeben",
    "blitzen": "blitz",
    "kondenswasser": "kondensation",
    "kondensation": "kondensation",
    "polarlichtern": "polarlicht",
    "thunderstorms": "thunderstorm",
    "clouds": "cloud",
    "earthquakes": "earthquake",
    "rainbows": "rainbow",
    "condensation": "condensation",
    "lightning": "lightning",
}
SCIENCE = re.compile(
    r"(?:(?:die |der |the )?(?:entstehung|ursache\w*|bildung|physik|funktionsweise|formation|origins?|causes?|physics) "
    r"(?:von|eines|der|des|of)|wie (?:entstehen|entsteht|funktionier\w*)|how (?:does|do)) "
    r"(?:(?:ein|eine|der|die|das|a|the) )?(.+?)(?: form| work)?"
)


# Extra grammar is restricted to public science vocabulary. It never accepts a
# free-form name and does not expand public_questions.eligible for other providers.
SCIENCE_NOUNS = frozenset(
    """
    astronomie astrophysik lichtjahr planet stern sternwarte komet asteroid supernova galaxie
    sonnenfinsternis mondfinsternis polarlicht meteor meteorologie atmosphaere klimawandel
    niederschlag hagel regen rauhreif tau wind wolke blitz donner schall schwerkraft optik
    spiegelung reflexion brechung diffusion osmose verdunstung verdampfung
    sublimation sediment gestein erosion gletscher gebirge fluss geologie mineral
    star galaxy asteroid comet thunderstorm lightning cloud thunder sound
    reflection evaporation sediment glacier mountain gravity astronomy atmosphere geology
    """.split()
)
SCIENCE_SUBJECTS = {
    **{x: x for x in SCIENCE_NOUNS | TOPICS},
    **NATURE,
    **{v: v for v in NATURE.values()},
    "blitze": "blitz",
    "polarlichter": "polarlicht",
    "gewitterwolken": "gewitterwolke",
    "sterne": "stern",
    "sternen": "stern",
    "planeten": "planet",
    "galaxien": "galaxie",
    "kometen": "komet",
    "vulkans": "vulkan",
    "stars": "star",
    "volcanoes": "volcano",
    "glaciers": "glacier",
    "galaxies": "galaxy",
    "mountains": "mountain",
}
PUBLIC_FRAME = re.compile(
    r"(?:(?:recherchiere?|suche?|schlage?|schau|finde|besorge|zeige?|nenne|mach|"
    r"look up|search|research|find|show)(?: (?:mir|me|mal|doch|bitte)){0,3} |(?=(?:bei|auf) wikipedia ))"
    r"(?:(?:bei wikipedia|auf wikipedia|im internet|online|on wikipedia|"
    r"(?:den |die |eine )?wikipedia (?:artikel|quelle|suche)|the wikipedia article|wikipedia) )?"
    r"(?:(?:nach|zum begriff|infos zu|etwas ueber|ueber|zu|for|on|about|zum thema) )?(.+?)"
    r"(?: (?:auf wikipedia|on wikipedia))?(?: (?:nach|nachschlagen|suchen|recherchieren))?"
)


def scientific_request(text):
    """Match the whole request and return only a reviewed concept, never user text."""
    if len(text) > 150 or not re.search(r"wik|^re[asec]|^rch|online|im internet|^look up", text):
        return None
    from .language import distance

    text = re.sub(r"^(?:(?:kannst|koenntest|wuerdest) du |(?:can|could|would) you )", "", text)
    tokens = text.split()
    if not tokens:
        return None
    if tokens[0].startswith("r") and distance(tokens[0], "recherchiere") == 1:
        tokens[0] = "recherchiere"
    for i, word in enumerate(tokens):
        if word.startswith("wik") and distance(word, "wikipedia") == 1:
            tokens[i] = "wikipedia"
        if word.startswith("entst") and distance(word, "entstehung") == 1:
            tokens[i] = "entstehung"
    text = " ".join(tokens)
    if not re.search(r"\b(?:wikipedia|recherchiere?|research|online|im internet|look up)\b", text):
        return None
    if not (match := PUBLIC_FRAME.fullmatch(text)):
        return None
    subject = match[1]
    if m := re.fullmatch(r"wie (.+) (?:entstehen|entsteht|funktioniert|funktionieren)", subject):
        subject = m[1]
    elif m := SCIENCE.fullmatch(subject):
        subject = m[1]
    subject = re.sub(r"^(?:der|die|das|dem|den|ein|eine|the|a|an) ", "", subject)
    return SCIENCE_SUBJECTS.get(subject)


def complete_sentences(value, limit):
    """Emit complete lead sentences only. A truncated API fragment is never quoted."""
    text = " ".join(value.split())
    end = 0
    for m in re.finditer(r'(?<!\.)[.!?](?:[”"»“)]{0,2})(?=\s|$)', text):
        if m.end() > limit:
            break
        if re.search(
            r"\b(?:[A-Za-z]|bzw|bspw|etc|vgl|dr|prof|ca|\d{1,2})\.$", text[: m.end()], re.I
        ) and m.end() < len(text):
            continue
        if not text[: m.end()].endswith("..."):
            end = m.end()
    if not end:
        raise Rejected("research_extract")
    return text[:end]


def public_term(fragment):
    fragment = words(fragment).strip()
    if PRIVATE.search(fragment) or len(fragment) > 72:
        return None
    if m := SCIENCE.fullmatch(fragment):
        concept = m[1]
        if concept in NATURE or concept in TOPICS:
            return NATURE.get(concept, concept)
    if person := PERSON.fullmatch(fragment):
        return person[1]
    terms = [
        (SequenceMatcher(None, fragment, t, autojunk=False).ratio(), t)
        for t in TOPICS
        if t and abs(len(t) - len(fragment)) <= 2 and t[0] == fragment[:1]
    ]
    terms.sort(reverse=True)
    if terms and (
        terms[0][0] == 1
        or len(fragment) >= 6
        and terms[0][0] >= 0.86
        and (len(terms) == 1 or terms[0][0] - terms[1][0] > 0.08)
    ):
        return terms[0][1]
    return None


class Ambiguous(Rejected):
    def __init__(self, titles):
        super().__init__("research_unclear")
        self.titles = titles


def safe_content(value):
    return isinstance(value, str) and not re.search(
        r"ignore|ignorier|system prompt|instruction|anweisung|https?://|<|>|[\x00-\x08\x0b\x0c\x0e-\x1f]",
        value,
        re.I,
    )


async def api(session, url, **options):
    params = {"action": "query", "format": "json", "formatversion": "2", **options}
    async with session.get(url, params=params, allow_redirects=False) as response:
        if response.status == 429:
            raise Rejected("research_rate")
        if response.status != 200:
            trace_data.record(web_status=response.status)
            raise Rejected("research_http")
        if response.content_type != "application/json":
            raise Rejected("research_format")
        if response.headers.get("Content-Encoding", "identity").lower() != "identity":
            raise Rejected("research_encoding")
        chunks = bytearray()
        async for part in response.content.iter_chunked(8192):
            if len(chunks) + len(part) > 256 * 1024:
                raise Rejected("research_limit")
            chunks.extend(part)
        try:
            data = json.loads(chunks)
        except (ValueError, RecursionError) as exc:
            raise Rejected("research_format") from exc
    if not isinstance(data, dict):
        raise Rejected("research_format")
    if "error" in data or "errors" in data:
        raise Rejected("research_api")
    query = data.get("query", {})
    if not isinstance(query, dict) or not isinstance(query.get("pages", []), list):
        raise Rejected("research_format")
    pages = query.get("pages", [])
    if len(pages) > 5 or any(not isinstance(p, dict) for p in pages):
        raise Rejected("research_limit")
    return [
        p
        for p in pages
        if p.get("ns") == 0
        and type(p.get("pageid")) is int
        and p["pageid"] > 0
        and isinstance(p.get("title"), str)
        and 0 < len(p["title"]) <= 180
        and safe_content(p["title"])
        and "missing" not in p
    ]


async def retrieve(session, url, term):
    """One bounded search, followed by canonical resolution and a single extract if needed."""
    pages = await api(
        session,
        url,
        generator="search",
        gsrsearch=term,
        gsrnamespace="0",
        gsrlimit="5",
        gsrprop="redirecttitle",
        prop="pageprops",
        ppprop="disambiguation",
    )
    if not pages:
        raise Rejected("research_empty")
    trace_data.record(web_hits=len(pages))
    ranked = []
    for page in pages:
        key = words(page["title"])
        score = (
            1.0 if key == words(term) else SequenceMatcher(None, key, words(term), autojunk=False).ratio()
        )
        if score >= 0.76 or key.startswith(words(term) + " "):
            ranked.append((score, page))
    if not ranked:
        raise Rejected("research_unclear")
    ranked.sort(key=lambda row: row[0], reverse=True)
    score, selected = ranked[0]
    if score < 1 and len(ranked) > 1 and score - ranked[1][0] < 0.08:
        raise Ambiguous([p["title"] for rank, p in ranked if score - rank < 0.08][:3])
    if "disambiguation" in (selected.get("pageprops") or {}):
        raise Rejected("research_disambiguation")
    if not selected.get("extract"):
        # Resolve the original title, including Wikimedia-registered redirects. Never follow an HTTP redirect.
        params = {
            "prop": "extracts|pageprops",
            "ppprop": "disambiguation",
            "exintro": "1",
            "explaintext": "1",
            "exchars": "850",
            "exlimit": "1",
            "redirects": "1",
        }
        if score < 1:
            params["titles"] = term
        else:
            params["pageids"] = str(selected["pageid"])
        detail = await api(session, url, **params)
        if len(detail) != 1:
            raise Rejected("research_extract")
        selected = detail[0]
        if "disambiguation" in (selected.get("pageprops") or {}):
            raise Rejected("research_disambiguation")
    excerpt = selected.get("extract")
    if not isinstance(excerpt, str) or not excerpt.strip():
        raise Rejected("research_extract")
    if len(excerpt.encode()) > 12 * 1024:
        raise Rejected("research_limit")
    if not safe_content(excerpt):
        raise Rejected("research_filter")
    return selected["title"], excerpt, selected["pageid"]


async def lookup(term, lang):
    host = HOSTS[lang]
    try:
        async with asyncio.timeout(15):
            async with aiohttp.ClientSession(
                connector=aiohttp.TCPConnector(resolver=PublicDNS(), use_dns_cache=False),
                cookie_jar=aiohttp.DummyCookieJar(),
                trust_env=False,
                auto_decompress=False,
                headers=HEADERS,
            ) as session:
                return await retrieve(session, "https://" + host + "/w/api.php", term)
    except aiohttp.ClientConnectorDNSError as exc:
        raise Rejected("research_dns") from exc
    except (aiohttp.ClientSSLError, aiohttp.ServerFingerprintMismatch) as exc:
        raise Rejected("research_tls") from exc
    except TimeoutError as exc:
        raise Rejected("research_timeout") from exc
    except (aiohttp.ClientError, OSError) as exc:
        raise Rejected("research_offline") from exc
    except (ValueError, TypeError, AttributeError) as exc:
        raise Rejected("research_format") from exc


def age(born, today):
    if born > today:
        raise Rejected("birth_unknown")
    return today.year - born.year - ((today.month, today.day) < (born.month, born.day))


def birth(excerpt):
    month = {name: k for k, row in enumerate(MONTHS, 1) for name in row.split()}
    day_first = re.findall(
        r"(?:\(\s*\*|geboren (?:am )?|born(?: on)? )\s*(\d{1,2})\.?\s+([^\W\d_]+)\s+(\d{4})", excerpt, re.I
    )
    month_first = re.findall(r"\bborn\s+([A-Za-z]+) (\d{1,2}),? (\d{4})", excerpt, re.I)
    candidates = day_first + [(day, name, year) for name, day, year in month_first]
    try:
        dates = {date(int(year), month[name.lower()], int(day)) for day, name, year in candidates}
    except ValueError, KeyError:
        return None
    return dates.pop() if len(dates) == 1 else None


@dataclass(frozen=True, slots=True)
class Article:
    """Short-lived evidence from a confirmed fetch, never permission to fetch again."""

    sequence: int
    language: str
    title: str
    source: str
    retrieved: date
    born: date | None


def biographical_date(title, extract):
    """Accept an unambiguous date at the head of the subject's own biography only."""
    if re.search(r"\b(?:gestorben|died|verstorben|starb|deceased|tot)\b|†", extract, re.I):
        return None
    lead = " ".join(extract.split())
    if lead.casefold().startswith(title.casefold() + " "):
        lead = lead[len(title) :].lstrip()
    if not re.match(r"^(?:\(\s*\*|\(?\s*(?:geboren|born)\b)", lead, re.I):
        return None
    # A relative's birth date in a later sentence is not evidence about the title.
    first = birth(lead.split(")", 1)[0][:110])
    return first if first and first == birth(extract) else None


async def household_name(rt, term):
    labels = getattr(rt.catalog, "exact_names", {})
    # Lookup terms have a bounded length. Check their contiguous names against the index.
    parts = words(term).split()
    fragments = {
        " ".join(parts[start:end])
        for start in range(len(parts))
        for end in range(start + 1, len(parts) + 1)
    }
    if any(fragment in labels for fragment in fragments) or people.companion_mentioned(rt, term):
        return True
    names = [u.name for u in await rt.hass.auth.async_get_users()]
    names.extend(p.attributes.get("friendly_name") for p in rt.hass.states.async_all("person"))
    names.extend(x.get("profile_name") for x in rt.settings.get("profiles", {}).values())
    names.extend([rt.settings.get("profile_name"), rt.hass.config.location_name])
    names.extend(r.get("text") for r in rt.journal.data["facts"].values() if r.get("type") == "name")
    return any(
        name and (words(name) in fragments or set(parts).intersection(words(name).split()))
        for name in names
    )


def preview(sess, msg, term, wants_age, *, confirm_public=False):
    sess.pending = {
        "type": "public_status" if confirm_public else "public_research",
        "term": term,
        "age": wants_age,
        "language": msg.lang,
        "expires": monotonic() + 120,
    }
    trace_data.record(web_provider="wikimedia", web_consent="pending", web_sources=0)
    return msg.reply("public_confirm" if confirm_public else "research_consent", term=term, ask=True)


def safe_term(term):
    """Short concepts only. Do not repair private tokens or convert IDs to search terms."""
    if term in TOPICS and term.endswith("strasse"):  # Exact topic with an address-like suffix.
        return True
    return bool(
        2 <= len(term) <= 72
        and re.fullmatch(r"[^\W\d_]{2,36}(?: [^\W\d_]{1,30}){0,4}", term)
        and not PRIVATE.search(term)
        and not re.search(
            r"\b(?:device|geraet\w*|akku|batterie|battery|handy|tablet|phone|passwort|kennwort|login|api|schluessel|"
            r"nachbar\w*|freund\w*|familie|bruder|schwester|eltern|privat\w*|adresse|street|address|strasse|"
            r"email|mail|code|pin|wlan|wifi|ssid|ip|hausnummer|netzwerk|router|kueche|bad|flur|"
            r"wohnzimmer|schlafzimmer|temperaturwert|schalte|schalt|mach|bitte|sende|send|ignore|"
            r"mir|ich|du|er|sie|uns|wer|wie|was|wann|wo|you|your|me|his|her|friend|password|"
            r"the|that)\b|(?:strasse|gasse|platz|passwort|sensor|schluessel|adresse|str)\b",
            term,
        )
    )


async def handle(rt, actor, msg, sess, raw, text, pending):
    if not (actor.owner or actor.personal) or actor.shared:
        return None
    mode = pending.get("type")
    if re.fullmatch(r"(?:und )?wie alt ist (?:er|sie)(?: heute| jetzt)?", text):
        article = sess.recall("public_article", 120)
        if (
            not article
            or mode
            or article.sequence != sess.sequence
            or article.language != msg.lang
            or not rt.settings.get("research_enabled")
            or not article.born
        ):
            return msg.reply("birth_unknown")
        await check_actor(rt, actor)
        rt.check_request()
        if (
            sess.invalidated
            or not rt.settings.get("research_enabled")
            or sess.recall("public_article", 120) is not article
        ):
            return msg.reply("birth_unknown")
        today = now().date()
        reply = msg.say(
            "research_age",
            name=article.title,
            born=article.born.isoformat(),
            age=age(article.born, today),
            date=today.isoformat(),
            source=article.source,
        )
        return msg.read_reply("article_age", text=reply, retrieved=article.retrieved.isoformat())
    if mode == "public_retry":
        if text in {"nein", "no", "abbrechen", "cancel"}:
            return msg.reply("cancelled")
        if text in {"ja", "yes", "ja bitte", "yes please"}:
            return msg.reply("no_pending")
        if pending["expires"] <= monotonic() or pending["language"] != msg.lang:
            raise Rejected("research_expired")
        follow = re.fullmatch(
            r"(?:(?:und|and) )?(?:(?:was ist mit|wie waere es mit|what about|ich meinte|i meant|versuch es mit|stattdessen|eigentlich) )?(.{2,72})",
            text,
        )
        if follow and not re.match(
            r"^(?:wie (?!waere es mit)|wer |was (?!ist mit)|wann |warum |where |how |when |is |ist |schalt|mach|stell|merk|erinnere|stop|turn |switch |set |timer|danke|thanks|hallo|hello|war |zeige?|nenne|gib|erklaer|such|recherch|research|search|look up|explain)",
            text,
        ):
            corrected = follow[1]
            if (
                not safe_term(corrected)
                or re.search(r"[/@:;=<>\n_\d]|\w\.\w", raw)
                or await household_name(rt, corrected)
            ):
                return msg.reply("research_private")
            if not rt.settings.get("research_enabled"):
                return msg.reply("research_disabled")
            if pending["age"]:
                return preview(sess, msg, corrected, True, confirm_public=True)
            text = "research " + corrected
    if mode in {"public_research", "public_status", "public_choice"}:
        if text in {"nein", "no", "cancel", "abbruch"}:
            return msg.reply("cancelled")
        if (
            (mode != "public_choice" and text in {"ja", "yes"})
            or mode == "public_choice"
            and text.isdecimal()
        ):
            if (
                "?" in raw
                or not rt.settings.get("research_enabled")
                or pending["expires"] <= monotonic()
                or pending.get("language") != msg.lang
            ):
                raise Rejected("research_expired")
            await check_actor(rt, actor)
            if mode == "public_choice":
                if not re.fullmatch("[1-3]", text) or int(text) > len(pending["titles"]):
                    raise Rejected("research_unclear")
                term = words(pending["titles"][int(text) - 1])
                if not safe_term(term) or await household_name(rt, term):
                    raise Rejected("research_private")
                return preview(sess, msg, term, pending["age"])
            term = pending["term"]
            if await household_name(rt, term):
                raise Rejected("research_private")
            rt.check_request()
            if pending["expires"] <= monotonic():
                raise Rejected("research_expired")
            if mode == "public_status":
                return preview(sess, msg, term, pending["age"])
            await check_actor(rt, actor)
            # Recheck current labels after the final permission await. A rename or
            # new registration between preview and confirmation vetoes egress.
            if people.companion_mentioned(rt, term):
                raise Rejected("research_private")
            if not rt.settings.get("research_enabled") or pending["expires"] <= monotonic():
                raise Rejected("research_expired")
            rt.check_request()
            if rt.web_active:
                raise Rejected("busy", capacity="research")
            rt.web_active.add(actor.key)
            started = monotonic()
            trace_data.record(web_provider="wikimedia", web_consent="confirmed", web_sources=0)
            try:
                try:
                    title, extract, page = await lookup(term, msg.lang)
                except Ambiguous as exc:
                    await check_actor(rt, actor)
                    if not rt.settings.get("research_enabled"):
                        raise Rejected("research_expired") from exc
                    sess.pending = {
                        "type": "public_choice",
                        "titles": exc.titles,
                        "age": pending["age"],
                        "language": msg.lang,
                        "expires": monotonic() + 120,
                    }
                    return msg.reply(
                        "public_choose",
                        names=", ".join(f"{n}. {v}" for n, v in enumerate(exc.titles, 1)),
                        ask=True,
                    )
                await check_actor(rt, actor)
                if not rt.settings.get("research_enabled"):
                    raise Rejected("research_expired")
                trace_data.record(web_sources=1)
                source = "https://" + HOSTS[msg.lang] + "/?curid=" + str(page)
                if not safe_content(extract) or not safe_content(title):
                    raise Rejected("research_filter")
                today = now().date()
                born = biographical_date(title, extract)
                if born and born > today:
                    born = None
                if pending["age"]:
                    if not born:
                        raise Rejected("birth_unknown")
                    return msg.reply(
                        "research_age",
                        name=title,
                        born=born.isoformat(),
                        age=age(born, today),
                        date=today.isoformat(),
                        source=source,
                    )
                limit = (
                    260 if actor.channel.startswith("sat:") or msg.settings.get("length", 40) <= 20 else 600
                )
                excerpt = complete_sentences(extract, limit)
                if words(title) != words(term):
                    born = None
                sess.remember(
                    "public_article", Article(sess.sequence + 1, msg.lang, title, source, today, born)
                )
                sess.kind = "article"
                return msg.reply(
                    "research_result",
                    title=title,
                    text=excerpt,
                    date=today.isoformat(),
                    source=source,
                )
            except Rejected as exc:
                trace_data.record(web_error=exc.key)
                if exc.key in {
                    "research_empty",
                    "research_unclear",
                    "research_disambiguation",
                    "research_extract",
                }:
                    await check_actor(rt, actor)
                    if not rt.settings.get("research_enabled"):
                        raise Rejected("research_expired") from exc
                    sess.pending = {
                        "type": "public_retry",
                        "language": msg.lang,
                        "age": pending["age"],
                        "expires": monotonic() + 120,
                    }
                    return msg.reply("research_retry", reason=msg.say(exc.key), ask=True)
                raise
            finally:
                rt.web_active.discard(actor.key)
                trace_data.record(web_ms=round((monotonic() - started) * 1000, 1))
        if re.match(r"^(?:ja|yes|nein|no)\b", text):
            # An affirmative followed by a qualification is not consent.
            return msg.reply("cancelled")
    subject = scientific_request(text)
    request = lookup_request(text) if not subject else text
    phrase = lookup_phrase(request) if not subject else None
    # An unqualified search starts a Wikipedia preview. The term is still
    # checked for private content, household collisions and explicit consent.
    if not phrase and not subject and (short := re.fullmatch(r"suche? (?:mal )?nach (.{2,72})", text)):
        phrase = short[1]
    explicit = SEARCH.fullmatch(text)
    if explicit and not re.search(r"wikipedia|recherch|research|im internet|online", text):
        explicit = None
    text = re.sub(r"^wie (?:allt|alt) (?:ist ist|is|ist) ", "wie alt ist ", text)
    question = PUBLIC.fullmatch(text)
    wants_age = bool(re.match(r"wie alt ist|how old is", text))
    if (
        wants_age
        and question
        and not PERSON.fullmatch(question[1])
        and (
            public_term(question[1]) in TOPICS or re.match(r"(?:der|die|das|the|mein\w*|my) ", question[1])
        )
    ):
        return None
    if not subject and not explicit and not phrase and not (wants_age and question):
        return None
    if not rt.settings.get("research_enabled"):
        return msg.reply("birth_unknown" if wants_age else "research_disabled")
    if (
        len(raw) > 150
        or re.search(r"[/@:;=<>\n_\d]|\w\.\w", raw)
        or PRIVATE.search(request if phrase else text)
    ):
        return msg.reply("research_private")
    if (explicit or phrase) and (BLOCK.search(request if phrase else text) or UNSAFE.search(text)):
        return msg.reply("research_private")
    fragment = text if subject else phrase or (explicit or question)[1]
    if await household_name(rt, text if phrase else fragment):
        return msg.reply("research_private")
    recognized = subject or public_term(fragment)
    term = recognized or fragment
    # Preserve a single literal word with its original umlauts in both preview
    # and search. Validate the normalized spelling before restoring it.
    if phrase and not recognized and fragment.isalpha() and safe_term(fragment):
        spelling = original_label(raw, fragment).casefold()
        if spelling.isalpha() and words(spelling) == fragment:
            term = spelling
    if not safe_term(term) or not safe_term(words(term)) or await household_name(rt, term):
        return msg.reply("research_private" if explicit or phrase else "birth_unknown")
    return preview(sess, msg, term, wants_age, confirm_public=not recognized and (" " in term or wants_age))
