"""Shared automatic rules. Derived grants never become bulk or saved exceptions."""

import asyncio
import re
from collections import ChainMap
from dataclasses import replace

from homeassistant.components.homeassistant.const import DATA_EXPOSED_ENTITIES
from homeassistant.helpers import entity_registry as er

from . import people
from .catalog import sensitive_name
from .equipment import default_control
from .model import Grant, words

UNTRUSTED = {
    "group",
    "template",
    "switch_as_x",
    "homeassistant",
    "universal",
    "automation",
    "script",
    "rest",
    "command_line",
}


def denied(settings, uid):
    return uid in settings.get("blocked_users", ()) or settings.get("profiles", {}).get(uid, {}).get(
        "revoked", False
    )


def blocked(settings, user):
    return bool(
        user
        and (
            user.id in settings.get("blocked_users", ())
            or any(g.id in settings.get("blocked_groups", ()) for g in getattr(user, "groups", ()))
        )
    )


def general(settings, uid):
    return bool(
        settings.get("everyday") and uid and uid != settings.get("guest_user") and not denied(settings, uid)
    )


def family(item):
    return (
        item.domain in {"media_player", "remote"}
        and item.kind in {"tv", "speaker", "receiver"}
        and not sensitive_name(
            words(" ".join((item.name, item.entity_id, item.device, *item.aliases, *item.labels)))
        )
    )


def eligible(item, wide=False, personal_devices=False, registry_row=None):
    if item.selection_only:
        return None
    if personal_devices and people.role(item, registry_row) and not item.excluded:
        return Grant(item.identity, 1)
    if item.excluded or item.restricted or item.platform in UNTRUSTED:
        return None
    if item.platform == "mobile_app" and (
        item.domain != "sensor" or item.kind != "battery" or item.unit != "%" or not item.exposed
    ):
        return None
    if not item.exposed and not (wide and item.domain in {"sensor", "binary_sensor"}):
        return None
    rule = default_control(item)
    if item.domain == "media_player" and not family(item):
        return None
    if not item.bulk and item.domain not in {"media_player", "fan", "switch", "light"}:
        return None
    return Grant(item.identity, 2 if rule else 1, purpose=rule)


def inherited(saved, auto, adopt):
    if (
        adopt
        and saved
        and auto
        and saved.level == 1
        and not saved.block_bulk
        and saved.rule in {"", "allow", "inherit"}
        and saved.identity == auto.identity
        and auto.level == 2
    ):
        return replace(saved, level=2, purpose=auto.purpose)
    return saved or auto


def effective(rt, item):
    saved = rt.db.grants.get(item.entity_id)
    auto = getattr(rt, "automatic", {}).get(item.entity_id)
    return inherited(saved, auto, getattr(rt, "settings", {}).get("adopt_existing"))


def all_grants(rt):
    return ChainMap(rt.db.grants, rt.automatic) if getattr(rt, "automatic", None) else rt.db.grants


def active(settings):
    return settings.get("everyday") or settings.get("household_read") is True


# The status of a contact may have "Tür" in its name. That does not make
# locks, door actuators or arbitrary templates safe. Do not change Item.bulk,
# the registry fingerprint or the control rules to accommodate a read.
CONTACTS = {"window", "opening", "door"}
ORDINARY_BINARY = CONTACTS | {
    "light",
    "moisture",
    "power",
    "plug",
    "running",
    "heat",
    "cold",
    "battery",
    "battery_charging",
}
PRIVATE = re.compile(
    r"passcode|secret|geheim|apikey|api key|credential|pin code|zugang|schluessel|"
    r"standort|location|position|ssid|bssid|ip address|ip adresse|bluetooth|mac address|"
    r"latitude|longitude|ortung|tracker|handy|smartphone|tablet|person|schlafstatus|"
    r"bewegung|motion|occupancy|belegung|alarm|einbruch|sabotage|tamper|kamera|camera|"
    r"diagnos|konfiguration|configuration|webhook|authent|notification|nachricht"
)
UNSAFE_STATUS = (UNTRUSTED - {"group", "template"}) | {
    "mobile_app",
    "browser_mod",
    "fully_kiosk",
    "fully_kiosk_browser",
    "mqtt_room",
    "proximity",
    "person",
    "device_tracker",
    "restful",
    "scrape",
    "systemmonitor",
}


def household_reason(item, row):
    """Only allow typed household values and binary device status. Never inspect a secret state."""
    if not row or item.excluded or row.disabled_by:
        return "disabled"
    if row.hidden_by:
        return "hidden"
    if row.entity_category:
        return "category"
    if item.domain not in {"sensor", "binary_sensor", "light", "switch", "fan", "input_boolean"}:
        return "unsupported"
    if item.platform in UNSAFE_STATUS:
        return "platform"
    if item.selection_only:
        return "manual"
    text = words(" ".join((item.entity_id, item.name, item.device, *item.aliases, *item.labels)))
    if PRIVATE.search(text):
        return "private"
    if item.restricted:
        if item.domain != "binary_sensor" or item.kind not in CONTACTS:
            return "private"
        if sensitive_name(re.sub(r"tuer|door", " ", text)):
            return "private"
    if item.domain == "sensor" and not item.bulk:
        return "manual"
    if item.domain == "binary_sensor" and item.kind not in ORDINARY_BINARY:
        return "manual"
    return ""


