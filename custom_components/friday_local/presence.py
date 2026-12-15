"""Event-driven presence and quiet assessment for one explicitly configured profile."""

from datetime import datetime, timedelta
from hashlib import sha256
from time import time

from homeassistant.core import Context, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.util.dt import get_default_time_zone

from . import people
from .access import Actor, permitted
from .model import Rejected
from .presence_sources import belongs_to_profile, current, direction, measurement, signature


def assess(evidence, manual, now):
    if manual.get("until", 0) > now and manual.get("state") in {"present", "away"}:
        return manual["state"], "manual"
    if not evidence:
        return "unknown", "no_evidence"
    for strong in (True, False):
        group = [(k, v) for k, v in evidence if (k == "gps") == strong]
        directions = {v for _, v in group}
        if len(directions) > 1:
            return "unknown", "conflict"
        if directions:
            return (directions.pop() if strong else "probably_" + directions.pop()), group[0][0]
    return "unknown", "no_evidence"


def quiet_window(start, end, local):
    if not start or not end or start == end:
        return False
    clock = local.strftime("%H:%M")
    return start <= clock < end if start < end else clock >= start or clock < end


class Presence:
    def __init__(self, rt):
        self.rt = rt
        self.unsub = self.deadline = self.owner = None
        self.ids = ()
        self.state, self.reason, self.rest = "unknown", "no_evidence", "unknown"
        self.last = None
        self.roots = ()
        self.delegates = {}
        self.motion = {}
        self.negative = {}
        self.fritz_unsubs = {}
        self.history = {}
        self.writer = self.write_timer = None
        self.started = self.window = False

    async def start(self):
        uid = self.rt.entry.data["owner"]
        user = await self.rt.hass.auth.async_get_user(uid)
        self.owner = Actor(uid, (user,) if user else (), True, False, Context(user_id=uid), "local")
        self.history = dict(self.rt.db.presence_log)
        self.started = True
        self.bind()

    def readable(self, key):
        item = self.rt.catalog.items.get(key)
        if not item or not permitted(self.rt, self.owner, item, 1, fresh=True):
            return None
        if item.domain == "device_tracker":
            # A manually assigned standalone tracker can remain in use. Conflicting
            # person memberships and reassigned phone registrations always veto it.
            if any(
                p.attributes.get("user_id") not in (None, self.owner.key)
                and isinstance(ids := p.attributes.get("device_trackers"), (tuple, list, set))
                and key in ids
                for p in self.rt.hass.states.async_all("person")
            ):
                return None
            if (
                item.platform == "mobile_app"
                and item.device_id
                and not people.owns(self.rt, self.owner.key, item, user=self.owner.users[0])
            ):
                return None
        return item

    def guidance(self):
        """Owner-only configuration hints. Never disclose a denied label or grant access here."""
        rt = self.rt
        if not rt.settings.get("presence_enabled"):
            return "disabled", ()
        if self.reason == "conflict":
            return "conflict", ()
        if self.state != "unknown":
            return "configured", ()
        if any(
            rt.db.grants[k].role in {"gps", "router"}
            and (item := self.readable(k))
            and item.domain == "device_tracker"
            for k in self.roots
            if k in rt.db.grants
        ):
            return "stale", ()
        own = [
            p for p in rt.hass.states.async_all("person") if p.attributes.get("user_id") == self.owner.key
        ]
        if not own:
            return "person", ()
        if len(own) != 1:
            return "conflict", ()
        profile = own[0]
        person = self.readable(profile.entity_id)
        if not person or person.platform != "person" or person.entity_id not in rt.db.grants:
            return "person_access", ()
        if not current(profile):
            return "stale", ()
        tracker_id = profile.attributes.get("source")
        if not (
            isinstance(tracker_id, str)
            and tracker_id.startswith("device_tracker.")
            and belongs_to_profile(profile, tracker_id, self.owner.key)
        ):
            return "tracker", ()
        if tracker_id not in rt.db.grants or not (tracker := self.readable(tracker_id)):
            return "tracker_access", ()
        if not current(rt.hass.states.get(tracker_id)):
            return "stale", ()
        if rt.db.grants[person.entity_id].role not in {"gps", "router"}:
            return "role", (person.entity_id, tracker.entity_id)
        return "stale", ()

    @callback
    def bind(self, from_observation=False):
        rt = self.rt
        if self.owner is None or rt.closed:
            return
        roots = []
        delegated = {}
        ids = set()
        for key in rt.db.presence_keys if rt.settings.get("presence_enabled") else ():
            grant = rt.db.grants.get(key)
            if (
                not grant
                or grant.role not in {"gps", "router", "sleep", "dnd"}
                or not (item := self.readable(key))
            ):
                continue
            roots.append(key)
            ids.add(key)
            if item.domain == "person" and current(person := rt.hass.states.get(key)):
                source = person.attributes.get("source")
                if (
                    isinstance(source, str)
                    and source.startswith("device_tracker.")
                    and belongs_to_profile(person, source, self.owner.key)
                    and self.readable(source)
                ):
                    ids.add(source)
                    delegated[key] = source
        self.roots, self.delegates = tuple(roots), delegated
        watched = tuple(sorted(ids))
        if self.ids != watched:
            if self.unsub:
                self.unsub()
            self.ids = watched
            self.unsub = (
                async_track_state_change_event(rt.hass, list(watched), self.on_state) if watched else None
            )
        self.motion = {
            k: v
            for k, v in self.motion.items()
            if k in ids and (source := self.readable(k)) and source.identity == v[0]
        }
        self.negative = {
            k: v
            for k, v in self.negative.items()
            if k in ids and (source := self.readable(k)) and source.identity == v[0]
        }
        self.bind_fritz()
        self.update(True if from_observation else None)

    def bind_fritz(self):
        # The integration signals an actual completed host scan. We never request a scan.
        wanted = {}
        registry = er.async_get(self.rt.hass)
        for key in self.ids:
            item = self.rt.catalog.items.get(key)
            if not item or item.platform != "fritz" or item.domain != "device_tracker":
                continue
            reg = registry.async_get(key)
            entry = (
                self.rt.hass.config_entries.async_get_entry(reg.config_entry_id)
                if reg and reg.config_entry_id
                else None
            )
            coord = getattr(entry, "runtime_data", None)
            signal = getattr(coord, "signal_device_update", None)
            if entry and entry.domain == "fritz" and isinstance(signal, str):
                wanted.setdefault(signal, []).append(
                    (key, item.identity, entry.entry_id, str(reg.unique_id))
                )
        for sig, (keys, unsub) in list(self.fritz_unsubs.items()):
            if tuple(wanted.get(sig, ())) != keys:
                unsub()
                del self.fritz_unsubs[sig]
        for sig, source_keys in wanted.items():
            if sig not in self.fritz_unsubs:
                pairs = tuple(source_keys)

                @callback
                def scanned(pairs=pairs):
                    self.fritz_scan(pairs)

                self.fritz_unsubs[sig] = pairs, async_dispatcher_connect(self.rt.hass, sig, scanned)

    @callback
    def fritz_scan(self, pairs):
        now = time()
        for key, ident, entry_id, unique_id in pairs:
            if not (item := self.readable(key)) or item.identity != ident:
                self.negative.pop(key, None)
                continue
            state = self.rt.hass.states.get(key)
            entry = self.rt.hass.config_entries.async_get_entry(entry_id)
            coord = getattr(entry, "runtime_data", None)
            devices = getattr(coord, "devices", {})
            device = devices.get(unique_id.removesuffix("_tracker"))
            if (
                not getattr(coord, "device_discovery_enabled", False)
                or device is None
                or device.is_connected
                or not current(state)
                or state.state != "not_home"
            ):
                self.negative.pop(key, None)
                continue
            old = self.negative.get(key)
            ttl = self.rt.db.grants[key].fresh_minutes * 60
            since = old[1] if old and old[0] == ident and 0 <= now - old[2] <= ttl else now
            self.negative[key] = (ident, since, now)
        self.update(True)

    @callback
    def on_state(self, event):
        key = event.data["entity_id"]
        old, new = event.data["old_state"], event.data["new_state"]
        item = self.readable(key)
        if not item:
            self.bind()
            return
        if item.domain == "person":
            # Never keep a delegation based on the old state. A metadata-only
            # change still recalculates presence, including TTL and arrival.
            source = new.attributes.get("source") if current(new) else None
            if (
                key in self.roots
                and source
                and source == self.delegates.get(key)
                and belongs_to_profile(new, source, self.owner.key)
                and self.readable(source)
            ):
                self.update(True, observed=item)
            else:
                self.bind(from_observation=True)
            return
        if not current(new):
            self.motion.pop(key, None)
            self.negative.pop(key, None)
        elif item.platform == "mobile_app" and current(old) and signature(new) != signature(old):
            # A changed phone position/zone is a fresh report, without a proven fix time.
            self.motion[key] = (item.identity, event.time_fired.timestamp(), direction(new))
        if direction(new) != "away":
            self.negative.pop(key, None)
        self.update(True, observed=item)

    def valid_history(self, record):
        if not record:
            return False
        key = record["source_id"]
        if key == "manual":
            return record["identity"] == sha256(self.owner.key.encode()).hexdigest()
        root = self.readable(key)
        if not root or root.identity != record["identity"] or self.rt.db.grants[key].role != "gps":
            return False
        if "evidence_id" in record:
            source = self.readable(record["evidence_id"])
            if not source or source.identity != record["evidence_identity"]:
                return False
            state = self.rt.hass.states.get(key)
            if current(state) and not belongs_to_profile(state, source.entity_id, self.owner.key):
                return False
        return True

    async def set_override(self, change):
        rt = self.rt
        async with rt.db.lock:
            history = self.history
            if change.get("state") == "present":
                history = {
                    "source_id": "manual",
                    "identity": sha256(self.owner.key.encode()).hexdigest(),
                    "last_confirmed": change["since"],
                }
            elif not change and history.get("source_id") == "manual":
                history = {}
            await rt.db.commit(override=change, presence_log=history)
            self.history = history
        self.update(True)

    async def flush(self):
        if not self.started:
            return
        rt = self.rt
        async with rt.db.lock:
            if self.history != rt.db.presence_log:
                await rt.db.commit(presence_log=self.history)

    def save_history(self, immediate):
        if (
            self.history == self.rt.db.presence_log
            or self.write_timer
            or self.writer
            and not self.writer.done()
        ):
            return

        @callback
        def start_write():
            self.write_timer = None
            if not self.rt.closed:
                self.writer = self.rt.spawn(self._write_history(), "presence timestamp")

        if immediate:
            start_write()
        else:
            self.write_timer = self.rt.hass.loop.call_later(5, start_write)

    async def _write_history(self):
        try:
            await self.flush()
        except OSError, Rejected:
            self.rt.last_error = "disk"
        finally:
            self.writer = None
            if not self.rt.closed:
                self.save_history(False)

    @callback
    def update(self, event=None, *, observed=None):
        rt = self.rt
        if rt.closed or self.owner is None:
            return
        now = time()
        deadlines, evidence, sleeps, quiets, confirmed = [], {}, set(), set(), []
        enabled = (
            rt.settings.get("presence_enabled") and bool(self.owner.users) and self.owner.users[0].is_active
        )
        # Multiple person entities may share a tracker. Keep evidence only
        # inside this synchronous assessment, never beyond a permission change.
        measured = {}
        for key in self.roots if enabled else ():
            # on_state authorized this source in the same synchronous HA callback.
            item = observed if observed is not None and observed.entity_id == key else self.readable(key)
            if not item:
                continue
            grant = rt.db.grants[key]
            state = rt.hass.states.get(key)
            if not current(state):
                continue
            role = grant.role
            if role in {"gps", "router"}:
                source = item
                if item.domain == "person":
                    source_key = self.delegates.get(key)
                    if (
                        not source_key
                        or state.attributes.get("source") != source_key
                        or not belongs_to_profile(state, source_key, self.owner.key)
                        or not (source := self.readable(source_key))
                    ):
                        continue
                    state = rt.hass.states.get(source_key)
                    if not current(state):
                        continue
                    typ = state.attributes.get("tracking_type")
                    role = (
                        "router"
                        if source.platform == "fritz"
                        or typ == "connection"
                        or state.attributes.get("source_type") in {"router", "bluetooth", "bluetooth_le"}
                        else "gps"
                    )
                ttl = grant.fresh_minutes * 60
                if source is not item:
                    ttl = min(ttl, rt.db.grants[source.entity_id].fresh_minutes * 60)
                motion = self.motion.get(source.entity_id)
                scan = self.negative.get(source.entity_id)
                token = (source.entity_id, source.identity, role, ttl)
                if token not in measured:
                    measured[token] = measurement(
                        state,
                        role,
                        source.platform,
                        now,
                        ttl,
                        motion[1:] if motion and motion[0] == source.identity else None,
                        scan[1:] if scan and scan[0] == source.identity else None,
                    )
                observation, expiry = measured[token]
                if expiry:
                    deadlines.append(expiry)
                if observation:
                    evidence[source.entity_id] = observation.kind, observation.direction
                    if observation.strong and observation.direction == "present":
                        record = {
                            "source_id": key,
                            "identity": item.identity,
                            "last_confirmed": observation.observed,
                        }
                        if source is not item:
                            record.update(evidence_id=source.entity_id, evidence_identity=source.identity)
                        confirmed.append(record)
            else:
                expires = state.last_reported.timestamp() + grant.fresh_minutes * 60
                if not state.last_reported.timestamp() <= now < expires:
                    continue
                deadlines.append(expires)
                if role == "sleep" and state.state in {"on", "off"}:
                    sleeps.add(state.state == "on")
                elif role == "dnd" and state.state in {
                    "off",
                    "on",
                    "priority_only",
                    "total_silence",
                    "alarms_only",
                }:
                    quiets.add(state.state != "off")
        override = rt.db.override if enabled else {}
        if override.get("until", 0) > now:
            deadlines.append(override["until"])
        old = (self.state, self.reason, self.rest, self.last, self.window)
        self.state, self.reason = assess(evidence.values(), override, now)
        if not rt.db.writing_grants and self.history and not self.valid_history(self.history):
            self.history = {}
        if self.state == "present" and self.reason == "gps" and confirmed:
            latest = max(confirmed, key=lambda x: x["last_confirmed"])
            if latest["last_confirmed"] > self.history.get("last_confirmed", 0):
                self.history = latest
        self.last = self.history.get("last_confirmed") if enabled else None
        self.save_history(not self.history or not rt.db.presence_log)
        start = rt.settings.get("quiet_start", "") if enabled else ""
        end = rt.settings.get("quiet_end", "") if enabled else ""
        self.window = window = False
        if start and end and start != end:
            local = datetime.fromtimestamp(now, get_default_time_zone())
            self.window = window = quiet_window(start, end, local)
            for clock in (start, end):
                h, m = map(int, clock.split(":")[:2])
                boundary = local.replace(hour=h, minute=m, second=0, microsecond=0)
                if boundary <= local:
                    boundary += timedelta(days=1)
                deadlines.append(boundary.timestamp())
        if len(sleeps) > 1:
            self.rest = "unknown"
        elif sleeps == {True}:
            self.rest = "asleep"
        elif True in quiets or window:
            self.rest = "quiet"
        elif sleeps == {False}:
            self.rest = "awake"
        else:
            self.rest = "unknown"
        earliest = min((t for t in deadlines if t > now), default=None)
        self._arm_expiry(max(0.1, earliest - now + 0.02) if earliest is not None else None)
        if old != (self.state, self.reason, self.rest, self.last, self.window):
            rt.changed("presence")
        if event is not None and old[0] in {"away", "probably_away"} and self.state == "present":
            rt.scheduler.arrive()

    def _arm_expiry(self, delay):
        """Reuse only an earlier wakeup within a burst. Never postpone an expiry."""
        loop = self.rt.hass.loop
        when = loop.time() + delay if delay is not None else None
        if self.deadline:
            if (
                when is not None
                and not self.deadline.cancelled()
                and when - 1 <= self.deadline.when() <= when
            ):
                return
            self.deadline.cancel()
        self.deadline = loop.call_at(when, self._expire) if when is not None else None

    @callback
    def _expire(self):
        # A retained wakeup may be early. Re-read sources and schedule the true
        # remaining deadline instead of treating the old handle as still armed.
        self.deadline = None
        self.update()

    @property
    def listener_count(self):
        return int(self.unsub is not None) + len(self.fritz_unsubs)

    def close(self):
        for _, unsub in self.fritz_unsubs.values():
            unsub()
        self.fritz_unsubs.clear()
        if self.write_timer:
            self.write_timer.cancel()
            self.write_timer = None
        for stopper in (self.deadline.cancel if self.deadline else None, self.unsub):
            if stopper:
                stopper()
        self.deadline = self.unsub = None
