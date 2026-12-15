"""Resolve personal devices from authenticated Companion registrations and registry identities."""

import re
from dataclasses import dataclass
from hashlib import sha256
from time import monotonic

from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from . import mobile_power
from .language import distance, frame_word, resolve
from .model import Rejected, words


def role(item, registry_row=None, *, include_disabled=False):
    if item.platform != "mobile_app" or item.excluded and not include_disabled:
        return ""
    if item.domain == "sensor" and item.kind == "battery" and item.unit == "%":
        return "battery"
    if item.domain == "binary_sensor" and item.kind == "battery_charging":
        return "charging"
    # Companion's untranslated, stable sensor identifier, never the friendly name.
    unique = str(getattr(registry_row, "unique_id", ""))
    if item.domain == "sensor" and unique.endswith("_battery_state"):
        return "charging"
    if item.domain == "sensor" and unique.endswith("_charger_type"):
        return "charger"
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


def inspect_devices(rt, uid, user=None, *, accounts=None):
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
                orphan = accounts is not None and any(x and x not in accounts for x in evidence)
                issues.append({"reason": "person_orphan" if orphan else "owner_conflict"})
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
                or device.config_entry_id != entry.entry_id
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
    for kind in ("phone", "tablet"):
        if sum(d["primary"] and d["kind"] == kind for d in result) > 1:
            issues.append({"reason": "primary_conflict"})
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


def sensor_rows(rt, actor, device):
    """Classify only this Companion registration. Recognition never creates a grant."""
    from .access import permitted

    registry = er.async_get(rt.hass)
    for row in er.async_entries_for_device(registry, device["device"], True):
        if (
            row.config_entry_id != device["entry"].entry_id
            or row.platform != "mobile_app"
            or row.domain not in {"sensor", "binary_sensor"}
        ):
            continue
        item = rt.catalog.live(row.entity_id)
        if not item or item.device_id != device["device"]:
            continue
        saved = rt.db.grants.get(item.entity_id)
        metric = role(item, row, include_disabled=True)
        if not metric:
            if (
                saved
                and saved.identity == item.identity
                and saved.role == "dnd"
                or str(row.unique_id).endswith(("_do_not_disturb_sensor", "_do_not_disturb", "_dnd"))
            ):
                metric = "dnd"
            elif (
                item.domain == "binary_sensor"
                and not item.kind
                and str(row.unique_id).endswith("_is_charging")
            ):
                # An untyped extra sensor needs explicit access, unlike the standard device class.
                metric = "charging"
            else:
                metric = mobile_power.field(row)
        if item.excluded:
            status = "disabled"
        elif (
            not permitted(rt, actor, item, 1)
            or not role(item, row)
            and (not saved or saved.identity != item.identity or saved.level < 1)
        ):
            status = "locked"
        else:
            status = "usable"
        yield item, metric, status


def cards(rt, actor, devices=None):
    out = []
    for d in registrations(rt, actor.key, actor.users[0]) if devices is None else devices:
        fields: dict[str, list[str]] = {}
        issues = set()
        for item, metric, status in sensor_rows(rt, actor, d):
            if status == "usable":
                fields.setdefault(metric, []).append(item.name)
            elif metric in {"charging", "charger", "battery", "dnd"}:
                issues.add(status)
        out.append(
            {
                **{k: v for k, v in d.items() if k != "entry"},
                "roles": fields,
                "sensor_issues": sorted(issues),
            }
        )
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
    r"\b(?:laedt|laden|ladestatus|ladevorgang|(?:auf)?geladen|aufladen|auflaedt|angeschlossen|charging|am ladegeraet|eingesteckt|plugged in|am strom|am kabel|connected to power)\b"
)
PRIVATE_STATUS = re.compile(
    r"\b(?:dnd|nicht stoeren|do not disturb|ortung|standort|location|koordinaten?|coordinates?|tracker|gps|schlaf\w*|sleep|entsperrt|locked|gesperrt)\b"
)


