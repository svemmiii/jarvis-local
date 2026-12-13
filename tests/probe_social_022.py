"""Reproducible, unprofiled comparison of the read-only dialogue classifier."""

import json
from sys import getsizeof
from time import perf_counter, thread_time

import pytest
from probe_p07_022 import summary

from custom_components.friday_local import understanding as u


def bytes_used(*values):
    visited = set()

    def size(obj):
        if id(obj) in visited:
            return 0
        visited.add(id(obj))
        children = (
            (*obj.keys(), *obj.values())
            if isinstance(obj, dict)
            else obj
            if isinstance(obj, (tuple, list))
            else ()
        )
        return getsizeof(obj) + sum(size(child) for child in children)

    return sum(size(obj) for obj in values)


@pytest.mark.parametrize("run", range(1, 4))
def test_classifier_time(run):
    texts = [
        "wie hoch ist der mount everest",
        "guten morgen",
        "vielen lieben dank",
        "how are you doing",
        "was ist wasserdampf",
        "gute arbeit",
        "sag mir einen witz",
        "how tall is the mountain",
    ]
    footprint = bytes_used(u.TRAINED, getattr(u, "_POSTINGS", {}))
    wall, cpu = [], []
    expected = [u.social(s) for s in texts]
    for i in range(8080):
        pos = i % len(texts)
        start, ticks = perf_counter(), thread_time()
        actual = u.social(texts[pos])
        used, elapsed = thread_time() - ticks, perf_counter() - start
        assert actual == expected[pos]
        if i >= 80:
            wall.append(elapsed)
            cpu.append(used)
    print(
        "SOCIAL12",
        json.dumps(
            {
                "run": run,
                "bytes": footprint,
                "wall": summary(wall),
                "cpu": summary(cpu),
                "outputs": expected,
            }
        ),
    )
    assert footprint < 512 * 1024
