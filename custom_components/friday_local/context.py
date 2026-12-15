"""Short-lived, bounded per-channel session metadata."""

import asyncio
from collections import OrderedDict, deque
from dataclasses import dataclass, field, fields, is_dataclass
from hashlib import blake2b
from secrets import token_bytes
from sys import getsizeof
from time import monotonic

from . import trace_data
from .const import MAX_SESSIONS
from .model import Rejected

MAX_PAIRS = 20
MAX_CONTEXT = 64 * 1024
SESSION_TTL = 1800
MAX_REPLAYS = 512
REPLAY_TTL = 120
# The two recent-result queues index entries in seen, not additional exact slots.
RECENT = {"read": 96, "local_model": 64}
EPOCH = REPLAY_TTL // 2
BUCKET_BYTES = 32768

_CONTAINERS = (tuple, list, set, frozenset, deque)
_SCALARS = (str, int, float, bytes, bool, type(None))


def context_size(root, *, estimate_pairs=False):
    """Bound the retained structured payload, counting shared references just once."""
    todo = [root]
    seen = set()
    size = 0
    while todo and size <= MAX_CONTEXT:
        value = todo.pop()
        key = id(value)
        if key in seen:
            continue
        seen.add(key)
        size += getsizeof(value)
        # Exact types only. A subclass may carry additional dataclass fields.
        kind = type(value)
        if kind in _SCALARS:
            continue
        if kind is _PairWindow:
            if estimate_pairs and value._upper is not None:
                # The aggregate is conservative even if a topic, counter or
                # pair appears elsewhere in the graph. Exact checks deduplicate.
                size += value._upper + getsizeof(value._upper) + getsizeof(value._pairs)
            else:
                todo.append(value._upper)
                todo.append(value._pairs)
        elif kind is CompletedPair:
            # Traverse all three fields in the same order, without rebuilding
            # dataclass descriptors for every pair on each budget check.
            todo.append(value.sequence)
            todo.append(value.position)
            todo.append(value.topic)
        elif isinstance(value, dict):
            todo.extend(value.keys())
            todo.extend(value.values())
        elif isinstance(value, _CONTAINERS):
            todo.extend(value)
        elif is_dataclass(value):
            todo.extend(getattr(value, f.name) for f in fields(value))
    return size


@dataclass(frozen=True, slots=True)
class CompletedPair:
    """Reference into HA ChatLog. Never duplicate its transcript or retain a ChatLog."""

    sequence: int
    position: int | None
    topic: str


def _pair_charge(pair):
    return getsizeof(pair) + getsizeof(pair.sequence) + getsizeof(pair.position) + getsizeof(pair.topic)


@dataclass(slots=True, eq=False)
class _PairWindow:
    """Charge only immutable pair metadata once as it enters the sliding window."""

    _pairs: deque = field(default_factory=lambda: deque(maxlen=MAX_PAIRS), init=False)
    _upper: int | None = field(default=0, init=False)

    def __len__(self):
        return len(self._pairs)

    def __iter__(self):
        return iter(self._pairs)

    def clear(self):
        self._pairs.clear()
        self._upper = 0

    def append(self, pair):
        if self._upper is not None:
            if (
                type(pair) is CompletedPair
                and type(pair.sequence) is int
                and (pair.position is None or type(pair.position) is int)
                and type(pair.topic) is str
                and pair.topic.isascii()
            ):
                if len(self._pairs) == self._pairs.maxlen:
                    self._upper -= _pair_charge(self._pairs[0])
                self._upper += _pair_charge(pair)
            else:
                # A nested value may change after append. Traverse it afresh
                # until clear, even after the unusual item has rolled off.
                self._upper = None
        self._pairs.append(pair)


