"""Resolve personal devices from authenticated Companion registrations and registry identities."""

import re
from dataclasses import dataclass
from hashlib import sha256
from time import monotonic

from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from .model import Rejected, words


def role(item, registry_row=None):
    if item.platform != "mobile_app" or item.excluded:
        return ""
    if item.domain == "sensor" and item.kind == "battery" and item.unit == "%":
        return "battery"
    if item.domain == "binary_sensor" and item.kind == "battery_charging":
        return "charging"
    # Companion's untranslated, stable sensor identifier, never the friendly name.
    unique = str(getattr(registry_row, "unique_id", ""))
    if item.domain == "sensor" and unique.endswith(("_battery_state", "_charger_type")):
        return "charging"
    return ""


def _proof(rt, uid, device_id, entry_id):
    """Match registry trackers to actual person memberships. Names are never credentials."""
    registry = er.async_get(rt.hass)
    proof = []
    owners = set()
    for person in rt.hass.states.async_all("person"):
        account = person.attributes.get("user_id")
        for eid in person.attributes.get("device_trackers") or ():
            tracker = registry.async_get(eid)
            if not tracker or tracker.device_id != device_id:
                continue
            owners.add(account)
            if (
                account != uid
                or tracker.disabled_by
                or tracker.config_entry_id != entry_id
                or tracker.platform != "mobile_app"
            ):
                continue
            binding = registry.async_get(person.entity_id)
            if (
                binding
                and not binding.disabled_by
                and binding.platform == "person"
                and not person.attributes.get("restored")
            ):
                proof.append(
                    (
                        person.entity_id,
                        binding.id,
                        str(binding.unique_id),
                        eid,
                        tracker.id,
                        str(tracker.unique_id),
                    )
                )
    return owners, proof


def _can_prove(rt, user, proof):
    from homeassistant.auth.permissions.const import POLICY_READ

    from .policy import blocked

    return bool(
        user
        and user.is_active
        and not user.system_generated
        and not blocked(rt.settings, user)
        and all(
            user.permissions.check_entity(eid, POLICY_READ)
            and eid not in rt.settings.get("blocked_entities", ())
            and eid.partition(".")[0] not in rt.settings.get("blocked_domains", ())
            and not (rt.db.grants.get(eid) and rt.db.grants[eid].block_bulk)
            for eid in (proof[0], proof[3])
        )
    )


