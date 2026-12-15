"""Scoped, read-only household status. Aggregate evidence is never a count of appliances."""

from dataclasses import dataclass, replace
from time import time

from homeassistant.helpers import area_registry as ar

from . import equipment, group_language, metadata, policy, selection, trace_data
from .access import permitted, require
from .intents import search_items
from .model import Rejected, Reply, words

NOUNS = {
    "light": "licht lichter lampen lampe leuchten",
    "fan": "luefter ventilator ventilatoren",
    "switch": "schalter",
    "outlet": "steckdose steckdosen",
    "window": "fenster fensterkontakte fensterkontakt",
    "door": "tuer tueren tuerkontakte tuerkontakt",
    "sliding": "schiebetuer schiebetueren",
}
TYPES = {token: key for key, line in NOUNS.items() for token in line.split()}
STATES = {
    "an": True,
    "eingeschaltet": True,
    "angeschaltet": True,
    "aus": False,
    "ausgeschaltet": False,
    "offen": True,
    "auf": True,
    "geoeffnet": True,
    "zu": False,
    "geschlossen": False,
}
CONTACT = {"window", "door", "sliding"}
FRAMES = {
    "ist",
    "sind",
    "welche",
    "welcher",
    "welches",
    "wie",
    "wieviele",
    "brennen",
    "leuchten",
    "laufen",
    "laeuft",
    "brennt",
    "leuchtet",
}
REMOVE = set(
    "das die der eine ein einen alle noch gerade aktuell momentan zurzeit derzeit jetzt denn schon irgendwo irgendein irgendeine irgendwelche eigentlich bei mir zuhause daheim wohnung haus in im zu hause raum von meine meinen meiner unserer unsere vom welche welcher welches wie viele wieviele sind ist brennen leuchten laufen laeuft brennt leuchtet".split()
)
DISPLAYS = {"browser_mod", "fully_kiosk", "fully_kiosk_browser"}


@dataclass(frozen=True, slots=True)
class Question:
    kind: str
    wanted: bool
    room: str
    count: bool
    universal: bool
    switch_only: bool = False


def parse(hass, text):
    if len(text) > 150:
        return None
    parts = text.replace("zu hause", "zuhause").split()
    if not parts or (parts[0] not in FRAMES and len(parts) != 1):
        return None
    if parts[0] == "wie" and parts[1:2] != ["viele"]:
        return None
    names = [w for w in parts if w in TYPES and not (w == "leuchten" and "lampen" in parts)]
    if len(names) != 1:
        return None
    name = names[0]
    kind = TYPES[name]
    if len(parts) == 1 and name not in {
        "lichter",
        "lampen",
        "fenster",
        "tueren",
        "steckdosen",
        "luefter",
        "schalter",
    }:
        return None
    if (
        len(parts) > 1
        and parts[0] in {"ist", "laeuft", "brennt", "leuchtet"}
        and kind not in CONTACT
        and not set(parts) & {"irgendein", "irgendeine", "ein", "eine", "noch", "irgendwo"}
    ):
        # Keep singular, named and conversational targets on the existing path.
        return None
    if parts[:2] == ["wie", "viele"] and name in {"schalter", "fenster", "luefter"} and len(parts) == 3:
        return None
    states = [w for w in parts if w in STATES]
    if len(states) > 1 or (
        not states
        and len(parts) > 1
        and not set(parts) & {"laufen", "brennen", "leuchten", "laeuft", "brennt", "leuchtet"}
    ):
        return None
    if states and (states[0] in {"offen", "auf", "geoeffnet", "zu", "geschlossen"}) != (kind in CONTACT):
        return None
    if kind in CONTACT and not states and len(parts) > 1:
        return None
    residual = " ".join(w for w in parts if w not in REMOVE and w != name and w not in STATES)
    room = ""
    if not residual and (scope := group_language.AREA.search(text)):
        # Articles, 'room' and filler words are omitted in the short local
        # grammar. An explicit but incomplete area can never become global.
        if group_language.AREA.search(text, scope.end()) or text[scope.end() :].partition(" ")[0] not in {
            "haus",
            "wohnung",
        }:
            return None
    if residual:
        matches = [
            area
            for area, aliases in metadata.known_rooms(hass).items()
            if any(residual == words(alias) for alias in (area, *aliases))
        ]
        if len(matches) != 1:
            return None
        room = matches[0]
    return Question(
        kind, STATES[states[0]] if states else True, room, parts[0] in {"wie", "wieviele"}, "alle" in parts
    )


