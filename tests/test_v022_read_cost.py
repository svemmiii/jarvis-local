"""X02/X07. Compare the optimized hot paths with full traversal and exact scoring."""

from collections import deque
from dataclasses import dataclass, fields, is_dataclass
from difflib import SequenceMatcher
from sys import getsizeof

import pytest

from custom_components.friday_local import context, metadata, retrospect
from custom_components.friday_local.model import Rejected


def test_context_exact_bytes():
    @dataclass(frozen=True, slots=True)
    class Extended(context.CompletedPair):
        resource: bytes

    assert [f.name for f in fields(context.CompletedPair)] == ["sequence", "position", "topic"]
    shared = {"list": [True, None, 0, 1.2, b"bytes", "ä"]}
    shared["self"] = shared
    window = deque(context.CompletedPair(i, i + 1, "read") for i in range(20))
    node = (window, shared, Extended(22, None, "write", b"x" * 4096), shared, {1, 2}, frozenset("abc"))
    seen = set()

    def size(value):
        if id(value) in seen:
            return 0
        seen.add(id(value))
        n = getsizeof(value)
        if isinstance(value, dict):
            return n + sum(size(k) + size(v) for k, v in value.items())
        if is_dataclass(value):
            return n + sum(size(getattr(value, f.name)) for f in fields(value))
        if isinstance(value, (tuple, list, set, frozenset, deque)):
            return n + sum(map(size, value))
        return n

    assert context.context_size(node) == size(node)


def test_over_budget_rolls_back():
    session = context.Session()
    session.remember("A", "Lampe")
    refs = session.refs.copy()
    for key in ("A", "B"):
        with pytest.raises(Rejected):
            session.remember(key, context.CompletedPair(1, None, "ö" * 65536))
        assert session.refs == refs


def test_exact_similarity_keeps_all_close_matches():
    for terms in metadata.SPELLING.values():
        for label, _ in terms:
            for token in (label, label[:-1], label + "e", label[:2] + "x" + label[3:], label[0] + "zzzzzz"):
                scores = [
                    (SequenceMatcher(None, token, term, autojunk=False).ratio(), role)
                    for term, role in terms
                    if len(token) >= 6 and abs(len(term) - len(token)) <= 2
                ]
                best = max((s for s, _ in scores), default=0)
                hit = {r for s, r in scores if s >= 0.87 and best - s < 0.035}
                expected = hit.pop() if len(hit) == 1 else ""
                assert metadata.misspelled_metric(token) == expected, token


def test_live_read_skips_history_resolution(monkeypatch):
    def unexpected(*args):
        pytest.fail("tried to resolve a historical source for a live question")

    monkeypatch.setattr(retrospect, "subject", unexpected)
    monkeypatch.setattr(retrospect, "known_rooms", unexpected)
    assert retrospect.parse_request(None, "Ist das Flurlicht an?", "ist das flurlicht an", ()) == (
        None,
        None,
    )