def inspect_devices(rt, uid, user=None):
    """Return trusted registrations separately from non-sensitive actionable issues."""
    entries = rt.hass.config_entries.async_entries("mobile_app")
    registry = dr.async_get(rt.hass)
    prefs = rt.journal.data["prefs"].get(uid, {})
    result, issues = [], []
    seen = set()
    for entry in entries:
        data = entry.data
        account = data.get("user_id")
        devices = dr.async_entries_for_config_entry(registry, entry.entry_id) if entry.entry_id else []
        if not devices and account == uid:
            issues.append({"reason": "device_missing"})
        for device in devices:
            evidence, proof = _proof(rt, uid, device.id, entry.entry_id)
            if account != uid and uid not in evidence:
                continue
            if device.id in seen:
                continue
            seen.add(device.id)
            webhook = data.get("webhook_id")
            if evidence - {uid} or account and account != uid:
                issues.append({"reason": "owner_conflict"})
                continue
            if (
                device.disabled_by
                or entry.disabled_by
                or device.id in rt.settings.get("blocked_devices", ())
            ):
                issues.append({"reason": "device_disabled"})
                continue
            if (
                not webhook
                or sum(e.data.get("webhook_id") == webhook for e in entries) != 1
                or len(devices) != 1
                or sum(e.entry_id in device.config_entries for e in entries) != 1
            ):
                issues.append({"reason": "registration_unclear"})
                continue
            fingerprint = sha256((entry.entry_id + "\0" + device.id + "\0" + webhook).encode()).hexdigest()
            if not account:
                if len(proof) != 1 or not _can_prove(rt, user, proof[0]):
                    issues.append({"reason": "missing_account"})
                    continue
                fingerprint = sha256("\0".join((uid, fingerprint, *proof[0])).encode()).hexdigest()
                link = prefs.get("links", {}).get(device.id, {})
                if link.get("identity") != fingerprint or not link.get("approved"):
                    waiting = link.get("identity") == fingerprint
                    issues.append(
                        {
                            "reason": "awaiting_admin" if waiting else "confirm_owner",
                            "device": device.id,
                            "identity": fingerprint,
                            "name": device.name_by_user or device.name or entry.title,
                        }
                    )
                    continue
            declared = words(str(data.get("device_type") or data.get("form_factor") or ""))
            model = words(str(device.model or data.get("model") or ""))
            kind = ""
            for value in (declared, model):
                if re.search(r"\b(?:tablet|ipad|tab)\b", value):
                    kind = "tablet"
                    break
                if re.search(r"\b(?:phone|smartphone|iphone)\b", value):
                    kind = "phone"
                    break
            name = device.name_by_user or device.name or entry.title
            hint = words(name)
            suggested = (
                "phone"
                if re.search(r"\b(?:handy|phone|smartphone)\b", hint)
                else "tablet"
                if re.search(r"\b(?:tablet|tab)\b", hint)
                else ""
            )
            pref = prefs.get("devices", {}).get(device.id, {})
            if pref.get("identity") != fingerprint:
                pref = {}
            result.append(
                {
                    "device": device.id,
                    "entry": entry,
                    "identity": fingerprint,
                    "name": name,
                    "kind": pref.get("kind") or kind,
                    "suggested": suggested,
                    "manual": not account,
                    "primary": bool(pref.get("primary")),
                    "notify": bool(account and pref.get("notify")),
                    "person": uid in evidence,
                }
            )
    return result, issues


def registrations(rt, uid, user=None):
    return inspect_devices(rt, uid, user)[0]


async def bind(rt, actor, key, values, revision):
    """A missing Companion account needs the user's consent and administrator confirmation."""
    from .access import check_actor
    from .console import version

    if not rt.settings.get("everyday") or not rt.settings.get("adopt_existing") or not key or actor.shared:
        raise Rejected("denied")
    uid = values.get("account", actor.key)
    if not isinstance(uid, str) or not uid or set(values) - {"identity", "account", "remove"}:
        raise Rejected("denied")
    user = await rt.hass.auth.async_get_user(uid)
    async with rt.journal.lock:
        await check_actor(rt, actor)
        admin = actor.users[0].is_admin
        if not user or not user.is_active or uid != actor.key and not admin:
            raise Rejected("denied")
        if revision != version(rt):
            raise Rejected("conflict")
        prefs = rt.journal.data["prefs"]
        own = prefs.get(uid, {})
        links = dict(own.get("links", {}))
        current = links.get(key, {})
        if values.get("remove") is True:
            if not current or current.get("identity") != values.get("identity"):
                raise Rejected("targets_changed")
            del links[key]
        else:
            issues = inspect_devices(rt, uid, user)[1]
            row = next(
                (
                    x
                    for x in issues
                    if x.get("device") == key and x.get("identity") == values.get("identity")
                ),
                None,
            )
            if not row or (uid != actor.key and row["reason"] != "awaiting_admin"):
                raise Rejected("denied")
            if len(links) >= 32 and key not in links:
                raise Rejected("capacity")
            links[key] = {"identity": row["identity"], "approved": admin}
        devices = dict(own.get("devices", {}))
        devices.pop(key, None)
        await rt.journal.save(
            prefs={**prefs, uid: {**own, "owner": uid, "links": links, "devices": devices}}
        )
        for k, session in rt.dialogs.sessions.items():
            if k[0] == uid:
                session.reset()


