"""Persist explicit registry identities for device, location and startup choices."""

from homeassistant.helpers import entity_registry as er

from .model import Rejected


def pin(rt, eid, domain, *, device=False):
    item = rt.catalog.live(eid)
    row = er.async_get(rt.hass).async_get(eid)
    if not item or item.excluded or item.domain != domain or not row or device and not row.device_id:
        raise Rejected("invalid_binding")
    return {"entity": eid, "identity": item.identity, "device": row.device_id or ""}


def bound(rt, ref, domain):
    if not ref:
        return None
    try:
        if pin(rt, ref["entity"], domain) == ref:
            return rt.catalog.live(ref["entity"])
    except Rejected, KeyError:
        pass
    return None


def retain(rt, eid, domain, old, *, device=False):
    """Keep the original identity when a different option in the same form is edited."""
    if not eid:
        return {}
    ref = pin(rt, eid, domain, device=device)
    if old and eid == old.get("entity") and ref != old:
        raise Rejected("invalid_binding")
    return ref


def wake_grant(settings, satellite):
    """Describe the exact authority a registered voice device may exercise."""
    return {
        "satellite": satellite,
        "guest": settings["guest_user"],
        "script": settings["wake_script"],
        "base": settings["wake_base"],
    }


def current_wake_grants(settings):
    """Remove obsolete grants when another options page changes the guest, device or provider."""
    if (
        not settings["cold"]
        or not settings["wake_script"]
        or settings["local_url"] != settings["wake_base"]
    ):
        return {}
    refs = satellites(settings)
    return {
        eid: grant
        for eid, grant in settings["wake_grants"].items()
        if eid in refs and grant == wake_grant(settings, refs[eid])
    }


def device_options(rt, data):
    d = rt.settings
    primary = d.get("satellite")
    ids = list(dict.fromkeys(data["extra_satellites"]))
    if len(ids) > 7 or primary in ids or ids and (not primary or not d["guest_user"]):
        raise Rejected("invalid_binding")
    refs = {
        eid: retain(rt, eid, "assist_satellite", d["extra_satellite_pins"].get(eid), device=True)
        for eid in ids
    }
    devices = {ref["device"]: eid for eid, ref in refs.items()}
    if len(devices) != len(refs) or d.get("satellite_device_id") in devices:
        raise Rejected("invalid_binding")
    players = {}
    for eid in data["extra_players"]:
        ref = pin(rt, eid, "media_player", device=True)
        sid = devices.get(ref["device"])
        if not sid or sid in players:
            raise Rejected("invalid_binding")
        players[sid] = retain(rt, eid, "media_player", d["extra_player_pins"].get(sid), device=True)
    if data["room_timers"] and (not refs or not d["shared_timers"]):
        raise Rejected("invalid_binding")
    if data["voice_followup"] and (not primary or not d["guest_user"]):
        raise Rejected("invalid_binding")
    tts = retain(rt, data["source_tts"], "tts", d["quiet_tts"])
    if tts and rt.catalog.live(tts["entity"]).platform != "wyoming":
        raise Rejected("invalid_binding")
    script = retain(rt, data["start_script"], "script", d["wake_script"])
    if script and (not d["local_url"] or not d["cold"]):
        raise Rejected("wake_requires_local")
    if script and script == d["wake_script"] and d["wake_base"] != d["local_url"]:
        raise Rejected("wake_rebind")
    stop = retain(
        rt, data.get("stop_script", d["stop_script"].get("entity", "")), "script", d["stop_script"]
    )
    idle = data.get("stop_idle_minutes", d["stop_idle_minutes"])
    if stop and (not script or not d["cold"] or stop == script or not 1 <= idle <= 1440):
        raise Rejected("stop_requires_start")
    if stop and stop == d["stop_script"] and d["stop_base"] != d["local_url"]:
        raise Rejected("wake_rebind")
    options = {
        "stop_script": stop,
        "stop_base": d["local_url"] if stop else "",
        "stop_idle_minutes": idle,
        "quiet_tts": tts,
        "reply_gain": data["reply_gain"],
        "wake_script": script,
        "wake_base": d["local_url"] if script else "",
        "extra_satellite_pins": refs,
        "extra_player_pins": players,
        **{k: data[k] for k in ("room_timers", "voice_followup", "followup_seconds", "handoff")},
    }
    settings = {**d, **options}
    registered = satellites(settings)
    grants = {}
    for eid in set(data.get("wake_devices", ())):
        ref = registered.get(eid)
        previous = d["wake_grants"].get(eid)
        if previous and (not ref or not script or previous != wake_grant(settings, ref)):
            continue
        if not ref or not script or not d["guest_user"] or not bound(rt, ref, "assist_satellite"):
            raise Rejected("wake_device_binding")
        grants[eid] = wake_grant(settings, ref)
    return {**options, "wake_grants": grants}


def weather_options(rt, data):
    d = rt.settings
    zones = dict(d["weather_locations"])
    zid = data["zone"]
    old = zones.get(zid, {})
    if not data["source_weather"]:
        zones.pop(zid, None)
    else:
        z = {} if zid == "zone.home" else retain(rt, zid, "zone", old.get("zone"))
        zones[zid] = {
            "zone": z,
            "weather": retain(rt, data["source_weather"], "weather", old.get("weather")),
        }
    if len(zones) > 16:
        raise Rejected("invalid_binding")
    return {
        "weather_locations": zones,
        "location_tracker": retain(rt, data["gps_tracker"], "device_tracker", d["location_tracker"]),
    }


def satellites(settings):
    refs = dict(settings.get("extra_satellite_pins", {}))
    if eid := settings.get("satellite"):
        refs[eid] = {
            "entity": eid,
            "identity": settings.get("satellite_identity", ""),
            "device": settings.get("satellite_device_id", ""),
        }
    return refs