DEVICE_TERMS = {
    **dict.fromkeys(
        ("handy", "smartphone", "telefon", "phone", "cellphone", "mobiltelefon", "iphone"), "phone"
    ),
    **dict.fromkeys(("tablet", "tablett", "ipad"), "tablet"),
}
CHARGE_TERMS = dict.fromkeys(
    ("geladen", "aufgeladen", "ladevorgang", "ladekabel", "ladegeraet", "charging"), "charging"
)
LEVEL_TERMS = dict.fromkeys(
    ("voll", "full", "akku", "batterie", "battery", "ladestand", "akkustand", "akkuladezustand"), "battery"
)
ABOUT = re.compile(
    r"\b(?:ueber|erfahren|weist|weisst|informationen|infos|uebersicht|zugaenglich|einsehen|zugreifen|lesen|sensoren|abfragen|daten|details|about|know|sensors|overview|information|access|tell me)\b"
)
DND = re.compile(r"\b(?:dnd|nicht stoeren|ruhemodus|do not disturb)\b")
REF = re.compile(r"\b(?:es|er|sie|das|it|that|this|dieses|dessen|sein|its|darauf|davon)\b")
OTHER_OWNER = re.compile(
    r"\b(?:dein\w*|ihr\w*|sein(?:e|em|en|er|es|s)?|his|hers?|theirs?|yours?|ours?|unser\w*|fremd\w*)\b"
    r"|\b(?:mein(?:e|en|em|er|es)?|unser(?:e|en|em|er|es)?|eines|einer|des|der|dem|my|a|the) (?:nachbar\w*|freund\w*|partner\w*|kolleg\w*|bruder\w*|schwester\w*|mutter|vater\w*|kind\w*|sohn\w*|tochter|eltern|frau|mann\w*|mitbewohner\w*|andere\w*|neighbor\w*|neighbour\w*|friend\w*|brother\w*|sister\w*|wife|husband|roommate\w*|other person)\b"
    r"|\b(?:von|of|for)\s+(?!(?:mein\w*|mir|my|the|der|dem|den|das)\b)\w+"
    r"|\b(?!(?:phone|smartphone|tablet|mobile|iphone|ipad)\b)\w+ s (?:mobile |cell )?(?:phone|tablet|smartphone|battery)\b"
)


# The owner pronoun in "my neighbour's phone" modifies the neighbour. Only
# direct references to a personal device or its metric can identify a class.
POSSESSOR_SLOT = re.compile(
    r"\b(?:(?:von|of|for|bei) (?:mein(?:e|em|er|es|en)?|my|der|dem|den|the)|vom) (?=(.+))"
)
GENITIVE = re.compile(r"\b([a-z]{2,36}s) (?=([a-z]{1,24}(?: [a-z]{1,24})?)\b)")
NON_OWNERS = frozenset(
    "das des es was dieses welches meines eigenes neues altes anderes zweites erstes als fuers aufs ans its is has this does".split()
)
DEVICE_INVENTORY = re.compile(
    r"\b(?:welche\w*|was fuer|which|what)\b.*\b(?:werte|messwerte|daten|sensoren|values|readings|sensors|data)\b"
    r".*\b(?:kannst|koennen|darfst|verfuegbar|zugaenglich|accessible|available|can|could)\b"
)


def direct_mobile_reference(text):
    """Allow a device or metric in a possessor slot. An unknown person remains ambiguous."""
    parts = text.split()
    if not parts:
        return False
    first = parts[0]
    if first in DEVICE_TERMS or first.removesuffix("s") in DEVICE_TERMS or HANDSET.fullmatch(first):
        return True
    if len(parts) > 1 and (first + parts[1]).removesuffix("s") in DEVICE_TERMS:
        return True
    if first not in {"hand", "table", "teller", "telefonat", "hallo"} and resolve(first, DEVICE_TERMS):
        return True
    if CAPACITY.fullmatch(first) or POWERED.fullmatch(first) or DND.match(text):
        return True
    return bool(
        first in {"eigenen", "eigenem", "own", "mobile", "smart", "mobil", "cell"}
        and len(parts) > 1
        and (HANDSET.fullmatch(parts[1]) or parts[1] in DEVICE_TERMS)
    )


def other_person(text):
    if OTHER_OWNER.search(text):
        return True
    if any(m[1] not in NON_OWNERS and direct_mobile_reference(m[2]) for m in GENITIVE.finditer(text)):
        return True
    # Look ahead at every possessor, including the second half of a contrast.
    for prefix in POSSESSOR_SLOT.finditer(text):
        if not direct_mobile_reference(prefix[1]):
            return True
    return False


def companion_labels(rt):
    """Live registration and registry labels. Only vetoes, never evidence of ownership."""
    registry = dr.async_get(rt.hass)
    for entry in rt.hass.config_entries.async_entries("mobile_app"):
        labels = [entry.title, entry.data.get("device_name")]
        if entry.entry_id:
            for device in dr.async_entries_for_config_entry(registry, entry.entry_id):
                labels.extend((device.id, device.name, device.name_by_user))
        for label in labels:
            if isinstance(label, str) and label.strip() and (name := words(label)):
                yield name, entry.data.get("user_id"), entry.entry_id


def companion_mentioned(rt, text, *, exclude_owner=None, user=None):
    """A device name must not fall through to a generic source or public search."""
    haystack = " " + words(text).replace(".", " ") + " "
    for label, account, entry_id in companion_labels(rt):
        if exclude_owner is not None:
            if (
                account == exclude_owner
                or label in DEVICE_TERMS
                or label in {"mobile", "mobile app", "smart phone"}
            ):
                continue
        if " " + label.replace(".", " ") + " " in haystack:
            # Missing Companion ownership can only be resolved from the
            # approved, still provable HA person/tracker link, never a name.
            if not account and exclude_owner and user and user.id == exclude_owner:
                if any(
                    dev["manual"] and dev["entry"].entry_id == entry_id
                    for dev in registrations(rt, exclude_owner, user)
                ):
                    continue
            return True
    return False


