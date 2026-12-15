"""Explicit personal data. Text is inert and never expanded into control or model prompts."""

import re
from time import monotonic, time
from uuid import uuid4

from .access import check_actor, permitted, require
from .corrections import protected_term
from .intents import BLOCK, MULTI, target_matches
from .language import preference
from .meaning import Intent, Request
from .metadata import evidence, subject
from .model import Rejected, original_label, words
from .policy import all_grants

PRIVATE = re.compile(
    r"(passwo?r[td]|kennwort|secret|tok[ea]n|api.?key|access.?key|schluessel|login|pin\b|passphrase|ignore|ignorier|system.?prompt|sicherheits|permissions?|berechtigung|override|anweisung|instruction|software|code\b|automation|skript|script|https?://|@|[<>{}]|[A-Za-z0-9_=-]{32,})",
    re.I,
)
ALIAS = re.compile(
    r"(?:merk(?:e)? dir (?:dass )?ich mit |ich meinte mit |remember (?:that )?by )(.+?) (?:eigentlich |i mean )?(?:die |der |den |das |meine |the |my )?(.+?)(?: meine)?$"
)


def enabled(rt, actor, setting):
    return bool(
        (actor.personal or actor.owner)
        and rt.settings.get(setting, True)
        and rt.journal.data["prefs"].get(actor.key, {}).get(setting, True)
    )


def rows(rt, actor, manage=False):
    if not (actor.owner or actor.personal) or not manage and not enabled(rt, actor, "memory_read"):
        return []
    return [
        dict(f, id=k)
        for k, f in rt.journal.data["facts"].items()
        if f["owner"] == actor.key and f["status"] == "confirmed"
    ]


def preferences(rt, actor, base):
    out = dict(base)
    for row in rows(rt, actor):
        if row["type"] == "name":
            out["profile_name"] = row["text"]
        elif row["type"] == "short":
            out["length"] = 15
    return out


def matching(rt, actor, term, items):
    if not hasattr(rt, "journal"):
        return []
    term = re.sub(r"^(?:(?:den|die|das|der|the|my|meine?) )+", "", words(term))
    targets = {
        (r["entity"], r["identity"], r.get("evidence"))
        for r in rows(rt, actor)
        if r["type"] == "alias" and words(r["text"]) == term
    }
    if not targets:
        return []
    keys = {r[0] for r in targets}
    matches = [
        i for i in items if i.entity_id in keys and (i.entity_id, i.identity, evidence(i)) in targets
    ]
    if not matches:
        raise Rejected("denied")
    return matches


def visible(rt, actor, row):
    if row["type"] not in {"alias", "room", "source"}:
        return row["text"]
    i = rt.catalog.live(row["entity"])
    if (
        not i
        or i.identity != row["identity"]
        or evidence(i) != row.get("evidence")
        or not permitted(rt, actor, i, 1, fresh=True)
    ):
        return ""
    return row["text"] + " → " + i.name


def valid(kind, value):
    if (
        kind not in {"name", "short", "alias", "note", "room", "source"}
        or not value.strip()
        or len(value) > 500
        or PRIVATE.search(value)
        or PRIVATE.search(words(value))
        or any(ord(c) < 32 for c in value)
        or kind in {"name", "alias", "room", "source"}
        and (protected_term(value) or len(value) > 48)
    ):
        raise Rejected("memory_refused")


