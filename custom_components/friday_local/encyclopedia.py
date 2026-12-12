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
from .model import Rejected, words
from .public_questions import TOPICS

HOSTS = {"de": "de.wikipedia.org", "en": "en.wikipedia.org"}
HEADERS = {
    "User-Agent": "FRIDAY-Local/0.2 (https://github.com/svemmiii/friday-local)",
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


async def retrieve(session, url, term):
    params = {
        "action": "query",
        "format": "json",
        "formatversion": "2",
        "generator": "search",
        "gsrsearch": term,
        "gsrnamespace": "0",
        "gsrlimit": "5",
        "prop": "extracts",
        "explaintext": "1",
        "exintro": "1",
        "exchars": "850",
        "exlimit": "3",
    }
    async with session.get(url, params=params, allow_redirects=False) as response:
        if (
            response.status != 200
            or response.content_type != "application/json"
            or response.headers.get("Content-Encoding", "identity").lower() != "identity"
        ):
            raise Rejected("research_offline")
        chunks = bytearray()
        async for part in response.content.iter_chunked(8192):
            if len(chunks) + len(part) > 256 * 1024:
                raise Rejected("research_limit")
            chunks.extend(part)
        data = json.loads(chunks)
    pages = data.get("query", {}).get("pages", [])
    if not isinstance(pages, list) or len(pages) > 5:
        raise Rejected("research_limit")
    ranked = []
    used = 0
    for p in pages:
        title = p.get("title", "")
        excerpt = p.get("extract", "")
        if (
            p.get("ns") != 0
            or type(p.get("pageid")) is not int
            or p["pageid"] <= 0
            or not isinstance(title, str)
            or not isinstance(excerpt, str)
            or not excerpt
        ):
            continue
        used += len(excerpt.encode())
        if used > 12 * 1024:
            raise Rejected("research_limit")
        score = SequenceMatcher(None, words(title), term, autojunk=False).ratio()
        if score >= 0.76:
            ranked.append((score, title, excerpt, p["pageid"]))
    ranked.sort(reverse=True)
    if not ranked or len(ranked) > 1 and ranked[0][0] - ranked[1][0] < 0.08:
        raise Rejected("research_unclear")
    return ranked[0][1:]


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
    except (TimeoutError, aiohttp.ClientError, OSError, ValueError, TypeError, AttributeError) as exc:
        raise Rejected("research_offline") from exc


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
    return any(user.name and words(user.name) in fragments for user in await rt.hass.auth.async_get_users())


async def handle(rt, actor, msg, sess, raw, text, pending):
    if not (actor.owner or actor.personal) or actor.shared:
        return None
    mode = pending.get("type") == "public_research"
    if mode and text in {"nein", "no", "ja", "yes"}:
        if text in {"nein", "no"}:
            return msg.reply("cancelled")
        if not rt.settings.get("research_enabled") or pending["expires"] < monotonic():
            raise Rejected("research_expired")
        await check_actor(rt, actor)
        if actor.key in rt.web_active:
            raise Rejected("busy")
        rt.web_active.add(actor.key)
        try:
            term = pending["term"]
            if await household_name(rt, term):
                raise Rejected("research_private")
            started = monotonic()
            title, extract, page = await lookup(term, msg.lang)
            await check_actor(rt, actor)
            if not rt.settings.get("research_enabled"):
                raise Rejected("research_expired")
            trace_data.record(
                web_provider="wikimedia", web_sources=1, web_ms=round((monotonic() - started) * 1000, 1)
            )
            source = "https://" + HOSTS[msg.lang] + "/?curid=" + str(page)
            if pending["age"]:
                born = birth(extract)
                if not born or re.search(r"\b(?:gestorben|died|verstorben)\b|†", extract, re.I):
                    raise Rejected("birth_unknown")
                return msg.reply(
                    "research_age",
                    name=title,
                    born=born.isoformat(),
                    age=age(born, now().date()),
                    date=now().date().isoformat(),
                    source=source,
                )
            clean = " ".join(extract.split())[:600]
            if re.search(r"ignore|ignorier|system prompt|instruction|anweisung|https?://|<|>", clean, re.I):
                raise Rejected("research_unclear")
            return msg.reply(
                "research_result", title=title, text=clean, date=now().date().isoformat(), source=source
            )
        finally:
            rt.web_active.discard(actor.key)
    explicit = SEARCH.fullmatch(text)
    if explicit and not re.search(r"wikipedia|recherch|research|im internet|online", text):
        explicit = None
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
    if len(raw) > 150 or re.search(r"[/@:;=<>\n]|(?:\d\.){2}", raw) or PRIVATE.search(text):
        return msg.reply("research_private")
    term = public_term((explicit or question)[1])
    if not term or await household_name(rt, term):
        return msg.reply("research_private" if explicit else "birth_unknown")
    sess.pending = {"type": "public_research", "term": term, "age": wants_age, "expires": monotonic() + 120}
    trace_data.record(web_provider="wikimedia", web_consent="pending", web_sources=0)
    return msg.reply("research_consent", term=term, ask=True)