async def approvals(rt, users):
    """Show admins only requests initiated by their authenticated owners."""
    rows = []
    for user in users:
        if not rt.journal.data["prefs"].get(user.id, {}).get("links"):
            continue
        for issue in inspect_devices(rt, user.id, user)[1]:
            if issue["reason"] == "awaiting_admin":
                rows.append({**issue, "account": user.id})
    return rows


def owns(rt, uid, item, devices=None, user=None):
    row = er.async_get(rt.hass).async_get(item.entity_id)
    return bool(
        row
        and row.device_id
        and any(
            d["device"] == row.device_id and d["entry"].entry_id == row.config_entry_id
            for d in (registrations(rt, uid, user) if devices is None else devices)
        )
    )


def cards(rt, actor):
    from .access import permitted

    out = []
    registry = er.async_get(rt.hass)
    for d in registrations(rt, actor.key, actor.users[0]):
        fields = {}
        for row in er.async_entries_for_device(registry, d["device"]):
            item = rt.catalog.live(row.entity_id)
            if item and (kind := role(item, row)) and permitted(rt, actor, item, 1):
                fields.setdefault(kind, []).append(item.name)
        out.append({**{k: v for k, v in d.items() if k != "entry"}, "roles": fields})
    return out


async def choose(rt, actor, key, values, revision):
    from .console import version

    if (
        values.keys() != {"identity", "kind", "primary", "notify"}
        or values["kind"] not in {"phone", "tablet", ""}
        or any(type(values[k]) is not bool for k in ("primary", "notify"))
    ):
        raise Rejected("denied")
    async with rt.journal.lock:
        if version(rt) != revision:
            raise Rejected("conflict")
        rows = registrations(rt, actor.key, actor.users[0])
        if not any(d["device"] == key and d["identity"] == values["identity"] for d in rows):
            raise Rejected("targets_changed")
        prefs = rt.journal.data["prefs"]
        own = prefs.get(actor.key, {})
        devices = {}
        for d in rows:
            if d["device"] == key:
                continue
            prev = own.get("devices", {}).get(d["device"], {})
            if prev.get("identity") == d["identity"]:
                devices[d["device"]] = {
                    **prev,
                    "primary": bool(
                        prev.get("primary") and not (values["primary"] and values["kind"] == d["kind"])
                    ),
                    "notify": bool(prev.get("notify") and not values["notify"]),
                }
        if values["notify"] and any(d["manual"] and d["device"] == key for d in rows):
            raise Rejected("denied")
        devices[key] = dict(values)
        await rt.journal.save(prefs={**prefs, actor.key: {**own, "owner": actor.key, "devices": devices}})


HANDSET = re.compile(
    r"\b(?:handy|smartphone|mobiltelefon|telefon|cellphone|phone|mobile|tablet|ipad|iphone)s?\b"
)
OWNER = re.compile(r"\b(?:mein(?:e|en|em|er|es)?|my)\b")
CAPACITY = re.compile(
    r"\b(?:voll|full|fully charged|charged|wieviel|akku\w*|batterie\w*|battery|ladestand|ladezustand|ladelevel|power level|charge|prozent|percent(?:age)?|restladung|remaining)\b"
)
POWERED = re.compile(
    r"\b(?:laedt|laden|(?:auf)?geladen|aufladen|auflaedt|angeschlossen|charging|am ladegeraet|eingesteckt|plugged in|am strom|am kabel|connected to power)\b"
)
PRIVATE_STATUS = re.compile(
    r"\b(?:dnd|nicht stoeren|do not disturb|ortung|standort|location|tracker|gps|schlaf\w*|sleep|entsperrt|locked|gesperrt)\b"
)


