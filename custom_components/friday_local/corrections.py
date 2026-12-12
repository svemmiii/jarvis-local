"""Confirmed owner vocabulary, bound to an existing grant and registry identity."""

import re
from dataclasses import replace
from time import monotonic

from .access import require
from .intents import search_items
from .metadata import correction, description, evidence, subject
from .model import Rejected, original_label, words

ALIAS = re.compile(
    r"(?:wenn ich (.+?) sage meine ich|when i say (.+?) i mean) (?:(?:die|den|meine?|the|my) )?(.+)"
)
ROOM = re.compile(r"(?:ordne (.+?) (?:dem )?raum (.+?) zu|assign (.+?) to (?:the )?room (.+))")
ROLE = re.compile(r"(?:verwende (.+?) als (.+)|use (.+?) as (.+))")


def protected_term(value):
    return (
        not 1 <= len(value) <= 64
        or not all(c.isalnum() or c in " -_" for c in value)
        or bool(
            re.search(
                r"\b(?:alle|all|ein|aus|an|off|on|ja|nein|yes|no|bitte|please|nicht|not)\b", words(value)
            )
        )
    )


async def learned_targets(rt, actor, target, items):
    from .memory import matching

    personal = matching(rt, actor, target, items)
    if not actor.owner:
        return personal
    term = re.sub(r"^(?:(?:den|die|das|der|the|my|meine?) )+", "", words(target))
    found = list(personal)
    async for item in search_items(items):
        g = rt.db.grants.get(item.entity_id)
        if g and g.alias and words(correction(item, g)[0]) == term:
            found.append(item)
    return found


async def propose_correction(rt, actor, msg, sess, raw, text, items):
    match = ALIAS.fullmatch(text) or ROOM.fullmatch(text) or ROLE.fullmatch(text)
    if not match:
        return None
    personal_alias = (
        not actor.owner and actor.personal and match.re is ALIAS and rt.settings.get("everyday")
    )
    if not actor.owner and not personal_alias:
        raise Rejected("denied")
    parts = [v for v in match.groups() if v]
    if match.re is ALIAS:
        field, value, target = "alias", parts[0], parts[1]
    else:
        field, target, value = ("room" if match.re is ROOM else "role"), *parts
    target = re.sub(r"^(?:die|den|das|mein(?:e|en|em)?|my|the) ", "", target)
    pool = [
        i for i in items if target in {words(i.name), words(i.entity_id), *(words(a) for a in i.aliases)}
    ]
    if len(pool) != 1:
        raise Rejected("which_source")
    value = original_label(raw, value)
    if protected_term(value):
        raise Rejected("unsupported")
    item = pool[0]
    require(rt, actor, item)
    if personal_alias:
        from . import memory

        if not memory.enabled(rt, actor, "memory_write"):
            raise Rejected("denied")
        memory.valid("alias", value)
        if any(words(value) in {words(i.name), *map(words, i.aliases)} and i != item for i in items):
            raise Rejected("memory_which")
        sess.pending = {
            "type": "remember",
            "fact": {
                "kind": "alias",
                "value": value,
                "item": item,
                "revision": rt.journal.data["revision"],
            },
            "expires": monotonic() + 30,
        }
        return msg.reply("memory_confirm", text=value + " → " + item.name, ask=True)
    if field == "role":
        value = subject(words(value))
        if not value:
            raise Rejected("role_invalid")
    sess.pending = {
        "type": "learn",
        "item": item,
        "field": field,
        "value": value,
        "expires": monotonic() + min(30, rt.settings["context_ttl"]),
    }
    return msg.reply(
        "confirm_mapping", name=item.name, value=value, field=msg.say("mapping_" + field), ask=True
    )


async def save(rt, item, field, value, *, actor=None, room_value=None, revision=None):
    from .access import edited_grant
    from .console import version

    async with rt.db.lock:
        if revision is not None and revision != version(rt):
            raise Rejected("conflict")
        current = rt.catalog.live(item.entity_id)
        grant = rt.db.grants.get(item.entity_id)
        if (
            not current
            or current != item
            or not grant
            or not grant.level
            or grant.identity != item.identity
            or rt.closed
        ):
            raise Rejected("denied")
        if actor is not None:
            if not actor.owner:
                raise Rejected("denied")
            require(rt, actor, current)
        if value and protected_term(value):
            raise Rejected("unsupported")
        if field == "role":
            updated = edited_grant(item, grant, "role", role=value)
            info = description(item, updated, rt.hass.states.get(item.entity_id))
            if value and info.conflict:
                raise Rejected("role_invalid")
        elif field == "mapping":
            if revision is None or room_value is None or (room_value and protected_term(room_value)):
                raise Rejected("unsupported")
            updated = replace(
                grant, alias=value, room=room_value, evidence=evidence(item) if value or room_value else ""
            )
        elif field in {"alias", "room"}:
            old_alias, old_room = correction(item, grant)
            alias, room = (value, old_room) if field == "alias" else (old_alias, value)
            updated = replace(
                grant, alias=alias, room=room, evidence=evidence(item) if alias or room else ""
            )
        else:
            raise Rejected("unsupported")
        await rt.db.commit(grants={**rt.db.grants, item.entity_id: updated})
        rt.rights_revision += 1
        for session in rt.dialogs.sessions.values():
            session.reset()
        rt.changed()
