"""Resolve personal devices from authenticated Companion registrations and registry identities."""

import re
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


def registrations(rt, uid):
    entries = rt.hass.config_entries.async_entries("mobile_app")
    owners = {}
    registry = er.async_get(rt.hass)
    for person in rt.hass.states.async_all("person"):
        account = person.attributes.get("user_id")
        if not account:
            continue
        for eid in person.attributes.get("device_trackers") or ():
            tracker = registry.async_get(eid)
            if tracker and tracker.device_id:
                owners.setdefault(tracker.device_id, set()).add(account)
    devices = dr.async_get(rt.hass)
    result = []
    for entry in entries:
        data = entry.data
        if (
            entry.disabled_by
            or not entry.entry_id
            or not data.get("webhook_id")
            or data.get("user_id") != uid
        ):
            continue
        if sum(e.data.get("webhook_id") == data["webhook_id"] for e in entries) != 1:
            continue
        for device in dr.async_entries_for_config_entry(devices, entry.entry_id):
            evidence = owners.get(device.id, set())
            other = any(
                e.entry_id in device.config_entries and e.entry_id != entry.entry_id for e in entries
            )
            if device.disabled_by or evidence - {uid} or other:
                continue
            fingerprint = sha256(
                (entry.entry_id + "\0" + device.id + "\0" + data["webhook_id"]).encode()
            ).hexdigest()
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
            pref = rt.journal.data["prefs"].get(uid, {}).get("devices", {}).get(device.id, {})
            if pref.get("identity") != fingerprint:
                pref = {}
            result.append(
                {
                    "device": device.id,
                    "entry": entry,
                    "identity": fingerprint,
                    "name": device.name_by_user or device.name or entry.title,
                    "kind": pref.get("kind") or kind,
                    "primary": bool(pref.get("primary")),
                    "notify": bool(pref.get("notify")),
                    "person": uid in evidence,
                }
            )
    return result


def owns(rt, uid, item, devices=None):
    row = er.async_get(rt.hass).async_get(item.entity_id)
    return bool(
        row
        and row.device_id
        and any(
            d["device"] == row.device_id and d["entry"].entry_id == row.config_entry_id
            for d in (registrations(rt, uid) if devices is None else devices)
        )
    )


def cards(rt, actor):
    from .access import permitted

    out = []
    registry = er.async_get(rt.hass)
    for d in registrations(rt, actor.key):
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
        rows = registrations(rt, actor.key)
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
        devices[key] = dict(values)
        await rt.journal.save(prefs={**prefs, actor.key: {**own, "owner": actor.key, "devices": devices}})


async def answer(rt, actor, msg, sess, text, items, pending=None):
    from .access import require

    if not (actor.owner or actor.personal) or not rt.settings.get("everyday"):
        return None
    own = re.search(r"\b(?:mein\w*|my)\b", text)
    battery = re.search(
        r"\b(?:wie voll|wie viel akku|akkustand|akkuladung|how full|battery level|how much battery)\b", text
    )
    charging = re.search(r"\b(?:laedt|laden|charging|am ladegeraet)\b", text)
    follow = re.match(r"(?:und|and) (?:mein\w*|my) ", text)
    prior = sess.recall("personal_device")
    choosing = (
        pending
        and pending.get("type") == "personal_device"
        and monotonic() < pending["expires"]
        and text in pending["names"]
    )
    if not (choosing or (own and (battery or charging or follow and prior)) or charging and prior):
        return None
    devices = registrations(rt, actor.key)
    if not devices:
        return None
    term = re.search(r"\b(handy|smartphone|mobiltelefon|phone|tablet|ipad)\b", text)
    named = [
        d
        for d in devices
        if words(d["name"]) and re.search(r"(?<!\w)" + re.escape(words(d["name"])) + r"(?!\w)", text)
    ]
    if choosing:
        matches = [d for d in named if d["identity"] in pending["choices"]]
    elif named:
        matches = named
    elif term:
        kind = "tablet" if term[1] in {"tablet", "ipad"} else "phone"
        matches = [d for d in devices if d["kind"] == kind]
        matches = [d for d in matches if d["primary"]] or matches
    elif charging and prior:
        matches = [d for d in devices if d["identity"] == prior[0]]
    else:
        return None
    if not matches:
        raise Rejected("device_binding")
    if len(matches) != 1:
        sess.pending = {
            "type": "personal_device",
            "names": [words(d["name"]) for d in matches[:8]],
            "choices": [d["identity"] for d in matches[:8]],
            "role": "charging" if charging else "battery",
            "expires": monotonic() + 60,
        }
        return msg.reply("choose_personal", names=", ".join(d["name"] for d in matches[:8]), ask=True)
    d = matches[0]
    wanted = (
        pending["role"]
        if choosing
        else "charging"
        if charging
        else prior[1]
        if follow and prior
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
    available = [
        i
        for i in possible
        if (state := rt.hass.states.get(i.entity_id)) and state.state not in {"unavailable", "unknown"}
    ]
    if len(available) != 1:
        raise Rejected("ambiguous_source" if available else "unavailable")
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
