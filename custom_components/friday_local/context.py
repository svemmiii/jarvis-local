"""Short-lived, bounded per-channel session metadata."""

import asyncio
from collections import OrderedDict
from dataclasses import dataclass, field
from time import monotonic

from .const import MAX_SESSIONS
from .model import Rejected


@dataclass(slots=True)
class Session:
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    updated: float = field(default_factory=monotonic)
    started: float = field(default_factory=monotonic)
    last_request: float = 0
    turns: int = 0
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

    refs: dict = field(default_factory=dict)

    def remember(self, key, value):
        self.refs.pop(key, None)
        self.refs[key] = (monotonic(), value)
        if len(self.refs) > 32:
            self.refs.pop(next(iter(self.refs)))

    def recall(self, key, ttl=600):
        t, value = self.refs.get(key, (0, None))
        return value if monotonic() - t < ttl else None

    def reset(self, keep=False):
        if not keep:
            self.refs.clear()
        self.pair, self.from_peer, self.measurement, self.creative = (), False, (), ()
        self.kind, self.ids, self.action, self.role, self.pending = "", (), "", "", {}


class Dialogs:
    def __init__(self):
        self.sessions = {}
        self.seen = OrderedDict()

    def prune(self, ttl):
        now = monotonic()
        for key, s in list(self.sessions.items()):
            if not s.lock.locked():
                if now - s.updated > 1800:
                    del self.sessions[key]
                elif now - s.updated > ttl:
                    s.reset()
        while self.seen and now - next(iter(self.seen.values())) > 120:
            self.seen.popitem(last=False)

    def get(self, key, ttl):
        self.prune(ttl)
        if key not in self.sessions:
            if len(self.sessions) >= MAX_SESSIONS:
                reclaim = [
                    (s.updated, k)
                    for k, s in self.sessions.items()
                    if not s.lock.locked() and not s.pending and monotonic() - s.updated >= min(ttl, 120)
                ]
                if not reclaim:
                    raise Rejected("busy")
                del self.sessions[min(reclaim, key=lambda row: row[0])[1]]
            self.sessions[key] = Session()
        return self.sessions[key]

    def transfer(self, scope, target, lang, ttl):
        """Move one recent, completed reference for the same authenticated owner."""
        if target.turns or target.pending:
            return
        candidates = [
            s
            for (uid, channel, _), s in self.sessions.items()
            if uid == scope[0]
            and channel != scope[1]
            and (s.kind or s.pending or s.lock.locked())
            and monotonic() - s.updated <= min(ttl, 120)
            and s.language == lang
        ]
        if len(candidates) != 1:
            return
        source = candidates[0]
        if (
            source.lock.locked()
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

    def admit(self, key):
        if key in self.seen:
            raise Rejected("duplicate")
        if len(self.seen) >= 512:
            raise Rejected("busy")
        self.seen[key] = monotonic()