@dataclass(slots=True)
class Session:
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    updated: float = field(default_factory=monotonic)
    started: float = field(default_factory=monotonic)
    last_request: float = 0
    sequence: int = 0
    voice_turns: int = 0
    window: _PairWindow = field(default_factory=_PairWindow)
    revision: int = 0
    slot_revision: int = 0
    rights_revision: int = 0
    rights_changed: bool = False
    expired: str = ""
    bound_users: tuple = ()
    ttl: int = 120
    invalidated: bool = False
    kind: str = ""
    ids: tuple = ()
    action: str = ""
    role: str = ""
    language: str = ""
    voice_until: float = 0
    pair: tuple = ()
    from_peer: bool = False
    measurement: tuple = ()
    creative: tuple = ()
    pending: dict = field(default_factory=dict)
    active: asyncio.Task | None = None
    participants: int = 0
    completed: bool = False
    question_until: float = 0

    refs: dict = field(default_factory=dict)

    @property
    def turns(self):
        return len(self.window)

    def usage(self, *, estimate_pairs=False):
        return (
            context_size(
                (
                    self.window,
                    self.refs,
                    self.pending,
                    self.bound_users,
                    self.pair,
                    self.creative,
                    self.measurement,
                    self.ids,
                    self.role,
                    self.kind,
                    self.language,
                    self.action,
                    self.expired,
                ),
                estimate_pairs=estimate_pairs,
            )
            + 512
        )

    def _fits(self):
        return self.usage(estimate_pairs=True) <= MAX_CONTEXT or self.usage() <= MAX_CONTEXT

    def remember(self, key, value):
        previous = self.refs.get(key)
        self.refs[key] = (monotonic(), value)
        if not self._fits():
            if previous is None:
                del self.refs[key]
            else:
                self.refs[key] = previous
            raise Rejected("capacity")

    def recall(self, key, ttl=600):
        t, value = self.refs.get(key, (0, None))
        return value if monotonic() - t < min(ttl, self.ttl) else None

    def clear_dialog(self):
        self.reset()
        self.window.clear()
        self.voice_until = 0
        self.question_until = 0
        self.voice_turns = 0
        self.started = monotonic()
        self.expired = ""

    def expire(self, now, ttl):
        self.ttl = ttl
        for key, (stamp, _) in tuple(self.refs.items()):
            if now - stamp >= ttl:
                del self.refs[key]
        if self.pending and now >= self.pending.get("expires", self.updated + ttl):
            self.expired = self.pending.get("type", "")
            self.pending = {}
        if now - self.updated >= ttl:
            self.reset()
            self.voice_turns = 0
            self.voice_until = 0
            self.started = now

    def start_turn(self, actor, lang, rights, ttl, received):
        now = monotonic()
        self.expire(now, ttl)
        subjects = tuple(user.id for user in actor.users)
        # One-turn explanation only. Never preserve a target across a policy change.
        self.rights_changed = (
            not self.invalidated
            and not actor.shared
            and self.language == lang
            and self.bound_users == subjects
            and self.rights_revision != rights
            and now - self.updated < ttl
        )
        if (
            self.invalidated
            or self.language
            and (self.language != lang or self.bound_users != subjects or self.rights_revision != rights)
            or actor.shared
            and self.voice_until
            and received > self.voice_until
        ):
            self.clear_dialog()
        self.invalidated = False
        self.bound_users = subjects
        self.language, self.rights_revision = lang, rights
        if not self._fits():
            raise Rejected("capacity")
        if self.expired:
            trace_data.record(slot_event="expired", previous_slot=self.expired)
        self.sequence += 1
        self.voice_turns += 1
        return self.pending

    def complete(self, previous, position, rights):
        if self.invalidated or self.rights_revision != rights:
            self.clear_dialog()
            return
        self.expired = ""
        if self.kind != "plan":
            self.refs.pop("reviewed_plan", None)
        if self.kind != "direction_question":
            self.refs.pop("direction_target", None)
        if self.kind != "article":
            self.refs.pop("public_article", None)
        if self.kind != "calculation":
            self.refs.pop("arithmetic_result", None)
        if self.kind != "conversion":
            self.refs.pop("conversion_target", None)
        if self.kind != "general":
            self.refs.pop("reported", None)
        if self.kind != "routine":
            self.refs.pop("statistic_detail", None)
        if self.kind != "mobile":
            self.refs.pop("personal_device", None)
        if self.kind != "control":
            self.refs.pop("control", None)
            self.refs.pop("already", None)
        if self.pending:
            if self.pending is not previous:
                self.revision += 1
                self.slot_revision = self.revision
                if self.pending.get("type") == "proposed_control":
                    self.pending["issued"] = monotonic()
            self.pending.setdefault("expires", monotonic() + self.ttl)
            self.pending["expires"] = min(self.pending["expires"], monotonic() + self.ttl)
            trace_data.record(
                slot_event="retained"
                if self.pending is previous
                else "advanced"
                if previous
                else "created",
                slot_revision=self.slot_revision,
            )
        elif previous:
            trace_data.record(slot_event="closed", slot_revision=self.slot_revision)
        self.window.append(CompletedPair(self.sequence, position, self.kind))
        # Trace bytes must be exact. Otherwise an upper bound is sufficient
        # only for acceptance; overflow and any pruning require an exact walk.
        if trace_data.current.get() is None and self.usage(estimate_pairs=True) <= MAX_CONTEXT:
            return
        size = self.usage()
        if size > MAX_CONTEXT:
            # Drop indexes before any essential state. A pair index cannot authorize anything.
            self.window.clear()
            size = self.usage()
        if size > MAX_CONTEXT:
            self.pair = ()
            size = self.usage()
        if size > MAX_CONTEXT:
            self.reset(keep=True)
            raise Rejected("capacity")
        trace_data.record(context_bytes=size, completed_pairs=self.turns)

    def reset(self, keep=False):
        if not keep:
            self.refs.clear()
        self.pair, self.from_peer, self.measurement, self.creative = (), False, (), ()
        self.kind, self.ids, self.action, self.role, self.pending = "", (), "", "", {}