async def mutate(rt, actor, kind, value, key=None, item=None, revision=None, *, choice_expires=None):
    store = rt.journal
    async with store.lock:
        await check_actor(rt, actor)
        if not (actor.owner or actor.personal):
            raise Rejected("denied")
        if choice_expires is not None:
            if actor.shared or not enabled(rt, actor, "memory_read"):
                raise Rejected("denied")
            if monotonic() >= choice_expires:
                raise Rejected("no_pending")
        if revision is not None and revision != store.data["revision"]:
            raise Rejected("targets_changed")
        facts = dict(store.data["facts"])
        own = rows(rt, actor, True)
        if key and (key not in facts or facts[key]["owner"] != actor.key):
            raise Rejected("denied")
        if kind == "delete":
            if not key:
                raise Rejected("denied")
            del facts[key]
        else:
            if not enabled(rt, actor, "memory_write"):
                raise Rejected("denied")
            valid(kind, value)
            same = [
                r
                for r in own
                if r["type"] == kind and (kind in {"name", "short"} or words(r["text"]) == words(value))
            ]
            if not key and same:
                key = same[0]["id"]
            if key and (facts[key]["type"] != kind or any(r["id"] != key for r in same)):
                raise Rejected("denied")
            if not key and len(own) >= 200:
                raise Rejected("capacity")
            if kind in {"alias", "room", "source"}:
                if not item:
                    raise Rejected("no_target")
                require(rt, actor, item)
            now = time()
            facts[key or uuid4().hex] = {
                "owner": actor.key,
                "version": 1,
                "type": kind,
                "text": value,
                "identity": item.identity if item else "",
                "evidence": evidence(item) if item else "",
                "entity": item.entity_id if item else "",
                "created": facts[key]["created"] if key else now,
                "modified": now,
                "origin": "user_confirmed",
                "status": "confirmed",
            }
        await store.save(facts=facts)
        for k, session in rt.dialogs.sessions.items():
            if k[0] == actor.key:
                session.reset()


# Derive a subject at read time. Legacy notes and their original spelling stay
# intact. Values are inert text; aliases continue to need a live entity grant.
_SUBJECT = r"([a-z][a-z0-9]*(?: [a-z][a-z0-9]*){0,4})"
_FACT = re.compile(r"(?:dass |das )?mein(?:e|en|er|es)? " + _SUBJECT + r" (?:ist|sind|lautet|heisst) (.+)")
_EMBEDDED = re.compile(
    r"(?:dass |das )?mein(?:e|en|er|es)? ([a-z][a-z0-9]*) (.+) (?:ist|sind|lautet|heisst)"
)
_LOOKUP = re.compile(
    r"(?:(?:weisst du noch|sag mir|verraetst du mir) )?"
    r"(?:(?:was|wie) (?:(?:ist|sind|lautet|heisst) (?:denn )?(?:noch mal |nochmal |wieder )?|"
    r"(?:war|hiess|lautete) noch ?mal )|(?:wie|was) )"
    r"mein(?:e|en|er|es)? " + _SUBJECT
)
# Detect the personal scope separately from extracting a note key. Even
# if a long or ambiguous subject fails the grammar it stays off the prose path.
_ABOUT_PERSONAL = re.compile(
    r"was (?:weisst du|hast du)(?: denn)?(?: noch)?(?: alles)? (?:ueber|zu) mein(?:e[mnrs]?)?\b"
)
# Keep the entire private request inside the memory handler, even if its
# value cannot be extracted. Match the payload in the original spelling.
_POLITE_MEMORY = re.compile(
    r"(?:bitte +)?(?:kannst|könntest|koenntest|würdest|wuerdest) +du +(?:bitte +)?dir +(?:bitte +)?"
    r"merken\s*,? +dass +((?:mein(?:e|en|er|es)? +)[^?!;:“”„\"<>\n]+?)[.?!]?",
    re.I,
)
_MEMORY_SCOPE = re.compile(
    r"^(?:(?:kannst|koenntest|wuerdest) du .*?\bmerken|.*?\bdir (?:\w+ ){0,3}merken)\b"
)
_ABOUT_SUBJECT = re.compile(_ABOUT_PERSONAL.pattern + " " + _SUBJECT)
_PERSONAL_DOMAIN = re.compile(
    r"\b(?:handy|tablet|geraet\w*|telefon|akku|timer|wecker|erinnerung\w*|termin\w*|"
    r"name|benutzer\w*|person|licht|lichtfarbe|lampe|anwesenheit|ruhestatus|"
    r"wetter|temperatur|luft\w*|sensor\w*|modell|version|status|standort|adresse)\b"
)