def device_words(text):
    kinds = {"tablet" if m[0].startswith(("tablet", "ipad")) else "phone" for m in HANDSET.finditer(text)}
    if len(text) > 240 or "." in text:
        return kinds
    parts = text.split()
    if not (
        OWNER.search(text)
        or CAPACITY.search(text)
        or POWERED.search(text)
        or len(parts) <= 4
        or OTHER_OWNER.search(text)
    ):
        return kinds
    for i, word in enumerate(parts):
        if i + 1 < len(parts):
            together = (word + parts[i + 1]).removesuffix("s")
            if together in DEVICE_TERMS:
                kinds.add(DEVICE_TERMS[together])
        if not word.isalpha() or word[0] not in "thmscip" or len(word) < 3:
            continue
        if word in {
            "table",
            "teller",
            "telefonat",
            "smart",
            "mobile",
            "schatten",
            "teil",
            "halten",
            "hand",
            "hallo",
            "timers",
            "phone",
            "tablet",
            "handy",
            "smartphone",
            "iphone",
            "ipad",
            "telefon",
        }:
            continue
        if len(word) >= 4 and (kind := resolve(word, DEVICE_TERMS)):
            kinds.add(kind)
    return kinds


# A pronoun alone ("das", "es", "it") is not a link to a personal device.
# Consume the whole follow-up. Unrecognized nouns belong to the normal router.
_FOLLOW_WORDS = frozenset(
    """und auch dann jetzt gerade aktuell aktuellste aktuellsten momentan momentane momentanen
    aktuelle aktuellen neueste neuesten noch derzeit inzwischen mittlerweile nun zurzeit eben moment augenblick schon mal bitte mir mich du kannst koenntest
    wie wieviel weit viel viele hoch voll ist sind steht sieht aus hat es er sie das dieses dessen
    der die den dem ein eine einen am im an bei auf von da dort darauf davon dazu hier mit
    wird wurde haengt laeuft steckt befindet sich zeig zeige zeigen sag sage sagen nenne nennen lies lesen vor vorlesen gibt meldet welche welchen was alle denn nochmal
    akku akkustand akkuladestand akkuladezustand batterie batteriestand ladestand ladezustand
    ladelevel restladung prozent saft kapazitaet geladen aufgeladen laedt auflaedt aufladen laden ladestatus
    ladevorgang ladekabel ladegeraet angeschlossen eingesteckt kabel strom energie nicht stoeren dnd ruhemodus
    werte messwerte sensorwerte geraetestatus zustand status
    and what how full much far many is are does do can could you tell me show list read all
    the its it this that those there of for about have has again current currently at right now
    still remaining left battery level percent percentage charge charged charging connected to power
    plugged in fully values readings status latest disturb not""".split()
)
_LEVEL_QUESTION = re.compile(
    r"\b(?:wie (?:voll|weit|viel(?:e)? prozent)|wieviel(?:e)? prozent|how (?:full|far|much charge|charged|many percent))\b"
)
_VALUE_NOUN = re.compile(
    r"\b(?:werte|messwerte|sensorwerte|geraetestatus|zustand|status|values|readings)\b"
)
_POWER_NOUN = re.compile(
    r"\b(?:akku|akkustand|akkuladestand|akkuladezustand|batterie|batteriestand|ladestand|ladezustand|ladelevel|restladung|prozent|saft|voll|battery|charge|charged|percent|percentage|full)\b"
)


def _charge_word(word):
    return (
        word.startswith(("ge", "aufg", "lade", "charg"))
        and len(word) >= 6
        and resolve(word, CHARGE_TERMS, max_edits=1)
    )


def unresolved_follow(text, metric):
    """No personal sensor queries in a free-form answer, even after a typo.

    A fuzzy signal may veto a model call. It may never grant a device read.
    """
    if metric or re.search(
        r"\b(?:akku\w*|lade\w*|batter\w*|charg\w*|\w*werte|readings|connected|power)\b", text
    ):
        return True
    power = {"strom": "power", "kabel": "power", "stecker": "power", "plugged": "power"}
    return any(len(word) >= 5 and resolve(word, power, max_edits=1) for word in text.split())


