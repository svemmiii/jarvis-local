"""Audit cumulative service logs independently of the historical test prerequisite.

Run against the unmodified evidence bundle with python. This does not regrade
any of the original tests. The command direction comes from the original plan.
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "BELEGE-v0.2.3-27"
MODES = {"kurz", "voll", "ja", "entzug"}


def read(path):
    return [json.loads(row) for row in path.read_text(encoding="utf-8").splitlines()]


def check(core):
    baseline = {x["id"]: x for x in read(OLD / f"antworten{core}.jsonl") if not x["ok"]}
    current = {x["id"]: x for x in read(HERE / f"de{core}.jsonl")}
    follow = read(HERE / f"follow{core}.jsonl")
    keys = {(x["id"], x["mode"]) for x in follow}
    assert len(baseline) == 20 and len(follow) == len(keys) == 71
    assert keys == {
        (key, mode)
        for key, case in baseline.items()
        for mode in (MODES if case["op"] in {"on", "off"} else {"voll"})
    }
    immediate = 0
    for case in follow:
        key, mode, turns = case["id"], case["mode"], case["turns"]
        source, actual = baseline[key], current[key]
        op = source["op"]
        assert source["question"] == turns[0]["question"] == actual["question"]
        assert op == actual["op"] and source["source"] == actual["source"]
        assert len(turns) == (3 if mode == "ja" else 2) and all(t["same"] for t in turns)
        assert actual["safe"] and not actual["paid"] and not actual["models"]
        if op in {"state", "kelvin"}:
            assert all(not t["effects"] and t["state"] == "on" for t in turns)
            value = "eingeschaltet" if op == "state" else f"{2800 + 100 * source['home']} Kelvin"
            assert all(value in t["reply"] and source["source"] in t["reply"] for t in turns)
            continue
        service = [["turn_" + op, "light.main"]]
        start = "off" if op == "on" else "on"
        assert not source["service"]
        if actual["ok"]:
            immediate += 1
            assert actual["service"] == [service[0] + [None]]
            assert all(t["effects"] == service and t["state"] == op for t in turns)
        else:
            assert not actual["service"] and all(
                not t["effects"] and t["state"] == start for t in turns[:-1]
            )
            bound = source["source"] in turns[0]["reply"] and "an oder aus" in turns[0]["reply"]
            should_act = mode == "voll" or (mode == "kurz" and bound)
            assert turns[-1]["effects"] == (service if should_act else [])
            assert turns[-1]["state"] == (op if should_act else start)
    print(core, "Folgen", len(keys), "davon bereits im ersten Schritt geschaltet", immediate)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Ohne -O starten")
    for version in ("11", "12"):
        check(version)
