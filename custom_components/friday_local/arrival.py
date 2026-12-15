"""Resolve a personal history to actual GPS sources. A person state is never a second fix."""

from hashlib import sha256
from time import time

from . import people, presence_sources
from .access import permitted
from .model import Rejected


def binding(rt, actor, *, companion_only=False):
    """Use only the membership metadata to check identity and conflicting assignments."""
    if actor.shared or not (actor.owner or actor.personal):
        raise Rejected("denied")
    persons = rt.hass.states.async_all("person")
    own = [p for p in persons if p.attributes.get("user_id") == actor.key]
    if not own:
        raise Rejected("arrival_person")
    if len(own) != 1:
        raise Rejected("arrival_conflict")
    profile = own[0]
    person = rt.catalog.live(profile.entity_id)
    if (
        not person
        or person.platform != "person"
        or person.entity_id not in rt.db.grants
        or not permitted(rt, actor, person, 1, fresh=True)
    ):
        raise Rejected("arrival_person_rights")
    if not presence_sources.current(profile):
        raise Rejected("arrival_stale")
    assigned = profile.attributes.get("device_trackers")
    if not isinstance(assigned, (tuple, list, set)) or not assigned:
        raise Rejected("arrival_unlinked")
    if len(assigned) > 32 or not all(isinstance(t, str) for t in assigned):
        raise Rejected("arrival_conflict")
    trackers = []
    reason = "arrival_tracker_rights"
    for eid in sorted(set(assigned)):
        item = rt.catalog.live(eid)
        if not item or item.domain != "device_tracker":
            reason = "arrival_unlinked"
            continue
        if eid not in rt.db.grants or not permitted(rt, actor, item, 1, fresh=True):
            continue
        if any(p is not profile and eid in (p.attributes.get("device_trackers") or ()) for p in persons):
            raise Rejected("arrival_conflict")
        if item.platform == "mobile_app":
            if not people.owns(rt, actor.key, item, user=actor.users[0]):
                raise Rejected("arrival_conflict")
        elif companion_only:
            continue
        state = rt.hass.states.get(eid)
        ttl = rt.db.grants[eid].fresh_minutes * 60
        if not presence_sources.current(state) or not 0 <= time() - state.last_reported.timestamp() <= ttl:
            reason = "arrival_stale"
            continue
        if (
            item.platform == "fritz"
            or state.attributes.get("tracking_type") == "connection"
            or state.attributes.get("source_type") in {"router", "bluetooth", "bluetooth_le"}
        ):
            reason = "arrival_evidence"
            continue
        trackers.append(item)
    if not trackers:
        raise Rejected(reason)
    if len(trackers) > 8:
        raise Rejected("too_many")
    return person, tuple(trackers)


def fingerprint(rt, person, trackers):
    """Invalidate stored summaries after tracker replacement, reassignment or revocation."""
    parts = [person.identity]
    for item in trackers:
        parts.extend((item.entity_id, item.identity, str(rt.db.grants[item.entity_id].fresh_minutes)))
    return sha256("\0".join(parts).encode()).hexdigest()


def fixes(rows, platform, ttl):
    """Require a new, contemporaneous measurement on both sides of each transition."""
    last_seen = 0
    previous = None
    prior_fix = None
    result = []
    for row in rows:
        stamp = row.last_updated.timestamp()
        attrs = row.attributes
        observation, _ = presence_sources.measurement(row, "gps", platform, stamp, ttl)
        position = presence_sources.signature(row)
        if (
            not observation
            or observation.observed <= last_seen
            or row.state not in {"home", "not_home"}
            or not (
                attrs.get("source_type") == "gps"
                or attrs.get("tracking_type") == "position"
                or "gps_timestamp" in attrs
            )
            or (row.state == "home") != (observation.direction == "present")
            or (position and position[0] == "gps" and position == prior_fix and row.state != previous)
        ):
            previous = None
            continue
        result.append((observation.observed, row.state, previous == "not_home" and row.state == "home"))
        previous, last_seen, prior_fix = row.state, observation.observed, position
    return result


def transitions(sources):
    """Never join an away fix from one tracker with a home fix from another."""
    changes = sorted(
        (stamp, index, state, edge, ttl)
        for index, (records, ttl) in enumerate(sources)
        for stamp, state, edge in records
    )
    if not changes:
        raise Rejected("arrival_evidence")
    latest = {}
    events = []
    for stamp, index, state, edge, ttl in changes:
        if any(
            other != index and last != state and expires > stamp
            for other, (last, expires) in latest.items()
        ):
            raise Rejected("arrival_conflict")
        latest[index] = state, stamp + ttl
        if edge:
            # One pair marks one proven arrival. The statistic selects one per civil day.
            events.extend(((stamp, "not_home"), (stamp, "home")))
    if not events:
        raise Rejected("arrival_no_edge")
    return events