# Only full continuations of a verified personal device. A repaired
# grammatical word may neither replace an owner nor select a new device.
_METRIC_WORDS = frozenset("laeuft meldet messwerte sensorwerte ladevorgang strom geladen".split())
_CHARGE_FOLLOW = re.compile(
    r"(?:und )?(?:bekommt es (?:gerade )?strom(?: wird es geladen)?|"
    r"ist es (?:gerade |zurzeit |momentan )?am strom|"
    r"laeuft (?:dort |da )?(?:gerade )?der ladevorgang|"
    r"(?:kannst|koenntest) du mir sagen ob es (?:noch |gerade )?laedt|"
    r"(?:can you |could you )?tell me if it (?:s|is) charging)"
)
_VALUES_FOLLOW = re.compile(
    r"(?:und )?(?:welchen stand haben die (?:messwerte|werte|sensorwerte)(?: gerade)?|"
    r"dazu (?:will|moechte) ich die (?:aktuellen )?(?:werte|messwerte|sensorwerte) sehen|"
    r"lies mir die (?:sensorwerte|werte|messwerte) (?:jetzt )?(?:einmal )?vor|"
    r"welche (?:werte|messwerte|sensorwerte) meldet es(?: momentan| gerade)?|"
    r"(?:sag|sage|nenne|zeig) mir dazu (?:alle )?(?:aktuellen )?(?:messwerte|werte|sensorwerte))"
)
_SAME_METRIC = re.compile(
    r"(?:was sagt (?:derselbe|der gleiche) wert bei meinem \w+|"
    r"das gleiche wuesste ich gerne? vom eigenen \w+|"
    r"wie sieht (?:das|es) (?:denn )?bei meinem \w+ aus|"
    r"(?:jetzt )?interessiert mich das auf meinem \w+|"
    r"ziehe? (?:noch )?mein \w+ zum vergleich heran|same question for my \w+)"
)


def _follow_metric(text):
    if len(text) > 120 or not text.startswith(
        (
            "und ",
            "bekommt ",
            "ist es ",
            "lae",
            "kannst du mir ",
            "koenntest du mir ",
            "can you tell ",
            "could you tell ",
            "tell me ",
            "welchen stand ",
            "dazu ",
            "lies mir ",
            "welche ",
            "sag",
            "nenne ",
            "zeig ",
        )
    ):
        return ""
    frame = " ".join(frame_word(w, _METRIC_WORDS) for w in text.split())
    if _CHARGE_FOLLOW.fullmatch(frame):
        return "charging"
    if _VALUES_FOLLOW.fullmatch(frame):
        return "values"
    return ""


# Only anaphoric questions with a bounded vocabulary can resume a private overview.
_OVERVIEW_WORDS = frozenset(
    "und was kannst koenntest weisst du mir noch alles denn sonst dazu darueber davon sagen erzaehlen berichten anzeigen lesen zeigen abfragen welche daten infos informationen sensoren hast gib bitte".split()
)
_FIELDS = {
    "charger": re.compile(
        r"\b(?:ladeart|ladetyp|ladeanschluss|welche[rsnm]? ladegeraet|womit|kabellos|induktiv)\b"
    ),
    "temperature": re.compile(r"\b(?:akkutemperatur|batterietemperatur|temperatur|warm|heiss)\b"),
    "current": re.compile(r"\b(?:stromstaerke|akkustrom|ampere|milliampere)\b"),
    "power": re.compile(r"\b(?:akkuleistung|ladeleistung|watt)\b"),
    "network": re.compile(r"\b(?:verbindungstyp|netzwerktyp|netztyp|verbindungsart)\b"),
    "wifi": re.compile(r"\b(?:wlan|wi fi)\b"),
}


def overview_reference(text):
    tokens = text.split()
    return bool(
        len(tokens) <= 14
        and {"darueber", "dazu", "davon"}.intersection(tokens)
        and {
            "sagen",
            "erzaehlen",
            "berichten",
            "anzeigen",
            "zeigen",
            "weisst",
            "informationen",
            "daten",
            "sensoren",
            "infos",
        }.intersection(tokens)
        and all(part in _OVERVIEW_WORDS for part in tokens)
    )


def _personal_follow(text, metric):
    parts = text.split()
    if metric == "overview":
        return overview_reference(text)
    if metric == "charger":
        return bool(
            {"ladeart", "ladetyp", "ladeanschluss", "womit"}.intersection(parts)
            and len(parts) <= 10
            and all(
                p in _FOLLOW_WORDS or p in {"womit", "ladeart", "ladetyp", "ladeanschluss"} for p in parts
            )
        )
    if not metric or len(parts) > 16:
        return False
    if metric == _follow_metric(text):
        return True
    # Use the same one-edit tolerance as the initial measurement parser.
    # No correction of names, owners, negation, or other unknown nouns.
    for word in parts:
        if word in _FOLLOW_WORDS:
            continue
        if metric == "charging" and _charge_word(word):
            continue
        return False
    if metric != "dnd" and ({"nicht", "not"} & set(parts)):
        return False
    if metric == "values":
        return bool(_VALUE_NOUN.search(text))
    if metric == "battery":
        return bool(_POWER_NOUN.search(text))
    return metric in {"charging", "dnd"}


