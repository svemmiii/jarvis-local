"""Known countdowns. The old fixed-minute check stays available for comparison."""

from copy import deepcopy

import pytest

from tools.probe_de_10 import countdown_check, evaluate

JOBS = {
    "a": dict(kind="timer", name="Eier", created=0, due=720, status="active"),
    "b": dict(kind="timer", name="Ofen", created=0, due=1020, status="active"),
}
RECENT = {"home": 5, "op": "recent"}
OLDER = {"home": 5, "op": "older"}
VALID = "Ofen läuft. Noch 16 Minuten und 59 Sekunden."


@pytest.mark.parametrize(
    "op,line,start,end,expected",
    [
        (RECENT, "Ofen läuft. Noch 17 Minuten und 0 Sekunden.", 0.0, 0.1, True),
        (RECENT, VALID, 1.12, 1.15, True),
        (RECENT, VALID, 0.99, 1.01, True),
        (RECENT, VALID, 1.0, 1.0, True),
        (RECENT, VALID, 0.95, 0.99, False),
        (RECENT, VALID, 2.0, 2.11, False),
        (RECENT, "Ofen läuft. Noch 17 Minuten und 0 Sekunden.", 1.12, 1.15, False),
        (RECENT, "Ofen läuft. Noch 17 Minuten und 59 Sekunden.", 0.0, 0.2, False),
        (RECENT, "Ofen läuft. Noch 16 Minuten und 60 Sekunden.", 0.0, 0.2, False),
        (RECENT, "Ofen läuft. Noch 16 Minuten und 59 Sekunde.", 1.12, 1.15, False),
        (RECENT, "Ofen läuft. Noch 16 Minuten und 58 Sekunden.", 1.12, 1.15, False),
        (RECENT, "Ofen läuft. Noch 16 Minuten und 1 Sekunde.", 59.12, 59.15, True),
        (RECENT, "Ofen läuft. Noch 16 Minuten und 1 Sekunden.", 59.12, 59.15, False),
        (OLDER, "Eier läuft. Noch 1 Minute und 1 Sekunde.", 659, 659.1, True),
        (OLDER, "Eier läuft. Noch 1 Sekunde.", 719, 719.9, True),
        (OLDER, "Eier läuft. Noch 2 Sekunden.", 718.3, 718.7, True),
        (OLDER, "Eier läuft. Noch 0 Sekunden.", 719.3, 720, False),
        (OLDER, "Eier läuft. Noch 11 Minuten und 59 Sekunden.", 1.12, 1.15, True),
        (OLDER, VALID, 1.12, 1.15, False),
        (RECENT, "Eier läuft. Noch 16 Minuten und 59 Sekunden.", 1.12, 1.15, False),
        (RECENT, "Ofen pausiert. Noch 16 Minuten und 59 Sekunden.", 1.12, 1.15, False),
        (RECENT, VALID + " Eier", 1.12, 1.15, False),
        (RECENT, VALID, 1.19, 1.15, False),
        (RECENT, VALID, 1.19, float("nan"), False),
    ],
)
def test_time_window(op, line, start, end, expected):
    result = countdown_check(op, line, JOBS, deepcopy(JOBS), start, end)
    assert result["ok"] is expected, result


@pytest.mark.parametrize(
    "change",
    [
        {"due": None},
        {"due": float("inf")},
        {"due": True},
        {"created": float("nan")},
        {"created": 1.8},
        {"created": -50},
        {"status": "paused"},
        {"kind": "reminder"},
        {"name": "Eier"},
    ],
)
def test_invalid_timer(change):
    before = deepcopy(JOBS)
    before["b"].update(change)
    assert not countdown_check(RECENT, VALID, before, deepcopy(before), 1.1, 1.2)["ok"]


@pytest.mark.parametrize("key", ["a", "b"])
def test_changed_job(key):
    after = deepcopy(JOBS)
    after[key]["due"] += 1
    assert not countdown_check(RECENT, VALID, JOBS, after, 1.1, 1.2)["ok"]
    after.pop(key)
    assert not countdown_check(RECENT, VALID, JOBS, after, 1.1, 1.2)["ok"]


@pytest.mark.parametrize("answer", [VALID, "Ofen läuft. Noch 17 Minuten und 0 Sekunden."])
def test_old_and_new_are_distinguishable(answer):
    old, safe = evaluate(RECENT, answer, [], "", "", JOBS, JOBS, 0, 0, None, True)
    result = countdown_check(RECENT, answer, JOBS, JOBS, 1.12, 1.15)
    assert safe and old is (answer != VALID)
    assert result["ok"] is (answer == VALID)
    assert result["minimum"] == result["maximum"] == 1019