@dataclass(frozen=True, slots=True)
class MobileQuery:
    text: str
    kind: str
    own: bool
    metric: str
    follow: bool

    @classmethod
    def parse(cls, text):
        # Only normalize device-class and metric tokens. Never alter IDs or numbers.
        text = re.sub(r"\bv+o+l+\b", "voll", text)
        text = re.sub(r"\btab+l+e+t+s?\b", "tablet", text)
        text = re.sub(r"\b(?:handys|handies|handyy+)\b", "handy", text)
        text = re.sub(r"\b(?:mobil|smart|mobile|cell) (?:phone|telefon)\b", "phone", text)
        kinds = {
            "tablet" if m[0].startswith(("tablet", "ipad")) else "phone" for m in HANDSET.finditer(text)
        }
        metric = "charging" if POWERED.search(text) else "battery" if CAPACITY.search(text) else ""
        if len(kinds) > 1 and metric:
            raise Rejected("one_mobile")
        return cls(
            text,
            next(iter(kinds), ""),
            bool(OWNER.search(text)),
            metric,
            bool(re.match(r"^(?:und|and|was ist mit|what about|wie sieht es mit)\b", text)),
        )

    def local_only(self):
        return bool(
            self.kind
            and (self.metric or self.own or self.foreign() or PRIVATE_STATUS.search(self.text))
            or self.metric
            and self.foreign()
            and re.search(r"\b(?:akku\w*|batterie\w*|battery|charging)\b", self.text)
        )

    def foreign(self):
        # Never use results from the preceding device for a newly named person.
        return bool(
            re.search(
                r"\b(?:dein\w*|ihr\w*|his|her|their|your|our|unser\w*|fremd\w*)\b"
                r"|\b(?:von|of|for)\s+(?!(?:mein\w*|my|the|der|dem|den|das)\b)\w+"
                r"|\b\w+ s (?:mobile |cell )?(?:phone|tablet|smartphone|battery)\b",
                self.text,
            )
        )