@dataclass(frozen=True, slots=True)
class MobileQuery:
    text: str
    kind: str
    own: bool
    metric: str
    follow: bool
    correction: bool = False

    @classmethod
    def parse(cls, text):
        text = re.sub(r"\b(?:mobil|smart|mobile|cell) (?:phone|telefon)\b", "phone", text)
        text = re.sub(
            r"\b(handy|telefon|smartphone|tablet|mobiltelefon)(akku|akkustand|batterie|ladestand)\b",
            r"\1 \2",
            text,
        )
        kinds = device_words(text)
        # Bind only an explicit device class in this complete follow-up.
        # A typed device is still not evidence of its owner's identity.
        class_question = re.fullmatch(
            r"(?:und )?wie (?:siehts|sieht (?:es|s)|schauts|schaut (?:es|s)) "
            r"(?:denn )?mit (?:dem|meinem) ([a-z]+) aus",
            text,
        )
        if class_question and class_question[1] in DEVICE_TERMS:
            kinds.add(DEVICE_TERMS[class_question[1]])
        else:
            class_question = None
        # Exact alternatives only. The rejected class is not a second selection.
        replacement = re.fullmatch(
            r"(?:(?:korrektur|nein|ich meinte|no|i meant) )?(mein|my) (\w+) (?:statt|anstatt|instead of) (?:(?:dem|des|the|my) )?(\w+)",
            text,
        )
        if replacement and replacement[2] in DEVICE_TERMS and replacement[3] in DEVICE_TERMS:
            kinds = {DEVICE_TERMS[replacement[2]]}
        if len(kinds) > 1 and (
            OWNER.search(text) or CAPACITY.search(text) or POWERED.search(text) or OTHER_OWNER.search(text)
        ):
            raise Rejected("one_mobile")
        term = next(iter(kinds), "")
        parts = text.split()
        own = bool(
            OWNER.search(text)
            or term
            and re.search(r"\b(?:(?:vom|am|beim|auf dem|von dem) eigenen \w+|von mir)\b", text)
        )
        correction = bool(
            term
            and len(parts) <= 10
            and parts
            and (
                parts[0] in {"no", "nein", "nee", "stattdessen", "korrektur", "actually", "meinte"}
                or replacement
                or re.search(r"\b(?:war gemeint|ich meinte|i meant|meinte ich)\b", text)
                or parts[0].startswith("ne")
                and distance(parts[0], "nein") <= 1
            )
        )
        follow = bool(re.match(r"^(?:und|and|was ist mit|what about|wie sieht es mit)\b", text))
        if class_question:
            follow = True
        if term and re.search(r"\b(?:auch|dasselbe|denselben|dieselbe|the same|as well|too)\b", text):
            follow = True
        if term and own and not follow and len(text) <= 120:
            wording = " ".join(frame_word(w, frozenset({"wuesste"})) for w in parts)
            follow = bool(_SAME_METRIC.fullmatch(wording))
        metric = ""
        if DND.search(text):
            metric = "dnd"
        elif not term and overview_reference(text):
            metric = "overview"
        elif term and (extra := next((k for k, pattern in _FIELDS.items() if pattern.search(text)), "")):
            metric = extra
        elif (
            not term and _FIELDS["charger"].search(text) and ("womit" not in parts or POWERED.search(text))
        ):
            metric = "charger"
        elif _LEVEL_QUESTION.search(text) and (CAPACITY.search(text) or POWERED.search(text)):
            metric = "battery"
        elif POWERED.search(text) or (
            (term or REF.search(text) or follow or re.search(r"\b(?:dort|da)\b", text))
            and any(_charge_word(w) for w in parts)
        ):
            metric = "charging"
        elif (
            CAPACITY.search(text)
            or term
            and re.search(r"\b(?:saft|kapazitaet|restkapazitaet|akkukapazitaet)\b", text)
        ):
            metric = "battery"
        elif term and len(text) <= 180 and any(resolve(w, LEVEL_TERMS, max_edits=1) for w in parts):
            metric = "battery"
        elif (term or own) and DEVICE_INVENTORY.search(text):
            metric = "overview"
        elif _VALUE_NOUN.search(text):
            metric = "values"
        elif (
            ABOUT.search(text)
            or re.search(r"\b(?:available data|sensor data|messgroessen)\b", text)
            or any(
                resolve(w, {"sensoren": "overview", "sensors": "overview"}, max_edits=1)
                for w in parts
                if w.startswith("se") and len(w) >= 5
            )
        ) and (term or own):
            metric = "overview"
        if not term and not metric:
            metric = _follow_metric(text)
        if (
            term
            and own
            and not metric
            and any(
                w.startswith("rest") and frame_word(w, frozenset({"restkapazitaet"})) == "restkapazitaet"
                for w in parts
            )
        ):
            metric = "battery"
        return cls(text, term, own, metric, follow, correction)

    def type_answer(self, raw, lang):
        """Complete an explicit question about the user's own device class.

        A type alone requests the category list. A value requires its own
        literal field, in the same reply. Consume the entire fragment.
        """
        text = self.text
        if not self.kind or self.foreign() or len(raw) > 120:
            return None
        if re.fullmatch(r"(?:(?:mein|my|das|the) )?[\w-]+", text):
            return MobileQuery(text, self.kind, True, "overview", False)
        if lang != "de" or not re.fullmatch(r"[a-zäöüß ,]+[.!?]?", raw.strip(), re.I):
            return None
        parts = text.split()
        positions = [i for i, word in enumerate(parts) if word in DEVICE_TERMS]
        if len(positions) != 1 or DEVICE_TERMS[parts[positions[0]]] != self.kind:
            return None
        parts[positions[0]] = "@"
        phrase = " ".join(parts)
        target = r"(?:(?:das|mein|vom|beim|am|(?:von|bei) (?:dem|meinem)) )?@"
        if re.fullmatch(r"(?:ich mein(?:e|te)? )?" + target + r"(?: waere gut)?", phrase):
            return MobileQuery(text, self.kind, True, "overview", False)
        # A request for just one field must never expand to all values.
        field = r"(?:(?:die|den|der|das) )?(?:(?:aktuelle[nr]?|jetzige[nr]?) )?([a-z]+)"
        match = re.fullmatch(target + " " + field + "|" + field + " " + target, phrase)
        if not match:
            return None
        word = match[1] or match[2]
        if word in {"werte", "messwerte"}:
            metric = "values"
        elif word in {"ladezustand", "ladestatus", "ladevorgang"}:
            metric = "charging"
        elif word in {"akku", "akkustand", "akkuladestand", "batteriestand", "ladestand"}:
            metric = "battery"
        else:
            return None
        return MobileQuery(text, self.kind, True, metric, False)

    def neutral_battery(self):
        """Recognize only a generic device class, never names, IDs or a possessor."""
        if self.metric not in {"battery", "charging"} or not self.kind or len(self.text) > 140:
            return False
        # Accept a complete, unnamed, singular measurement on the private text channel.
        # Unknown modifiers, additional targets and verbs must never be dropped.
        parts = [w for w in self.text.split() if w not in {"bitte", "gerade", "aktuell", "jetzt", "noch"}]
        kinds = [w for w in parts if resolve(w, DEVICE_TERMS, max_edits=1) == self.kind]
        if len(kinds) == 1 and len(parts) <= 10:
            pattern = " ".join("geraet" if w == kinds[0] else w for w in parts)
            target = r"(?:das )?geraet"
            if self.metric == "charging":
                return bool(
                    re.fullmatch(
                        r"(?:laedt " + target + r"(?: auf)?|wird " + target + r" (?:auf)?geladen)", pattern
                    )
                )
            if re.fullmatch(
                r"(?:wie (?:voll|weit) ist "
                + target
                + r"(?: (?:auf)?geladen)?|wie ?viel(?:e)? (?:akku|prozent) hat "
                + target
                + r")",
                pattern,
            ):
                return True
        if self.metric != "battery":
            return False
        # The device and battery noun can swap positions. Consume every word
        # so a third party, a second device or a second metric cannot be lost.
        metric = r"(?:akku|akkustand|ladestand|batterie|batteriestand)"
        match = re.fullmatch(
            r"wie (?:ist|steht|sieht|schaut|siehts|schauts) (?:es |s )?(?:jetzt |gerade )?"
            r"(?:(?:mit |um )?(?:(?:der|die|dem|den) )?(?:aktuelle[rn]? )?(" + metric + r") )?"
            r"(?:am|beim|vom|auf dem) ([a-z]{4,16})"
            r"(?: mit (?:(?:dem|der) )?(" + metric + r"))?(?: aus)?",
            self.text,
        )
        return bool(
            match
            and bool(match[1]) != bool(match[3])
            and resolve(match[2], DEVICE_TERMS, max_edits=1) == self.kind
        )

    def continues(self, sess):
        return bool(
            sess.recall("personal_device", 120)
            and (
                self.kind
                and (self.follow or self.correction or len(self.text.split()) == 1)
                or not self.kind
                and _personal_follow(self.text, self.metric)
            )
        )

    def local_only(self):
        return bool(
            self.kind
            and (self.metric or self.own or self.foreign() or PRIVATE_STATUS.search(self.text))
            or self.metric in {"battery", "charging", "dnd"}
            and self.foreign()
            and re.search(r"\b(?:akku\w*|batterie\w*|battery|charging|dnd)\b", self.text)
        )

    def foreign(self):
        return other_person(self.text)


