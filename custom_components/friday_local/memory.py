"""Explicit personal data. Text is inert and never expanded into control or model prompts."""

import re
from time import monotonic, time
from uuid import uuid4

from .access import check_actor, permitted, require
from .corrections import protected_term
from .intents import target_matches
from .language import preference
from .metadata import evidence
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


async def mutate(rt, actor, kind, value, key=None, item=None, revision=None):
    store = rt.journal
    async with store.lock:
        await check_actor(rt, actor)
        if not (actor.owner or actor.personal):
            raise Rejected("denied")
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


async def recall(rt, actor, msg, sess, raw, s, pending):
    if (
        pending.get("type") == "remember"
        and re.match(r"^(?:hast du|ist|wurde|did you|have you|was it|is it)\b", s)
        and re.search(r"\b(?:gespeichert|gemerkt|notiert|saved|stored|remembered)\b", s)
    ):
        return msg.reply("memory_unsaved")
    if pending.get("type") == "remember" and s in {"ja", "ja bitte", "yes", "yes please", "no", "nein"}:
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
        label = re.sub(r"^(?:vergiss|forget) (?:dass |that )?", "", s)
        hits = [
            r
            for r in rows(rt, actor, True)
            if words(r["text"]) == label
            or r["type"] == "short"
            and re.fullmatch(
                r"ich (?:kurze|knappe) antworten (?:bevorzuge|will|mag|moechte)|ich (?:will|mag|moechte) (?:kurze|knappe) antworten|i (?:prefer|want|like) short answers",
                label,
            )
        ]
        if len(hits) != 1:
            raise Rejected("memory_which")
        await mutate(rt, actor, "delete", "", hits[0]["id"])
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
                r"^(?:merk(?:e)? dir|remember)\b[\s,:]*(?:(?:dass|that|notiz|note)\b[\s,:]*)?",
                "",
                raw.strip(),
                flags=re.I,
            ).rstrip(".!"),
        )
    valid(kind, value)
    sess.pending = {
        "type": "remember",
        "fact": {"kind": kind, "value": value, "item": item, "revision": rt.journal.data["revision"]},
        "expires": monotonic() + 30,
    }
    return msg.reply("memory_confirm", text=value + (" → " + item.name if item else ""), ask=True)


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