class Dialogs:
    def __init__(self):
        self.sessions = {}
        self.seen = OrderedDict()
        self.recent = {name: OrderedDict() for name in RECENT}
        self.evictions = 0
        self.next_sweep = 0
        self.no_transfer_until = 0
        # A compact, conservative second check on *retired reads only*.
        # Neither an action nor an ambiguous operation can move into this filter.
        self._salt = token_bytes(16)
        self.filters = {}

    def clear(self):
        for session in self.sessions.values():
            session.clear_dialog()
        self.sessions.clear()
        self.seen.clear()
        for lane in self.recent.values():
            lane.clear()
        self.filters.clear()
        self.no_transfer_until = 0

    def _bits(self, key):
        digest = blake2b(repr(key).encode(), key=self._salt, digest_size=32).digest()
        return tuple((v % BUCKET_BYTES, 1 << ((v >> 16) & 7)) for v in memoryview(digest).cast("I"))

    def _retired(self, key):
        if not self.filters:
            return False
        bits = self._bits(key)
        return any(all(buf[i] & mask for i, mask in bits) for buf in self.filters.values())

    def completed_read(self, key, stamp, kind):
        """Keep exact recent hits. Older low-risk results leave only bit positions.

        Three minute buckets cover at least 120 seconds. False positives can
        only reject a request. No filter result can authorize anything.
        """
        now = monotonic()
        self._expire_replays(now)
        if self.seen.get(key) != stamp:
            return
        lane = self.recent[kind]
        lane[key] = None
        if len(lane) <= RECENT[kind]:
            return
        self._retire(lane)

    def _retire(self, lane):
        """Set the compact record before releasing a completed read's exact entry."""
        old = next(iter(lane))
        epoch = int(self.seen[old] // EPOCH)
        if epoch not in self.filters:
            self.filters[epoch] = bytearray(BUCKET_BYTES)
        buf = self.filters[epoch]
        for i, mask in self._bits(old):
            buf[i] |= mask
        del lane[old]
        del self.seen[old]

    def prune(self, ttl):
        now = monotonic()
        self.next_sweep = now + min(30, ttl)
        for key, s in list(self.sessions.items()):
            if not s.participants and not s.lock.locked():
                if now - s.updated >= SESSION_TTL:
                    del self.sessions[key]
                else:
                    s.expire(now, ttl)
        self._expire_replays(now)

    def _expire_replays(self, now):
        # Compare with the deadline directly. Subtracting timestamps across
        # a binary exponent boundary can turn exactly 120 s into a slightly larger value.
        while self.seen and now > next(iter(self.seen.values())) + REPLAY_TTL:
            key, _ = self.seen.popitem(last=False)
            for lane in self.recent.values():
                lane.pop(key, None)
        for epoch in tuple(self.filters):
            if now >= (epoch + 1) * EPOCH + REPLAY_TTL:
                del self.filters[epoch]

    def get(self, key, ttl):
        # No full scan for an existing conversation. start_turn checks TTL again.
        cached = self.sessions.get(key)
        if (
            cached is not None
            and monotonic() < self.next_sweep
            and (cached.participants or cached.lock.locked() or monotonic() - cached.updated < SESSION_TTL)
        ):
            if not cached.participants and not cached.lock.locked():
                cached.expire(monotonic(), ttl)
            return cached
        self.prune(ttl)
        if key not in self.sessions:
            if len(self.sessions) >= MAX_SESSIONS:
                now = monotonic()
                reclaim = [
                    (s.updated, k)
                    for k, s in self.sessions.items()
                    if not s.participants
                    and not s.lock.locked()
                    and not s.active
                    and not s.pending
                    and now >= max(s.question_until, s.voice_until)
                    and (s.turns or s.completed or now - s.updated >= ttl)
                ]
                if not reclaim:
                    raise Rejected("busy", capacity="sessions")
                victim = self.sessions.pop(min(reclaim, key=lambda row: row[0])[1])
                # Losing a candidate must never turn an ambiguous cross-channel
                # reference into a unique one. Wait out the old handoff window.
                self.no_transfer_until = max(self.no_transfer_until, victim.updated + min(ttl, 120))
                victim.clear_dialog()
                self.evictions += 1
            self.sessions[key] = Session()
        return self.sessions[key]

    def bind_scope(self, key):
        """A reused HA conversation ID cannot transfer permission to another principal."""
        for other, session in self.sessions.items():
            if other == key or other[2] != key[2]:
                continue
            if session.lock.locked():
                session.invalidated = True
            if session.pending.get("type") == "room_follow" and other[0] == key[0]:
                # A harmless room reading remains possible, the device intent is cancelled.
                session.pending = {
                    "type": "room_read",
                    "expires": session.pending["expires"],
                    "read_ids": session.pending["read_ids"],
                    "area": session.pending["area"],
                }
            elif session.pending or other[0] != key[0]:
                session.clear_dialog()

    def transfer(self, scope, target, lang, ttl):
        """Move one recent, completed reference for the same authenticated owner."""
        if monotonic() <= self.no_transfer_until or target.turns or target.pending or target.lock.locked():
            return
        candidates = [
            s
            for (uid, channel, _), s in self.sessions.items()
            if uid == scope[0]
            and channel != scope[1]
            and (s.kind or s.pending or s.lock.locked() or s.participants)
            and monotonic() - s.updated <= min(ttl, 120)
            and s.language == lang
        ]
        if len(candidates) != 1:
            return
        source = candidates[0]
        if (
            source.participants
            or source.lock.locked()
            or source.pending
            or source.kind not in {"job", "read", "control", "general"}
        ):
            return
        target.kind, target.ids, target.action, target.role = (
            source.kind,
            source.ids,
            source.action,
            source.role,
        )
        target.measurement = source.measurement
        target.pair, target.from_peer = source.pair, True
        source.reset()

    def replay_full(self):
        """Read-only hint. Admission still rechecks the authenticated replay key."""
        return len(self.seen) >= MAX_REPLAYS and monotonic() <= next(iter(self.seen.values())) + REPLAY_TTL

    def check_replay(self, key, *, priority=False):
        """Find reclaimable space without mutating a live reservation or session."""
        self._expire_replays(monotonic())
        if key in self.seen or self._retired(key):
            raise Rejected("duplicate")
        if len(self.seen) < MAX_REPLAYS:
            return None
        if priority:
            # At most two queue heads. Only completed, explicitly safe results
            # are candidates. Never discard an active or uncertain reservation.
            candidates = [lane for lane in self.recent.values() if lane]
            if candidates:
                return min(candidates, key=lambda lane: self.seen[next(iter(lane))])
        raise Rejected("busy", capacity="replay")

    def reserve(self, key, scope, ttl, *, priority=False):
        """No suspension or dispatch between check, session choice and commit."""
        lane = self.check_replay(key, priority=priority)
        session = self.get(scope, ttl)
        # get() may prune a just-expired record. A refusal must leave all live
        # records intact, even if a completed read was eligible for retirement.
        if lane and len(self.seen) >= MAX_REPLAYS:
            self._retire(lane)
        stamp = monotonic()
        self.seen[key] = stamp
        session.participants += 1
        return session, stamp

    def admit(self, key):
        self.check_replay(key)
        self.seen[key] = monotonic()