def _named(d, text):
    return any(
        label and re.search(r"(?<!\w)" + re.escape(label) + r"(?!\w)", text)
        for label in (words(d["name"]), d["device"])
    )


def _label(msg, item, metric):
    return item.name if metric == "other" else msg.say("mobile_" + metric)


def display(rt, msg, item, metric):
    """Render a permitted value without interpreting arbitrary sensor text as speech."""
    from .readings import numeric

    state = rt.hass.states.get(item.entity_id)
    if not state or state.state in {"unknown", "unavailable"}:
        return msg.say("mobile_unavailable")
    value = words(state.state)
    if state.attributes.get("restored"):
        return msg.say("mobile_unavailable")
    if metric == "network":
        code = {
            "wi fi": "wifi",
            "wifi": "wifi",
            "cellular": "cellular",
            "mobile": "cellular",
            "none": "off",
            "disconnected": "off",
        }.get(value)
        return msg.say("network_" + code) if code else msg.say("mobile_unavailable")
    if metric == "wifi":
        if value in {"on", "enabled", "true", "off", "disabled", "false"}:
            return msg.say("mobile_yes" if value in {"on", "enabled", "true"} else "mobile_no")
        return msg.say("mobile_unavailable")
    if metric in {"charging", "charger"}:
        code = mobile_power.observe(rt, item, metric)
        return (
            msg.say(("plug_" if metric == "charger" else "mobile_") + code)
            if code
            else msg.say("mobile_unavailable")
        )
    elif metric == "dnd":
        mode = {
            "off": "off",
            "on": "on",
            "priority only": "priority",
            "alarms only": "alarms",
            "total silence": "silence",
            "none": "silence",
        }.get(value)
        if mode:
            return msg.say("mobile_dnd_" + mode)
    elif metric == "other" and item.domain == "binary_sensor" and value in {"on", "off"}:
        return msg.say("mobile_" + ("yes" if value == "on" else "no"))
    elif (v := numeric(state.state)) is not None and (metric != "battery" or 0 <= v <= 100):
        return (msg.number(v) + " " + item.unit[:24]).strip()
    return msg.say("mobile_unavailable")


