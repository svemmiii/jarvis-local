"""Opt-in public encyclopedia queries. Only approved public terms leave the home."""

import asyncio
import ipaddress
import json
import re
from datetime import date
from difflib import SequenceMatcher
from time import monotonic

import aiohttp
from homeassistant.util.dt import now

from . import trace_data
from .access import check_actor
from .const import VERSION
from .model import Rejected, words
from .public_questions import TOPICS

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


def public_term(fragment):
    fragment = words(fragment).strip()
    if PRIVATE.search(fragment) or len(fragment) > 72:
        return None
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


async def household_name(rt, term):
    labels = getattr(rt.catalog, "exact_names", {})
    # Lookup terms have a bounded length. Check their contiguous names against the index.
    parts = words(term).split()
    fragments = {
        " ".join(parts[start:end])
        for start in range(len(parts))
        for end in range(start + 1, len(parts) + 1)
    }
    if any(fragment in labels for fragment in fragments):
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
    if mode in {"public_research", "public_status", "public_choice"}:
        if text in {"nein", "no", "cancel", "abbruch"}:
            return msg.reply("cancelled")
        if text in {"ja", "yes"} or mode == "public_choice" and text.isdecimal():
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
            if mode == "public_status":
                return preview(sess, msg, term, pending["age"])
            await check_actor(rt, actor)
            if not rt.settings.get("research_enabled") or pending["expires"] <= monotonic():
                raise Rejected("research_expired")
            if rt.web_active:
                raise Rejected("busy")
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
                if pending["age"]:
                    born = birth(extract)
                    if not born or re.search(r"\b(?:gestorben|died|verstorben)\b|†", extract, re.I):
                        raise Rejected("birth_unknown")
                    today = now().date()
                    return msg.reply(
                        "research_age",
                        name=title,
                        born=born.isoformat(),
                        age=age(born, today),
                        date=today.isoformat(),
                        source=source,
                    )
                return msg.reply(
                    "research_result",
                    title=title,
                    text=" ".join(extract.split())[:600],
                    date=now().date().isoformat(),
                    source=source,
                )
            except Rejected as exc:
                trace_data.record(web_error=exc.key)
                raise
            finally:
                rt.web_active.discard(actor.key)
                trace_data.record(web_ms=round((monotonic() - started) * 1000, 1))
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
    if not explicit and not (wants_age and question):
        return None
    if not rt.settings.get("research_enabled"):
        return msg.reply("birth_unknown" if wants_age else "research_disabled")
    if len(raw) > 150 or re.search(r"[/@:;=<>\n_\d]|\w\.\w", raw) or PRIVATE.search(text):
        return msg.reply("research_private")
    fragment = (explicit or question)[1]
    recognized = public_term(fragment)
    term = recognized or fragment
    if not safe_term(term) or await household_name(rt, term):
        return msg.reply("research_private" if explicit else "birth_unknown")
    return preview(sess, msg, term, wants_age, confirm_public=not recognized and (" " in term or wants_age))