# Only a single, named HA area may be elided from the model input. The
# interpreter receives neither the area nor its members or their states.
@dataclass(frozen=True, slots=True)
class GroupHint:
    masked: str
    question: Question
    operation: str
    direct: bool
    area_stamp: tuple

    @property
    def state(self):
        if self.question.kind in CONTACT:
            return "open" if self.question.wanted else "closed"
        return "on" if self.question.wanted else "off"


def _room(hass, span, *, exact=False):
    candidates = [
        (area, name)
        for area, aliases in metadata.known_rooms(hass).items()
        for alias in (area, *aliases)
        if (name := words(alias)) and (span == name or not exact and span.startswith(name + " "))
    ]
    unique = set(candidates)
    return unique.pop() if len(unique) == 1 else None


def _area_stamp(hass, room):
    """Distinguish a renamed or recreated area even when its slug is reused."""
    if not room:
        return ()
    area = ar.async_get(hass).async_get_area_by_name(room)
    if not area or area.name != room:
        raise Rejected("targets_changed")
    return (area.id, area.created_at.isoformat(), area.modified_at.isoformat())


def context(hass, q):
    # This tuple only describes a read predicate. It is not a device binding.
    return (q.kind, q.wanted, q.count, q.universal, q.room, _area_stamp(hass, q.room), q.switch_only)


def follow(hass, text, prior):
    """Resolve a view and/or room. Never transfer members or previous readings."""
    change = group_language.frame(text)
    if len(prior or ()) != 7 or not change:
        return None
    kind, wanted, count, universal, old_room, stamp, switch_only = prior
    if stamp != _area_stamp(hass, old_room):
        raise Rejected("targets_changed")
    q = Question(kind, wanted, old_room, count, universal, switch_only)
    if change[0] == "open_count":
        if universal or kind not in CONTACT or wanted is not True:
            return None
        return replace(q, count=change[1])
    if change[0] == "view":
        # After "all" it is unclear whether the exceptions or matches are meant.
        return None if universal else replace(q, count=change[1])
    if change[0] == "restated":
        count = group_language.projection(text, kind, wanted, CONTACT)
        return None if universal or count is None else replace(q, count=count)
    if change[0] == "combined":
        scope = change[1]
        if universal or not (room := _room(hass, text[scope.end() :])):
            return None
        remaining = (text[: scope.start()] + text[scope.end() + len(room[1]) :]).strip()
        count = group_language.projection(" ".join(remaining.split()), kind, wanted, CONTACT)
        return None if count is None else replace(q, room=room[0], count=count)
    if not change[1] or not (room := _room(hass, change[1], exact=True)):
        return None
    return replace(q, room=room[0])


def opening_survey(hass, text):
    """Reuse the scoped read grammar for a survey with no place qualifier.

    Reject every unresolved area, including a real area called 'Moment'.
    No spelling correction here can introduce a device, site or command.
    """
    if len(text) > 160 or not text.startswith(
        ("wie", "welch", "sind ", "ist ", "sag", "kannst ", "koenntest ", "nenn", "zeig", "gib ", "weisst ")
    ):
        return None
    parts = text.split()
    if {"raum", "da", "dort"}.intersection(parts) or not group_language.opening_predicate(parts):
        return None
    if "im moment" in text:
        if any(
            " im " + words(label) + " " in " " + text + " "
            for area, aliases in metadata.known_rooms(hass).items()
            for label in (area, *aliases)
        ):
            return None
        text = (" " + text + " ").replace(" im moment ", " gerade ").strip()
    if group_language.AREA.search(text) or {"in", "im", "bei", "von", "unter"}.intersection(text.split()):
        return None
    if not (detail := group_language.describe(text, TYPES, CONTACT)):
        return None
    kind, wanted, operation, _ = detail
    if kind not in CONTACT:
        return None
    return Question(kind, wanted, "", operation == "count", False)