def _overview(rt, actor, msg, d, rows, wanted):
    from .access import require

    usable = [(i, r) for i, r, state in rows if state == "usable"]
    if not usable:
        _unavailable(rows)
    labels = []
    power = [(i, m) for i, m in usable if m in {"charging", "charger"}]
    for item, _ in power:
        require(rt, actor, item)
    status, plug = mobile_power.combine(rt, power)
    for item, metric in usable:
        require(rt, actor, item)
        label = _label(msg, item, metric)
        if wanted == "values":
            if metric == "charging":
                value = msg.say("mobile_" + status)
            elif metric == "charger":
                value = msg.say("plug_" + plug) if plug else msg.say("mobile_unavailable")
            else:
                value = display(rt, msg, item, metric)
            label += " – " + value
        if label not in labels:
            labels.append(label)
        if len(labels) >= 16:
            break
    text = ", ".join(labels)
    if len(usable) > 16:
        text += ". " + msg.say("mobile_limit")
    return msg.reply(
        "mobile_overview" if wanted == "overview" else "mobile_values", name=d["name"], fields=text
    )


def _unavailable(rows):
    if any(state == "locked" for _, _, state in rows):
        raise Rejected("personal_locked")
    if any(state == "disabled" for _, _, state in rows):
        raise Rejected("personal_disabled")
    raise Rejected("personal_missing")


def _sensor_named(item, text, device):
    for name in (item.name, item.entity_id, *item.aliases):
        label = words(name).removeprefix(words(device["name"]) + " ")
        if len(label) > 2 and re.search(r"(?<!\w)" + re.escape(label) + r"(?!\w)", text):
            return True
    return False


