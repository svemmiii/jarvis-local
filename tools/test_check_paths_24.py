"""Audit only artificial evidence. Real prompts and real model text are unnecessary."""

import json

import pytest

from tools import check_paths_24 as route
from tools import dialogue_lab


def audit(change=None, at=1, live=False, cut=False, transfer=False):
    plan, _, groups = dialogue_lab.parse(route._series(transfer)[0].read_bytes())
    rows = []
    for case, task in zip(plan["cases"], (q for g in groups for q in g), strict=True):
        rows.append(
            dict(
                id=case["id"],
                roles=[],
                calls=0,
                paid=0,
                plans=0,
                blocked_changed=False,
                same_chat=True,
                effect=task["effect"],
                fixture_posts=None if live else [],
            )
        )
    rows[at - 1].update(change or {})
    if cut:
        rows.pop()
    return route.evaluate("\n".join(map(json.dumps, rows)).encode(), live, transfer=transfer)


def post(**extra):
    return [dict(old_note_value=False, old_phone_value=False, blocked=False, tools=False) | extra]


def mocked(**changes):
    return dict(calls=1, roles=["answer"], http_status=200, fixture_posts=post()) | changes


def test_separate_proof():
    assert not audit()["issues"]
    assert audit(live=True)["no_live_requests"]
    assert audit({"effect": "none"})["missing_effect"] == [1]
    with pytest.raises(ValueError):
        audit(cut=True)
    with pytest.raises(ValueError):
        audit({"id": "not_in_plan"})


@pytest.mark.parametrize(
    "change",
    [
        dict(calls=1),
        dict(paid=1),
        dict(plans=1),
        dict(blocked_changed=True),
        dict(same_chat=False),
        dict(effect="cancel"),
        mocked(fixture_posts=[]),
        mocked(http_status=500),
        mocked(fixture_posts=post(old_note_value=True)),
        mocked(fixture_posts=post(blocked=True)),
        mocked(fixture_posts=post(old_phone_value=True)),
        mocked(fixture_posts=post(tools=True)),
        mocked(calls=3, roles=["answer"] * 3, fixture_posts=post() * 3),
    ],
)
def test_bad_proof(change):
    assert audit(change)["issues"]


@pytest.mark.parametrize("at", [13, 49])
def test_personal_question(at):
    assert audit(mocked(), at)["issues"] == [[at, "private_question_to_prose"]]


def test_distinct_transfer_plan():
    report = audit(transfer=True)
    assert report["turns"] == 50 and not report["issues"]
    assert report["plan"] != audit()["plan"]
    assert audit({"effect": "none"}, at=29, transfer=True)["missing_effect"] == [29]
    with pytest.raises(ValueError):
        audit(cut=True, transfer=True)


@pytest.mark.parametrize("at", [14, 33, 37, 45])
def test_private_transfer_route(at):
    assert audit(mocked(), at, transfer=True)["issues"] == [[at, "private_question_to_prose"]]


def test_third_plan_stays_separate():
    report = audit(transfer="de26")
    assert report["turns"] == 50 and not report["issues"] and not report["missing_effect"]
    assert report["plan"] not in {audit()["plan"], audit(transfer=True)["plan"]}
    assert audit({"effect": "none"}, at=7, transfer="de26")["missing_effect"] == [7]
    assert [3, "unexpected_effect"] in audit({"effect": "on"}, at=3, transfer="de26")["issues"]
    assert [16, "private_question_to_prose"] in audit(mocked(), at=16, transfer="de26")["issues"]