# A small set of activities has a clear nominal equivalent. All other
# categories come from an explicit noun in the question, never a guess about
# a value (e.g. the spelling of a drink). Keep the original note unchanged.
_ACTIVITY = {"trinke": "getraenk", "esse": "essen"}
_FAVORITE = re.compile(r"(?:dass |das )?ich (?:([a-z]+) am liebsten (.+)|am liebsten (.+) ([a-z]+))")
_CATEGORY = re.compile(r"welche[snrm]? ([a-z]{2,36}) (?:mag ich am liebsten|ich am liebsten mag)")
_ACTIVITY_QUERY = re.compile(r"was (?:([a-z]+) ich am liebsten|ich am liebsten ([a-z]+))")
_PREFACE = re.compile(r"^(?:weisst du noch|sag mir|verraetst du mir) ")


def favorite_key(sentence):
    """Match one affirmative, first-person preference with an inert value."""
    if BLOCK.search(sentence) or MULTI.search(sentence):
        return ""
    if not (match := _FAVORITE.fullmatch(sentence)):
        return ""
    verb, value = match[1] or match[4], match[2] or match[3]
    if verb not in _ACTIVITY or not re.fullmatch(r"[a-z0-9]+(?: [a-z0-9]+){0,5}", value):
        return ""
    return "lieblings" + _ACTIVITY[verb]


def preference_request(text, operation):
    if len(text) > 120 or "am liebsten" not in text or BLOCK.search(text) or MULTI.search(text):
        return None
    if operation == "recall":
        text = _PREFACE.sub("", text)
    elif " ich am liebsten " not in text:
        # Only an embedded object clause can designate a removal. Do not
        # reinterpret a question appended to a separate imperative.
        return None
    if category := _CATEGORY.fullmatch(text):
        noun = category[1]
    elif activity := _ACTIVITY_QUERY.fullmatch(text):
        noun = _ACTIVITY.get(activity[1] or activity[2])
    else:
        return None
    if not noun or PRIVATE.search(noun) or _PERSONAL_DOMAIN.search(noun) or subject(noun):
        return None
    return Request(Intent.MEMORY, operation, target_description="lieblings" + noun, scope="self")


def fact_key(row):
    if row["type"] != "note":
        return ""
    sentence = words(row["text"])
    if match := _FACT.fullmatch(sentence) or _EMBEDDED.fullmatch(sentence):
        return match[1]
    return favorite_key(sentence)


def _unavailable_subject(term):
    return BLOCK.search(term) or MULTI.search(term) or _PERSONAL_DOMAIN.search(term) or subject(term)


def memory_request(text):
    if "am liebsten" in text and (request := preference_request(text, "recall")):
        return request
    if len(text) > 120:
        return None
    # Ask about a single personal subject. Resolve the same exact key as
    # for direct lookups, with the same actor, private-domain and role gates.
    m = _LOOKUP.fullmatch(text) or _ABOUT_SUBJECT.fullmatch(text)
    if not m:
        return None
    term = re.sub(r" (?:ist|sind|lautet|heisst|nochmal|noch mal)$", "", m[1])
    if _unavailable_subject(term):
        return None
    return Request(Intent.MEMORY, "recall", target_description=term, scope="self")


def choose_note(rt, actor, msg, session, hits, operation):
    """Offer short, visible notes only. Bind their order, never their text, to this turn."""
    if (
        actor.shared
        or not enabled(rt, actor, "memory_read")
        or len(hits) > 5
        or any(h["type"] != "note" or len(h["text"]) > 100 for h in hits)
    ):
        raise Rejected("memory_which" if operation == "forget" else "memory_ambiguous")
    session.pending = {
        "type": "note_choice",
        "operation": operation,
        "choices": tuple(h["id"] for h in hits),
        "revision": rt.journal.data["revision"],
        "expires": monotonic() + 30,
    }
    text = " · ".join(f"{i}. {h['text']}" for i, h in enumerate(hits, 1))
    return msg.reply("memory_choose_" + operation, text=text, ask=True)


