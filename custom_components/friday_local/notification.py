"""Resolve a private Companion destination without disclosing competing registrations."""

import hashlib
import re
from dataclasses import dataclass

from homeassistant.util import slugify

from . import people


@dataclass(frozen=True, slots=True)
class Phone:
    service: str = ""
    identity: str = ""
    reason: str = ""


def service(entry):
    key = slugify(entry.data.get("device_name") or "")
    return "mobile_app_" + key if key else ""


def resolve(rt, uid, target="", *, automatic=True):
    """The selected service nickname alone is not a lasting device identity."""
    if not target and not automatic:
        return Phone(reason="no_destination")
    if target and not re.fullmatch(r"mobile_app_[a-z0-9_]+", target):
        return Phone(reason="notify_missing")
    entries = rt.hass.config_entries.async_entries("mobile_app")
    strict = automatic and rt.settings.get("adopt_existing")
    identity = ""
    if strict:
        devices, issues = people.inspect_devices(rt, uid)
        devices = [d for d in devices if not d["manual"]]
        if target:
            selected = [d for d in devices if service(d["entry"]) == target]
        else:
            selected = (
                [d for d in devices if d["notify"]]
                or [d for d in devices if d["kind"] == "phone" and d["primary"]]
                or devices
            )
        if not selected:
            return Phone(reason="verify_account" if target or issues else "no_destination")
        if len(selected) != 1:
            return Phone(reason="choose_target")
        identity = selected[0]["identity"]
        target = service(selected[0]["entry"])
    elif not target:
        allowed = [
            e
            for e in entries
            if e.data.get("user_id") == uid and not e.disabled_by and e.data.get("webhook_id")
        ]
        if len(allowed) != 1:
            return Phone(reason="choose_target" if allowed else "no_destination")
        target = service(allowed[0])
    if not target:
        return Phone(reason="notify_missing")
    matches = [e for e in entries if service(e) == target]
    if len(matches) > 1:
        return Phone(reason="duplicate_target")
    if matches:
        entry = matches[0]
        webhook = entry.data.get("webhook_id")
        if entry.disabled_by or entry.data.get("user_id") != uid or not webhook:
            return Phone(reason="verify_account")
        identity = identity or hashlib.sha256(f"{uid}\0{entry.entry_id}\0{webhook}".encode()).hexdigest()
    elif strict:
        return Phone(reason="verify_account")
    else:
        # A manually pinned legacy service may exist without a Companion entry.
        # It must never silently turn into an automatically selected registration.
        identity = hashlib.sha256(f"legacy\0{uid}\0{target}".encode()).hexdigest()
    if not rt.hass.services.has_service("notify", target):
        return Phone(reason="notify_missing")
    return Phone(target, identity)