def group_hint(hass, text):
    """Resolve the actual room before reading or correcting grammatical slots."""
    if len(text) > 200 or not group_language.AREA.search(text):
        return None
    scopes = list(group_language.AREA.finditer(text))
    # "im Moment" can occupy a time slot next to the real area. Never
    # discard a second possible location, including an alias or a prefix.
    if len(scopes) == 2:
        for scope in scopes:
            if scope[0] == "im " and text[scope.end() :].split()[:1] == ["moment"]:
                rest = text[scope.end() :] + " "
                if any(
                    rest.startswith(words(label) + " ")
                    for area, aliases in metadata.known_rooms(hass).items()
                    for label in (area, *aliases)
                ):
                    return None
                scopes.remove(scope)
                break
    if (
        len(scopes) != 1
        or "raum" in text.split()
        or not (
            group_language.GROUP.search(text) or {"welche", "viele", "leuchtet"}.intersection(text.split())
        )
    ):
        return None
    pos = scopes[0].end()
    if not (room := _room(hass, text[pos:])):
        return None
    area, alias = room
    masked = text[:pos] + "raum" + text[pos + len(alias) :]
    if not (detail := group_language.describe(masked, TYPES, CONTACT)):
        return None
    kind, wanted, operation, direct = detail
    return GroupHint(
        masked,
        Question(kind, wanted, area, operation != "list", False, "strom" in masked.split()),
        operation,
        direct,
        _area_stamp(hass, area),
    )


def match(item, grant, query):
    kind = query.kind
    if item.platform in DISPLAYS or item.platform == "remote_homeassistant":
        return False
    if kind in CONTACT:
        if item.domain != "binary_sensor":
            return False
        info = metadata.description(item, grant)
        if info.form != "current" or info.conflict or info.role not in policy.CONTACTS:
            return False
        names = words(" ".join((item.name, item.entity_id, item.device, *item.aliases)))
        if kind == "sliding":
            return "schiebetuer" in names
        if info.role == "opening":
            return (
                ("fenster" in names and "tuer" not in names)
                if kind == "window"
                else ("tuer" in names and "fenster" not in names)
            )
        return info.role == kind
    if kind == "outlet":
        return item.domain == "switch" and (
            item.kind == "outlet" or not item.kind and "steckdose" in words(item.name)
        )
    if kind == "switch":
        return item.domain == "switch"
    return equipment.function(item, grant) == equipment.NATIVE[kind]


def _current(item, grant, state, now, contact):
    """None means no reliable evidence. A missing contact never means closed."""
    if (
        not state
        or state.state not in {"on", "off"}
        or not -60 <= now - state.last_reported.timestamp() <= grant.fresh_minutes * 60
    ):
        return None
    if contact:
        info = metadata.description(item, grant, state)
        if info.conflict or info.form != "current" or info.role not in policy.CONTACTS:
            return None
    return state.state == "on"


def _aggregate(item, state):
    return (
        item.platform in {"template", "group"}
        or "entity_id" in state.attributes
        or selection.GROUP.search(words(item.name + " " + item.entity_id))
    )


async def single_contact(rt, actor, msg, item):
    """Check the freshly resolved contact independently of any earlier answer."""
    require(rt, actor, item)
    grant = policy.effective(rt, item)
    _, _, site, _ = metadata.tags(item, metadata.known_rooms(rt.hass), grant)
    if item.platform == "remote_homeassistant" or (site and not metadata.HOME.search(site)):
        raise Rejected("no_source")
    state = rt.hass.states.get(item.entity_id)
    value = _current(item, grant, state, time(), True)
    if value is None:
        raise Rejected("status_unknown")
    if _aggregate(item, state):
        return msg.reply("status_group_on" if value else "status_group_off")
    label = msg.say("binary_open" if value else "binary_closed")
    return Reply(msg.say("value", name=item.name, value=label, unit="").strip(), completed_read="read")


