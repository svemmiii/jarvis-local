"""Cross-check the optional P07 probe independently of timing variability."""

import gc
from types import SimpleNamespace

import pytest
from p07_attribution import MAX_DETAILS, Collections, breakdown, covered, observe_collections, site


def test_nested_overlaps_and_clipping():
    assert covered(2, 8, [(6, 9), (0, 3), (2, 2.5), (7, 9), (4, 6)]) == 5
    assert covered(2, 8, [(8, 9), (1, 2)]) == 0
    assert covered(0, 0, []) == 0


def test_observation_is_removed_even_on_failure():
    before, limits = list(gc.callbacks), gc.get_threshold()
    with pytest.raises(RuntimeError, match="intentional"):
        with observe_collections(lambda: 0.0) as tracker:
            assert gc.callbacks == [*before, tracker]
            raise RuntimeError("intentional")
    assert gc.callbacks == before
    assert gc.get_threshold() == limits


def test_frame_families_only():
    def frame(name, parent=None):
        return SimpleNamespace(f_globals={"__name__": name}, f_back=parent)

    f = frame("homeassistant.core", frame("custom_components.friday_local.private"))
    assert site(f) == ("homeassistant", True)
    assert site(frame("custom_components.friday_local_fake")) == ("other", False)
    assert site(frame("private_string")) == ("other", False)


def test_trace_bound_and_short_collection_filter():
    times = iter([0, 0.0001] + [0, 0.02] * (MAX_DETAILS + 1))
    tracker = Collections(lambda: next(times))
    tracker("stop", {})
    for _ in range(MAX_DETAILS + 2):
        tracker("start", {"generation": 2})
        tracker("stop", {})
    assert tracker.pending is None
    assert tracker.dropped == 1
    assert len(tracker.samples) == MAX_DETAILS
    assert all(row[2:4] == (2, True) for row in tracker.samples)


def test_split_at_emission_and_overlap_union():
    tracker = Collections(lambda: 0)
    tracker.samples = [
        (0.01, 0.06, 2, True, 0.04, "homeassistant", False),
        (0.1, 0.11, 0, False, None, "other", False),
    ]
    result = breakdown(
        0,
        [(0, 0.03, 0.1), (0, 0.04, 0.05)],
        [
            (0.01, 0.07, "callback", "x", 0.06),
            (0.02, 0.05, "call", "inner", 0.03),
            (0.08, 0.09, "selector", "select", None),
        ],
        [(0.01, 0.06), (0.1, 0.11)],
        tracker,
    )
    assert result["actions"] == 2
    assert result["slow"] == [
        dict(
            due_ms=0,
            delay_ms=100,
            gc_before_emit_ms=20,
            gc_after_emit_ms=30,
            callbacks_ms=60,
            selector_ms=10,
            uncovered_ms=30,
            collection_indices=[0],
        )
    ]
    assert result["collections_ge_1ms"][0]["thread_cpu_ms"] == 40
    assert result["collections_ge_1ms"][1]["thread_cpu_ms"] is None


def test_no_attribution_without_evidence():
    result = breakdown(1, [(1, 1.04, 1.06)], [], [], Collections(lambda: 0))
    assert result["slow"][0]["uncovered_ms"] == 60
    assert not result["slow"][0]["collection_indices"]
    assert not result["collections_ge_1ms"]


def test_segment_probe_excludes_suspended_await_and_releases_id():
    import sys

    from p07_segments import observe_sections

    now = 0

    def turn():
        nonlocal now
        now += 0.006
        yield
        now += 0.01

    before = [sys.monitoring.get_tool(i) for i in (3, 4)]
    with observe_sections(lambda: now, {"fixture": turn}) as sections:
        task = turn()
        next(task)
        now += 1
        with pytest.raises(StopIteration):
            next(task)
    assert [sys.monitoring.get_tool(i) for i in (3, 4)] == before
    result = sections.report(0)
    assert result["dropped"] == 0
    assert [r["duration_ms"] for r in result["sections_ge_4ms"]] == [6, 10]
    assert all(r["function"] == "fixture" for r in result["sections_ge_4ms"])


def test_segment_probe_cleanup_after_failure():
    import sys

    from p07_segments import observe_sections

    before = [sys.monitoring.get_tool(i) for i in (3, 4)]
    with pytest.raises(ValueError, match="stop"):
        with observe_sections(lambda: 0, {}):
            raise ValueError("stop")
    assert [sys.monitoring.get_tool(i) for i in (3, 4)] == before


def test_launcher_retains_a_complete_failed_trace_and_refuses_incomplete_data():
    import json

    from tools.diagnose_p07 import read_trace

    record = {
        "core": "fixture",
        "comparison": "friday",
        "p07": {
            name: dict(n_per_mode=n, delta_ms=51)
            for name, n in (("automation", 48), ("heartbeat", 240), ("state_listener", 240))
        },
        "phase_trace": [
            dict(mode=m, automation_over_50ms=0, attribution=dict(actions=24, slow=[]))
            for m in ("baseline", "friday", "friday", "baseline")
        ],
    }
    text = json.dumps(record)
    assert read_trace(text, "friday", False) == record
    for invalid in ("", text + "\n" + text, "{"):
        with pytest.raises(ValueError):
            read_trace(invalid, "friday", False)
    with pytest.raises(ValueError):
        read_trace(text, "friday", True)
    with pytest.raises(ValueError):
        read_trace(text, "control", False)
    record["phase_trace"][1]["attribution"]["actions"] -= 1
    with pytest.raises(ValueError):
        read_trace(json.dumps(record), "friday", False)
