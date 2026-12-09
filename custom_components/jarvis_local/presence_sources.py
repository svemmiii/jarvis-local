"""Tracker observation semantics for supported HA sources. No network or recorder I/O."""

import math
from dataclasses import dataclass
from datetime import datetime


def timestamp(raw):
    try:
        if isinstance(raw, (int, float)) and not isinstance(raw, bool):
            return float(raw) if math.isfinite(raw) and 0 < raw < 253402300800 else None
        dt = datetime.fromisoformat(str(raw))
        return dt.timestamp() if dt.tzinfo else None
    except ValueError, OSError, OverflowError:
        return None


def current(state):
    return (
        state is not None
        and state.state not in {"unknown", "unavailable", ""}
        and not state.attributes.get("restored")
    )


def belongs_to_profile(state, tracker, user_id):
    """Check that the tracker is still assigned to the authorized HA person."""
    attrs = state.attributes
    assigned = attrs.get("device_trackers")
    return (
        attrs.get("user_id") in (None, user_id)
        and isinstance(assigned, (tuple, list, set))
        and tracker in assigned
    )


def direction(state):
    """Recognize legacy home/away and the current in_zones attribute."""
    if not current(state):
        return None
    zones = state.attributes.get("in_zones")
    if isinstance(zones, (list, tuple, set)) and "zone.home" in zones:
        return "present"
    if state.state in {"home", "on"}:
        return "present"
    if state.state in {"not_home", "off"} or isinstance(zones, (list, tuple, set)) and zones:
        return "away"
    if state.attributes.get("source_type") == "gps" or state.attributes.get("tracking_type") == "position":
        return "away"
    return None


def signature(state):
    """State signature that changes with a location observation, not battery or HA time."""
    if not current(state):
        return None
    attrs = state.attributes
    lat, lon = attrs.get("latitude"), attrs.get("longitude")
    valid = (
        type(lat) in {int, float} and type(lon) in {int, float} and -90 <= lat <= 90 and -180 <= lon <= 180
    )
    zones = attrs.get("in_zones")
    if valid:
        # A reconfiguration of HA's zone around the same GPS fix is not a new phone fix.
        return ("gps", lat, lon)
    if isinstance(zones, (tuple, list, set)) and all(isinstance(z, str) for z in zones):
        return ("zones", tuple(sorted(zones)), state.state)
    return ("location", state.state)


@dataclass(frozen=True, slots=True)
class Evidence:
    kind: str
    direction: str
    observed: float

    @property
    def strong(self):
        return self.kind == "gps"


def measurement(state, role, platform, now, ttl, motion=None, scan=None):
    """Return one bounded piece of evidence and the next eligibility/expiry deadline."""
    where = direction(state)
    if not where:
        return None, None
    attrs = state.attributes
    if role == "gps":
        if (
            platform == "fritz"
            or attrs.get("tracking_type") == "connection"
            or attrs.get("source_type") in {"router", "bluetooth", "bluetooth_le"}
        ):
            return None, None
        stamp = timestamp(attrs.get("gps_timestamp"))
        if stamp is None:
            stamp = timestamp(attrs.get("observation_time"))
        if stamp is not None and 0 <= now - stamp < ttl:
            return Evidence("gps", where, stamp), stamp + ttl
        if stamp is not None:
            return None, None
        if platform == "mobile_app" and motion is not None:
            stamp, reported = motion
            if reported == where and 0 <= now - stamp < ttl:
                return Evidence("companion", where, stamp), stamp + ttl
        return None, None
    if platform == "mobile_app" or attrs.get("tracking_type") == "position":
        return None, None
    if platform == "fritz":
        if where == "present":
            stamp = timestamp(attrs.get("last_time_reachable"))
            if stamp is not None and 0 <= now - stamp < ttl:
                return Evidence("router", where, stamp), stamp + ttl
        elif scan is not None:
            since, stamp = scan
            if 0 <= now - stamp < ttl and since <= stamp and stamp - since >= 900:
                return Evidence("router", where, stamp), stamp + ttl
        return None, None
    stamp = timestamp(attrs.get("observation_time"))
    if stamp is None or not 0 <= now - stamp < ttl:
        return None, None
    if where == "away":
        since = timestamp(attrs.get("disconnected_since"))
        if since is None or since > stamp:
            return None, None
        if stamp - since < 900:
            return None, stamp + ttl
    return Evidence("router", where, stamp), stamp + ttl