async def answer(rt, actor, msg, q):
    if rt.closed or rt.catalog.over_limit:
        raise Rejected("index_limit")
    known = metadata.known_rooms(rt.hass)
    partial = False
    seen = 0
    hits = []
    exceptions = []
    groups = []
    now = time()
    async for item in search_items(rt.catalog.items.values()):
        if item.domain not in {"binary_sensor", "light", "switch", "fan"}:
            continue
        grant = policy.effective(rt, item)
        if not match(item, grant, q):
            continue
        area, _, site, _ = metadata.tags(item, known, grant)
        if site and not metadata.HOME.search(site) or q.room and area != q.room:
            continue
        if not permitted(rt, actor, item, 1):
            # Never enumerate denied devices, nor read their states.
            partial = True
            continue
        require(rt, actor, item)
        state = rt.hass.states.get(item.entity_id)
        value = _current(item, grant, state, now, q.kind in CONTACT)
        if value is None:
            partial = True
            continue
        if _aggregate(item, state):
            groups.append(value)
            continue
        seen += 1
        if value == q.wanted:
            hits.append(item.name)
        elif q.universal and len(exceptions) < 12:
            exceptions.append(item.name)
    trace_data.record(result_count=len(hits))
    if not seen and not groups:
        return msg.reply("status_unknown")
    if q.universal and seen:
        if exceptions:
            opposite = msg.say(
                ("binary_closed" if q.wanted else "binary_open")
                if q.kind in CONTACT
                else ("status_off" if q.wanted else "status_on")
            )
            return msg.reply("status_counterexample", names=", ".join(exceptions), state=opposite)
        if partial or groups:
            return msg.reply("status_incomplete")
        matching = msg.say(
            ("binary_open" if q.wanted else "binary_closed")
            if q.kind in CONTACT
            else ("status_on" if q.wanted else "status_off")
        )
        return msg.reply("status_all", count=seen, state=matching)
    if groups and not hits:
        if q.kind in CONTACT and any(groups) and q.wanted:
            key = "group_window_open" if q.kind == "window" else "group_door_open"
            return msg.reply(key)
        if not seen or q.wanted in groups:
            key = (
                "status_group_mixed"
                if len(set(groups)) > 1
                else "status_group_on"
                if groups[0]
                else "status_group_off"
            )
            return msg.reply(key)
    if not hits and (partial or groups):
        return msg.reply("contact_unknown" if q.kind in CONTACT else "status_unknown")
    label = msg.say(
        ("binary_open" if q.wanted else "binary_closed")
        if q.kind in CONTACT
        else ("status_on" if q.wanted else "status_off")
    )
    if not hits:
        # Reply with what was actually observed, never "everything off" on a partial set.
        if seen == 1:
            opposite = msg.say(
                ("binary_closed" if q.wanted else "binary_open")
                if q.kind in CONTACT
                else ("status_off" if q.wanted else "status_on")
            )
            return msg.reply("status_single_inverse", state=opposite)
        return msg.reply("status_none", total=seen, state=label)
    # A helper with no verifiable member list cannot establish full coverage.
    uncertain = partial or bool(groups)
    names = ", ".join(hits[:12])
    if len(hits) > 12:
        names += " " + msg.say("more_sources", count=len(hits) - 12)
    key = "status_some" if uncertain else "status_count"
    if len(hits) == 1:
        key = "status_some_one" if uncertain else "status_one"
    # A configured sliding contact belongs to the window survey. Do
    # not describe every open window as an unspecified powered device.
    if q.kind == "window":
        key = "window_" + key
    lead = msg.say(key, count=len(hits), state=label)
    if q.count:
        return Reply(lead + (" " + msg.say("status_partial") if uncertain else ""))
    if uncertain:
        return Reply(lead + " " + names + ". " + msg.say("status_partial"))
    return Reply(lead + " " + names + ".")