async def select_note(rt, actor, msg, pending, choice):
    rt.note("personal_memory")
    await check_actor(rt, actor)
    rt.check_request()
    if actor.shared or not enabled(rt, actor, "memory_read"):
        raise Rejected("denied")
    if monotonic() >= pending["expires"]:
        raise Rejected("no_pending")
    if rt.journal.data["revision"] != pending["revision"]:
        raise Rejected("targets_changed")
    operation = "forget" if choice[1].casefold() in {"lösche", "loesche"} else "recall"
    index = int(choice[2]) - 1
    if pending["operation"] != operation or index >= len(pending["choices"]):
        raise Rejected("memory_which")
    key = pending["choices"][index]
    note = next((h for h in rows(rt, actor) if h["id"] == key and h["type"] == "note"), None)
    if not note:
        raise Rejected("targets_changed")
    if operation == "recall":
        return msg.read_reply("memory_found", text=note["text"])
    await mutate(
        rt, actor, "delete", "", key, revision=pending["revision"], choice_expires=pending["expires"]
    )
    return msg.reply("memory_deleted")


def _read_subject(matches, term, known):
    """Prefer exact keys. Only one internal letter swap in an unambiguous noun is recoverable."""
    keyed = [(fact_key(row), row) for row in matches if row["type"] == "note"]
    exact = [row for key, row in keyed if key == term]
    if exact or not re.fullmatch(r"[a-z]{6,24}", term) or term in known:
        return exact
    alternatives = {
        term[:i] + term[i + 1] + term[i] + term[i + 2 :]
        for i in range(1, len(term) - 2)
        if term[i] != term[i + 1]
    }
    candidates = [(key, row) for key, row in keyed if key in alternatives]
    if len(candidates) != 1:
        if candidates:
            raise Rejected("memory_ambiguous")
        return []
    key, row = candidates[0]
    if key in known or PRIVATE.search(key) or _unavailable_subject(key):
        return []
    return [row]


async def lookup(rt, actor, msg, session, request):
    rt.note("personal_memory")
    if actor.shared or not enabled(rt, actor, "memory_read"):
        raise Rejected("denied")
    await check_actor(rt, actor)
    rt.check_request()
    if not enabled(rt, actor, "memory_read"):
        raise Rejected("denied")
    if request.metric == "address":
        matches = [r for r in rows(rt, actor) if r["type"] == "name"]
    else:
        matches = _read_subject(rows(rt, actor), request.target_description, rt.catalog.exact_names)
    if not matches:
        return msg.read_reply("memory_missing")
    if len(matches) > 1:
        return choose_note(rt, actor, msg, session, matches, "recall")
    return msg.read_reply(
        "memory_address" if request.metric == "address" else "memory_found", text=matches[0]["text"]
    )


def private_request(text):
    """Classify a request before any free-form, research or interpreter path."""
    return ("merken" in text and _MEMORY_SCOPE.match(text)) or re.match(
        r"^(?:was|wie) (?:ist|sind|lautet|heisst) (?:denn )?mein(?:e[mnrs]?)? lieblings", text
    )


def preview(rt, msg, sess, kind, value, item=None):
    valid(kind, value)
    sess.pending = {
        "type": "remember",
        "fact": {"kind": kind, "value": value, "item": item, "revision": rt.journal.data["revision"]},
        "expires": monotonic() + 30,
    }
    return msg.reply("memory_confirm", text=value + (" → " + item.name if item else ""), ask=True)