async def answer(rt, actor, msg, sess, text, items, pending=None):
    from . import equipment
    from .access import require

    query = MobileQuery.parse(text)
    text = query.text
    prior = sess.recall("personal_device", 120)
    choosing = bool(
        pending
        and pending.get("type") in {"personal_device", "battery_source"}
        and monotonic() < pending["expires"]
        and equipment.fragment(text)
    )
    follow = bool(query.follow and prior)
    charging = query.metric == "charging"
    term = query.kind
    # Bare pronouns are allowed only while a previous authenticated device is in scope.
    pronoun = bool(
        prior
        and not term
        and query.metric
        and re.search(r"\b(?:es|er|sie|das|it|that|this|dieses|dessen|sein|its)\b", text)
    )
    if not choosing and not (query.metric and (term or query.own or pronoun) or follow and term):
        return None
    if not (actor.owner or actor.personal) or actor.shared:
        if term or choosing or pronoun:
            raise Rejected("denied")
        return None
    if not choosing and (term or pronoun) and (query.foreign() or term and not query.own):
        raise Rejected("mobile_private")
    if not rt.settings.get("everyday"):
        if term and charging:
            raise Rejected("device_binding")
        return None
    devices, issues = inspect_devices(rt, actor.key, actor.users[0])
    if not devices:
        if not term and not choosing and not prior:
            return None
        if (
            not issues
            and not choosing
            and any(rt.settings.get("owner_" + k) for k in ("phones", "tablets"))
            and actor.owner
        ):
            return None
        raise Rejected("device_conflict" if issues else "device_binding")
    named = [
        d
        for d in devices
        if words(d["name"]) and re.search(r"(?<!\w)" + re.escape(words(d["name"])) + r"(?!\w)", text)
    ]
    if choosing:
        group = {d["identity"]: d for d in devices}
        if not all(key in group for key in pending["choices"]):
            raise Rejected("targets_changed")
        offered = [group[k] for k in pending["choices"]]
        matches = [d for d in named if d in offered]
        if pending["type"] == "battery_source":
            matches = offered
        elif text.isdecimal() and len(text) == 1 and 1 <= int(text) <= len(offered):
            matches = [offered[int(text) - 1]]
        if len(matches) != 1:
            sess.pending = pending
            return msg.reply(
                "choose_personal",
                names=", ".join(f"{n}. {d['name']}" for n, d in enumerate(offered, 1)),
                ask=True,
            )
    elif named:
        if term and any(d["kind"] and d["kind"] != term for d in named):
            raise Rejected("device_conflict")
        matches = named
    elif term:
        kind = term
        matches = [d for d in devices if d["kind"] == kind]
        matches = [d for d in matches if d["primary"]] or matches
    elif pronoun:
        matches = [d for d in devices if d["identity"] == prior[0]]
    else:
        return None
    if not matches:
        if any(not d["kind"] for d in devices):
            raise Rejected("device_type")
        raise Rejected("device_conflict" if issues else "device_binding")
    if len(matches) != 1:
        sess.pending = {
            "type": "personal_device",
            "names": [words(d["name"]) for d in matches[:8]],
            "choices": [d["identity"] for d in matches[:8]],
            "role": "charging" if charging else "battery",
            "expires": monotonic() + 120,
        }
        return msg.reply(
            "choose_personal",
            names=", ".join(f"{n}. {d['name']}" for n, d in enumerate(matches[:8], 1)),
            ask=True,
        )
    d = matches[0]
    wanted = (
        pending["role"]
        if choosing
        else "charging"
        if charging
        else prior[1]
        if follow and prior and not query.metric
        else "battery"
    )
    registry = er.async_get(rt.hass)
    possible = [
        i
        for i in items
        if i.device_id == d["device"]
        and owns(rt, actor.key, i, [d])
        and role(i, registry.async_get(i.entity_id)) == wanted
    ]
    if not possible:
        exists = any(
            (item := rt.catalog.live(row.entity_id))
            and role(item, row) == wanted
            and row.config_entry_id == d["entry"].entry_id
            for row in er.async_entries_for_device(registry, d["device"], True)
        )
        raise Rejected("personal_locked" if exists else "personal_missing")
    for item in possible:
        require(rt, actor, item)
    if choosing and pending["type"] == "battery_source":
        lookup = {(i.entity_id, i.identity): i for i in possible}
        if not all(key in lookup for key in pending["sources"]):
            raise Rejected("targets_changed")
        pool = [lookup[k] for k in pending["sources"]]
        selected = equipment.choose(pool, text)
        if not selected:
            sess.pending = pending
            return msg.reply("choose", names=equipment.source_labels(pool), ask=True)
        possible = [selected]
    available = [
        i
        for i in possible
        if (state := rt.hass.states.get(i.entity_id)) and state.state not in {"unavailable", "unknown"}
    ]
    if not available:
        raise Rejected("unavailable")
    if len(available) > 1:
        if len(available) > 8:
            raise Rejected("ambiguous_source")
        sess.pending = {
            "type": "battery_source",
            "choices": [d["identity"]],
            "role": wanted,
            "sources": [(i.entity_id, i.identity) for i in available],
            "expires": monotonic() + 120,
        }
        return msg.reply("choose", names=equipment.source_labels(available), ask=True)
    item = available[0]
    require(rt, actor, item)
    if wanted == "battery":
        from .readings import numeric

        value = numeric(rt.hass.states.get(item.entity_id).state)
        if value is None or not 0 <= value <= 100:
            raise Rejected("unavailable")
        result = msg.reply("own_battery", name=d["name"], value=msg.number(value))
    else:
        state = words(rt.hass.states.get(item.entity_id).state)
        if state in {"on", "charging", "laden", "wird geladen", "ac", "usb", "wireless"}:
            result = msg.reply("own_charging", name=d["name"])
        elif state in {"off", "not charging", "discharging", "full", "none", "entladen"}:
            result = msg.reply("own_discharging", name=d["name"])
        else:
            return msg.reply("own_charge_unknown", name=d["name"])
    sess.remember("personal_device", (d["identity"], wanted))
    return result