async def answer(rt, actor, msg, sess, text, items, pending=None, *, query=None):
    """Use one registration and one set of sensor permissions for all personal answers."""
    from . import equipment, trace_data
    from .access import check_actor, require

    query = query or MobileQuery.parse(text)
    prior = sess.recall("personal_device", 120)
    choosing = bool(
        pending
        and pending.get("type") in {"personal_device", "battery_source"}
        and monotonic() < pending["expires"]
        and equipment.fragment(text)
    )
    continuation = query.continues(sess)
    term = query.kind
    if not choosing and not (
        continuation
        or term
        and (query.metric or query.own)
        or query.own
        and query.metric in {"battery", "charging", "dnd", "overview", "values"}
    ):
        return None
    if not (actor.owner or actor.personal) or actor.shared:
        if term or choosing or continuation:
            raise Rejected("denied")
        return None
    if query.foreign():
        raise Rejected("mobile_private")
    neutral = term and not (query.own or continuation or choosing)
    if neutral and not (
        actor.channel == "assist:text" and rt.settings.get("everyday") and query.neutral_battery()
    ):
        raise Rejected("mobile_private")
    if not rt.settings.get("everyday"):
        if term and query.metric == "charging":
            raise Rejected("device_binding")
        return None
    await check_actor(rt, actor)
    devices, issues = inspect_devices(rt, actor.key, actor.users[0])
    if neutral:
        # No legacy mapping, label-based selection or ambiguous account fallback.
        if (
            not devices
            or issues
            or any(_named(d, text) for d in devices if words(d["name"]) not in DEVICE_TERMS)
        ):
            raise Rejected("mobile_private")
    if not devices:
        if not term and not choosing and not continuation:
            return None
        if (
            not issues
            and not choosing
            and actor.owner
            and any(rt.settings.get("owner_" + k) for k in ("phones", "tablets"))
        ):
            return None
        raise Rejected("device_conflict" if issues else "device_binding")
    named = [] if neutral else [d for d in devices if _named(d, text)]
    if re.search(r"\b[a-f0-9]{32}\b", text) and not any(d["device"] in text.split() for d in named):
        raise Rejected("device_binding")
    wanted = pending["role"] if choosing else query.metric or (prior[1] if continuation else "")
    if choosing:
        group = {d["identity"]: d for d in devices}
        if not all(key in group for key in pending["choices"]):
            raise Rejected("targets_changed")
        offered = [group[k] for k in pending["choices"]]
        if pending["type"] == "battery_source":
            matches = offered
        else:
            label = re.sub(r"^(?:der|die|das|den|mein|my|the) ", "", text)
            index = equipment.choice_number(text)
            labels = equipment.choice_labels(text) if index is not None else {text, label}
            matches = [d for d in offered if words(d["name"]) in labels or d["device"] == text]
            if index is not None:
                if index > len(offered) or any(d is not offered[index - 1] for d in matches):
                    matches = []
                else:
                    matches = [offered[index - 1]]
            elif not matches and label in DEVICE_TERMS:
                matches = [d for d in offered if d["kind"] == DEVICE_TERMS[label]]
        if len(matches) != 1:
            sess.pending = pending
            return msg.reply(
                "choose_personal",
                names=", ".join(f"{n}. {d['name']}" for n, d in enumerate(offered, 1)),
                ask=True,
            )
    elif named:
        if term and any(not d["kind"] for d in named):
            raise Rejected("device_type")
        if term and any(d["kind"] and d["kind"] != term for d in named):
            raise Rejected("device_conflict")
        matches = named
    elif term:
        matches = [d for d in devices if d["kind"] == term]
        matches = [d for d in matches if d["primary"]] or matches
    elif continuation:
        matches = [d for d in devices if d["identity"] == prior[0]]
    else:
        return None
    if not matches:
        if any(not d["kind"] for d in devices):
            raise Rejected("device_type")
        raise Rejected("device_conflict" if issues else "device_binding")
    if not wanted and re.fullmatch(r"(?:(?:und|and) )?(?:mein\w*|my) \w+", text):
        wanted = "overview"
    trace_data.record(
        operation="read_device",
        source_type="companion",
        measurement_role=wanted or "other",
        device_candidates=len(matches),
    )
    if len(matches) != 1:
        if len(matches) > 8:
            raise Rejected("too_many")
        sess.pending = {
            "type": "personal_device",
            "choices": [d["identity"] for d in matches],
            "names": [words(d["name"]) for d in matches],
            "role": wanted,
            "sensor_query": text[:240] if not wanted else "",
            "expires": monotonic() + 120,
        }
        return msg.reply(
            "choose_personal",
            names=", ".join(f"{n}. {d['name']}" for n, d in enumerate(matches, 1)),
            ask=True,
        )
    d = matches[0]
    rows = list(sensor_rows(rt, actor, d))
    if wanted in {"overview", "values"}:
        result = _overview(rt, actor, msg, d, rows, wanted)
    elif wanted in {"charging", "charger"}:
        relevant = [
            row for row in rows if row[1] == "charger" or wanted == "charging" and row[1] == "charging"
        ]
        sources = [(i, m) for i, m, state in relevant if state == "usable"]
        trace_data.record(source_candidates=len(relevant), usable_sources=len(sources))
        if not sources:
            _unavailable(relevant)
        for item, _ in sources:
            require(rt, actor, item)
        status, plug = mobile_power.combine(rt, sources)
        if (
            not plug
            and status == "unknown"
            and not any(
                (state := rt.hass.states.get(i.entity_id))
                and state.state not in {"unavailable", "unknown", ""}
                and not state.attributes.get("restored")
                for i, _ in sources
            )
        ):
            raise Rejected("unavailable")
        result = mobile_power.response(msg, d["name"], status, plug, connector_only=wanted == "charger")
    else:
        if not wanted:
            target = pending.get("sensor_query", text) if choosing else text
            wanted = "other"
            rows = [row for row in rows if _sensor_named(row[0], target, d)]
        relevant = [row for row in rows if row[1] == wanted]
        possible = [i for i, _, state in relevant if state == "usable"]
        trace_data.record(source_candidates=len(relevant), usable_sources=len(possible))
        if not possible:
            _unavailable(relevant)
        for item in possible:
            require(rt, actor, item)
        if choosing and pending["type"] == "battery_source":
            lookup = {(i.entity_id, i.identity): i for i in possible}
            if not all(k in lookup for k in pending["sources"]):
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
        value = display(rt, msg, item, wanted)
        if value == msg.say("mobile_unavailable"):
            raise Rejected("unavailable")
        elif wanted == "battery":
            result = msg.reply("own_battery", name=d["name"], value=value.removesuffix(" %"))
        else:
            result = msg.reply(
                "mobile_reading", name=d["name"], label=_label(msg, item, wanted), value=value
            )
    sess.kind = "mobile"
    sess.remember("personal_device", (d["identity"], wanted))
    return result