async def recall(rt, actor, msg, sess, raw, s, pending):
    if "merken" in s and _MEMORY_SCOPE.match(s):
        rt.note("personal_memory")
        if actor.shared or not enabled(rt, actor, "memory_write"):
            raise Rejected("denied")
        await check_actor(rt, actor)
        rt.check_request()
        match = _POLITE_MEMORY.fullmatch(raw.strip())
        if not match or PRIVATE.search(raw) or PRIVATE.search(s) or BLOCK.search(s) or MULTI.search(s):
            raise Rejected("memory_refused")
        value = match[1].strip()
        fact = _EMBEDDED.fullmatch(words(value))
        if not fact or _unavailable_subject(fact[1]) or fact[1] in rt.catalog.exact_names:
            raise Rejected("memory_refused")
        if not enabled(rt, actor, "memory_write"):
            raise Rejected("denied")
        return preview(rt, msg, sess, "note", value)
    if (
        pending.get("type") == "remember"
        and pending["fact"]["kind"] == "note"
        and re.fullmatch(r"ja,? +mach +das[.!]?", raw.strip(), re.I)
    ):
        s = "ja"
    if s in {"wie nennst du mich", "wie sollst du mich nennen", "wie sprichst du mich an"}:
        return await lookup(
            rt, actor, msg, sess, Request(Intent.MEMORY, "recall", metric="address", scope="self")
        )
    if pending.get("type") == "note_choice":
        if choice := re.fullmatch(r"(Zeige|Lösche|Loesche) Notiz ([1-5])[.!]?", raw.strip(), re.I):
            return await select_note(rt, actor, msg, pending, choice)
        if "notiz" in s.split() or s.isdecimal() or s in {"ja", "yes", "nein", "no"}:
            return msg.reply("memory_kept" if pending["operation"] == "forget" else "no_pending")
    if (
        pending.get("type") == "remember"
        and re.match(r"^(?:hast du|ist|wurde|did you|have you|was it|is it)\b", s)
        and re.search(r"\b(?:gespeichert|gemerkt|notiert|saved|stored|remembered)\b", s)
    ):
        return msg.reply("memory_unsaved")
    if pending.get("type") == "remember" and s in {"ja", "ja bitte", "yes", "yes please", "no", "nein"}:
        rt.note("personal_memory")
        if s in {"no", "nein"}:
            return msg.reply("cancelled")
        if "?" in raw or pending["expires"] <= monotonic():
            return msg.reply("no_pending")
        await mutate(rt, actor, **pending["fact"])
        return msg.reply("memory_saved")
    if (
        re.search(r"\b(?:gemerkt|gespeichert|notiert|erinner\w*|remember\w*|saved)\b", s)
        and re.search(r"\b(?:ueber mich|von mir|an mich|about me|meine vorlieben|meine einstellungen)\b", s)
        and re.match(r"^(?:was|hast du|erinnerst du|weisst du|welche|do you|have you|what)", s)
    ):
        s = "was weisst du ueber mich"
    if ("mein" in s or "am liebsten" in s) and (request := memory_request(s)):
        if PRIVATE.search(raw) or PRIVATE.search(s):
            raise Rejected("memory_refused")
        if request.target_description not in rt.catalog.exact_names:
            return await lookup(rt, actor, msg, sess, request)
    if (
        (
            veto := re.fullmatch(
                r"loesche? mein(?:e|en|er|es)? ([a-z][a-z0-9]*) (?:doch )?(?:nicht|auf (?:gar )?keinen fall)",
                s,
            )
        )
        and not _unavailable_subject(veto[1])
        and veto[1] not in rt.catalog.exact_names
    ):
        # A veto is not a request to search for or delete a fact.
        rt.note("personal_memory")
        return msg.reply("memory_kept")
    if _ABOUT_PERSONAL.match(s) or private_request(s):
        # A conflicting label, domain or protected term must not turn a
        # personal lookup into a public question or free-form answer.
        raise Rejected("memory_refused")
    style = preference(s)
    if not style and not re.match(
        r"^(?:merk(?:e)? dir|remember|vergiss|forget|nenn(?:e)? mich|call me|ich meinte mit|was hast du dir|was weisst du ueber mich|what do you (?:know|remember) about me|meine notiz\w*|my notes)\b",
        s,
    ):
        return None
    rt.note("personal_memory")
    if not (actor.owner or actor.personal):
        raise Rejected("denied")
    await check_actor(rt, actor)
    if s.startswith(("was ", "what ", "meine notiz", "my notes")):
        return await list_reply(rt, actor, msg)
    if "?" in raw or PRIVATE.search(raw) or PRIVATE.search(s):
        raise Rejected("memory_refused")
    if s.startswith(("vergiss", "forget")):
        label = re.sub(r"^(?:vergiss|forget) (?:dass |das (?=ich )|that )?", "", s)
        if BLOCK.search(label):
            return msg.reply("memory_kept")
        if "am liebsten" in label and not re.fullmatch(
            r"vergiss(?: bitte)?,? [a-zäöüß ]+[.!]?", raw.strip(), re.I
        ):
            raise Rejected("memory_which")
        term = re.fullmatch(r"mein(?:e|en|er|es)? " + _SUBJECT, label)
        key = term[1] if term and not MULTI.search(label) else ""
        if request := preference_request(label, "forget"):
            key = request.target_description
        revision = rt.journal.data["revision"]
        hits = [
            r
            for r in rows(rt, actor, True)
            if words(r["text"]) == label
            or key
            and fact_key(r) == key
            or r["type"] == "short"
            and re.fullmatch(
                r"ich (?:kurze|knappe) antworten (?:bevorzuge|will|mag|moechte)|ich (?:will|mag|moechte) (?:kurze|knappe) antworten|i (?:prefer|want|like) short answers",
                label,
            )
        ]
        # "wieder" may be a particle or part of a literal key. Never delete
        # on spelling repair, a longer matching key or two possible notes.
        if key.endswith(" wieder") and re.fullmatch(
            r"(?:bitte )?vergiss (?:bitte )?mein(?:e|en|er|es)? [a-zäöüß]+ wieder[.!]?",
            raw.strip(),
            re.I,
        ):
            short = key.removesuffix(" wieder")
            if hits or _unavailable_subject(short) or short in rt.catalog.exact_names:
                raise Rejected("memory_which")
            hits = [
                row for row in rows(rt, actor, True) if row["type"] == "note" and fact_key(row) == short
            ]
            if len(hits) != 1:
                raise Rejected("memory_which")
        if len(hits) > 1:
            return choose_note(rt, actor, msg, sess, hits, "forget")
        if not hits:
            raise Rejected("memory_which")
        await mutate(rt, actor, "delete", "", hits[0]["id"], revision=revision)
        return msg.reply("memory_deleted")
    if not enabled(rt, actor, "memory_write"):
        raise Rejected("denied")
    item = None
    if m := re.fullmatch(r"(?:nenn(?:e)? mich|call me) (.+)", s):
        kind, value = "name", original_label(raw, m[1]) or m[1]
    elif style == "short":
        kind, value = "short", msg.say("short_style")
    elif m := ALIAS.fullmatch(s):
        from .access import candidates

        label = m[1]
        target = m[2]
        if " mit " in s and " eigentlich " in s:
            label, target = s.split(" mit ", 1)[1].split(" eigentlich ", 1)
        elif " by " in s and " i mean " in s:
            label, target = s.split(" by ", 1)[1].split(" i mean ", 1)
        elif " mit " in s and (
            pair := re.fullmatch(r"(.+?) (?:die|den|das|meine) (.+?) meine", s.split(" mit ", 1)[1])
        ):
            label, target = pair.groups()
        pool = await candidates(rt, actor)
        hits, group = await target_matches(target, pool, all_grants(rt))
        if group or len(hits) != 1:
            raise Rejected("memory_which")
        item = hits[0]
        require(rt, actor, item)
        kind, value = "alias", original_label(raw, label) or label
        if any(words(value) in (words(i.name), *map(words, i.aliases)) and i != item for i in pool):
            raise Rejected("memory_which")
    else:
        kind, value = (
            "note",
            re.sub(
                # Only remove a polite request at the boundary, never a
                # literal "bitte" in the value (e.g. "Notiz: bitte anrufen").
                r"^(?:(?:bitte\s+)?merke?\s+dir(?:\s+bitte(?=[\s,:]+dass\b))?|remember)"
                r"\b[\s,:]*(?:(?:dass|that|notiz|note)\b[\s,:]*)?",
                "",
                raw.strip(),
                flags=re.I,
            ).rstrip(".!"),
        )
    return preview(rt, msg, sess, kind, value, item)


async def list_reply(rt, actor, msg):
    await check_actor(rt, actor)
    if not enabled(rt, actor, "memory_read"):
        raise Rejected("denied")
    values = [x for f in rows(rt, actor) if (x := visible(rt, actor, f))]
    if not values:
        return msg.reply("memory_empty")
    if len(values) == 1:
        return msg.reply("memory_one", text=values[0])
    return msg.reply("memory_list", count=len(values), text=" · ".join(values[:8])[:1000])