def derive(settings, item, row, has_saved):
    """Identical policy for preview, complete catalog and registry deltas."""
    if not row:
        return None
    cutoff = settings.get("legacy_before", 0)
    if settings.get("everyday") and (has_saved or not cutoff or row.created_at.timestamp() > cutoff):
        prior = eligible(item, settings.get("wide_read"), settings.get("adopt_existing"), row)
        if prior:
            return prior
    if settings.get("household_read") is True and not household_reason(item, row):
        # Ephemeral only. Saved decisions including an explicit zero always win.
        return Grant(item.identity, 1, rule="inherit")
    return None


def _derived(rt, registry, key, item):
    return derive(rt.settings, item, registry.async_get(key), key in rt.db.grants)


async def prepare_catalog(rt, items):
    """Build privately. Nothing becomes visible before the last validation."""
    if not active(rt.settings):
        return {}
    registry = er.async_get(rt.hass)
    grants = rt.db.grants
    revision = rt.rights_revision
    result = {}
    for index, (key, item) in enumerate(items.items()):
        if index and index % 64 == 0:
            await asyncio.sleep(0)
            if rt.closed or grants is not rt.db.grants or revision != rt.rights_revision:
                return None
        if grant := _derived(rt, registry, key, item):
            result[key] = grant
    return result


def rebuild(rt, changed=None):
    if changed is not None and active(rt.settings):
        registry = er.async_get(rt.hass)
        patch = rt.automatic.copy()
        for key in changed:
            patch.pop(key, None)
            item = rt.catalog.items.get(key)
            if item and (grant := _derived(rt, registry, key, item)):
                patch[key] = grant
        rt.automatic = patch
        return
    rt.automatic = {}
    if not active(rt.settings):
        return
    registry = er.async_get(rt.hass)
    rt.automatic = {
        key: g for key, item in rt.catalog.items.items() if (g := _derived(rt, registry, key, item))
    }


def allows(rt, actor, item, level, g):
    s = getattr(rt, "settings", {})
    if denied(s, actor.key) or any(
        getattr(u, "id", None) in s.get("blocked_users", ())
        or any(group.id in s.get("blocked_groups", ()) for group in getattr(u, "groups", ()))
        for u in actor.users
    ):
        return False
    if item.device_id and item.device_id in s.get("blocked_devices", ()):
        return False
    if item.entity_id in s.get("blocked_entities", ()) or item.domain in s.get("blocked_domains", ()):
        return False
    if level == 2 and (item.domain in s.get("no_control", ()) or actor.key in s.get("read_only", ())):
        return False
    if item.platform == "mobile_app" and s.get("everyday") and s.get("adopt_existing"):
        if (
            actor.shared
            or not (actor.owner or actor.personal)
            or not people.owns(rt, actor.key, item, user=actor.users[0])
        ):
            return False
        if people.role(item, er.async_get(rt.hass).async_get(item.entity_id)):
            return level == 1 and g.level >= 1
    if (
        item.platform == "mobile_app"
        and s.get("everyday")
        and (
            item.entity_id not in rt.db.grants
            or actor.personal
            and actor.key not in s.get("profile_readers", ())
        )
    ):
        reg = er.async_get(rt.hass).async_get(item.entity_id)
        if (
            actor.shared
            or not reg
            or not any(e.entry_id == reg.config_entry_id for e in companion(rt, actor.key))
        ):
            return False
    saved = rt.db.grants.get(item.entity_id)
    if saved and level <= saved.level:
        if actor.personal and actor.key not in s.get("profile_readers", ()):
            # A previously private exception is not inherited by a new account.
            auto = rt.automatic.get(item.entity_id)
            if not auto or auto.level < level or auto.identity != item.identity:
                return False
        else:
            return True
    if g.rule == "inherit" and not saved and s.get("household_read") is True:
        # This opt-in belongs to the owner. It must not activate guest profiles
        # or inherit the independent control opt-in.
        return bool(
            level == 1
            and actor.owner
            and not actor.shared
            and not household_reason(item, er.async_get(rt.hass).async_get(item.entity_id))
        )
    if not s.get("everyday") or actor.shared or item.excluded or g.identity != item.identity:
        return False
    exposure = rt.hass.data.get(DATA_EXPOSED_ENTITIES)
    return bool(
        s.get("wide_read")
        and item.platform != "mobile_app"
        and item.domain in {"sensor", "binary_sensor"}
        or exposure
        and exposure.async_get_should_expose("conversation", item.entity_id)
    )


def companion(rt, uid):
    """Match the registered webhook user. Never infer ownership from a client ID."""
    entries = rt.hass.config_entries.async_entries("mobile_app")
    return [
        e
        for e in entries
        if e.data.get("user_id") == uid and not e.disabled_by and e.data.get("webhook_id")
    ]


def own_notify(rt, uid):
    from .notification import resolve

    return resolve(rt, uid).service or None


def personal_power(rt, uid, items, kind):
    ids = {e.entry_id for e in companion(rt, uid)}
    out = []
    registry = er.async_get(rt.hass)
    for i in items:
        if i.platform != "mobile_app" or i.kind != "battery" or i.unit != "%" or i.domain != "sensor":
            continue
        row = registry.async_get(i.entity_id)
        if not row or row.config_entry_id not in ids:
            continue
        reg = rt.hass.config_entries.async_get_entry(row.config_entry_id)
        model = words(str(reg.data.get("model", "")) + " " + str(reg.data.get("device_type", "")))
        if (
            kind == "tablets"
            and ("tablet" in model or "ipad" in model or "tab " in model)
            or kind == "phones"
            and "phone" in model
            and "tablet" not in model
            and "tab " not in model
        ):
            out.append(i)
    return out


def setup_info():
    from homeassistant.helpers.http import current_request

    req = current_request.get()
    u = req.get("hass_user") if req is not None else None
    return u.name if u and u.is_active and u.is_admin and not u.system_generated else ""
