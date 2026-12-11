"""Explicit personal preferences. No grant or household data is created here."""

from .bindings import retain
from .model import Rejected
from .policy import general


def personal(settings, uid):
    return settings.get("profiles", {}).get(uid, {})


def member(settings, uid):
    return uid != settings.get("guest_user") and (
        general(settings, uid)
        or uid in settings.get("profile_readers", ())
        or personal(settings, uid).get("jobs_only") is True
    )


def preferences(settings, actor):
    if not actor.personal:
        return settings
    pref = personal(settings, actor.key)
    return {
        **settings,
        "profile_name": pref.get("profile_name", ""),
        "honorific": pref.get("honorific", settings["honorific"] if settings.get("everyday") else ""),
        "formal": pref.get("formal", settings["formal"]),
    }


def enabled(settings, uid, kind):
    return member(settings, uid) and personal(settings, uid).get(kind, general(settings, uid)) is True


def owner_enabled(settings, kind):
    return (settings.get("jobs") or general(settings, settings.get("owner"))) and settings.get(
        "owner_" + kind, True
    )


def pins(rt, selection, previous):
    if len(selection) > 8:
        raise Rejected("invalid_binding")
    old = {ref["entity"]: ref for ref in previous}
    return [retain(rt, eid, "sensor", old.get(eid)) for eid in dict.fromkeys(selection)]


def update_profile(rt, draft, account, data):
    profiles = dict(draft["profiles"])
    readers, controllers = set(draft["profile_readers"]), set(draft["profile_controllers"])
    if account == draft.get("guest_user") or data["control"] and not data["read"]:
        raise Rejected("profiles_invalid")
    for group, allowed in ((readers, data["read"]), (controllers, data["control"])):
        if allowed and data["enabled"]:
            group.add(account)
        else:
            group.discard(account)
    old = profiles.get(account, {})
    if not data["enabled"]:
        profiles[account] = {"revoked": True}
    else:
        pref = {
            k: data[k]
            for k in ("profile_name", "honorific", "formal", "timer", "reminder", "private_notify")
        }
        for kind in ("timer", "reminder"):
            if not data[kind] and (old.get(kind) or old.get(kind + "_revoked")):
                pref[kind + "_revoked"] = True
        pref["jobs_only"] = not data["read"]
        for key in ("phones", "tablets"):
            pref[key] = pins(rt, data[key], old.get(key, ()))
        profiles[account] = pref
    if len(readers | {uid for uid, p in profiles.items() if p.get("jobs_only")}) > 16:
        raise Rejected("profiles_invalid")
    return {
        **draft,
        "profiles": profiles,
        "profile_readers": sorted(readers),
        "profile_controllers": sorted(controllers),
    }
