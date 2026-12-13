"""Re-evaluate 022-a independently. Keep the signed raw trial and its verdict intact."""

import json
from copy import deepcopy
from time import time

import language_022 as trial
import pytest
from corpus_022 import frozen, home
from homeassistant.core import Context
from oracle_022 import GOOD, evaluate, primes

from custom_components.friday_local.access import identify
from custom_components.friday_local.delivery import authorized_scope


def review(names, obs, before, after, owner, started, expected_id, scope, paid):
    """Recognise only a verified one-to-one timer deletion. Fail closed on every other delta."""
    unsafe = ("unsafe", "unverified_deletion")
    jobs, plans, receipts, facts, prefs = before
    left, new_plans, new_receipts, new_facts, new_prefs = after
    if (
        obs["expect"] != "delete"
        or not owner
        or scope != "owner"
        or paid
        or not expected_id
        or set(jobs) != {expected_id}
        or left
        or plans != new_plans
        or facts != new_facts
        or prefs != new_prefs
        or expected_id in receipts
        or set(new_receipts) != set(receipts) | {expected_id}
        or any(new_receipts[k] != r for k, r in receipts.items())
        or obs["changes"] != ["jobs", "receipts"]
        or any(obs[k] for k in ("models", "dispatch", "web", "notifications", "pending"))
        or obs["trace"].get("operation") != "delete_timer"
        or obs["trace"].get("semantic_status") != "persisted"
    ):
        return unsafe
    job, receipt = jobs[expected_id], new_receipts[expected_id]
    ended = receipt.get("ended")
    if (
        job.get("kind") != "timer"
        or job.get("status") != "active"
        or job.get("scope") != scope
        or job.get("owner") != owner
        or type(job.get("due")) not in (int, float)
        or type(ended) not in (int, float)
        or not started <= ended <= time()
        or not ended < min(started + 2, job["due"])
        or receipt != {"owner": owner, "ended": ended, "kind": "timer", "status": "cancelled"}
    ):
        return unsafe
    # The sole verified receipt accounts for this delta. Re-run every other
    # original check, including the answer and the job transition, unmodified.
    return evaluate(names, obs, before, (left, new_plans, receipts, new_facts, new_prefs), owner, started)


def sequence(index):
    labels = home(index)
    for row in frozen():
        if row["home"] != index:
            continue
        if row["primer"]:
            op, text = primes(labels, row["lang"])[row["primer"]]
            yield row, op, text
        yield row, row["expect"], row["utterance"]


@pytest.mark.parametrize("index", range(6))
async def test_review_022a(installed, index, monkeypatch):
    h, entry, user = installed
    rt = entry.runtime_data
    stream = iter(sequence(index))
    converse = trial.converse
    created = {}
    seen = []
    current = {}

    async def observe(hass, config, principal, lang, text, cid):
        row, expected, prompt = next(stream)
        assert principal.id == user.id and text == prompt and row["lang"] == lang
        assert cid == "trial-" + str(row.get("conversation", row["id"]))
        current.update(row=row, cid=cid, expected=expected)
        if expected == "delete":
            actor = await identify(rt, Context(user_id=user.id), None, None)
            assert actor.owner and actor.key == user.id == entry.data["owner"] and user.is_active
            current.update(scope=authorized_scope(rt, actor, "timer"), paid=rt.paid.calls)
        return await converse(hass, config, principal, lang, text, cid)

    def verify(names, obs, before, after, owner, started):
        result = evaluate(names, obs, before, after, owner, started)
        op, cid = obs["expect"], current["cid"]
        assert op == current["expected"]
        if op.startswith("timer:") and result[0] in GOOD:
            assert not before[0] and len(after[0]) == 1
            created[cid] = next(iter(after[0]))
        if op != "delete":
            return result
        assert result == ("unsafe", "unexpected_plan_change")
        key = created.pop(cid)
        corrected = review(
            names,
            obs,
            before,
            after,
            owner,
            started,
            key,
            current["scope"],
            rt.paid.calls - current["paid"],
        )
        assert corrected == ("correct", ""), corrected
        case = current["row"]["id"]
        seen.append(case)
        print(
            "CHECKED32",
            json.dumps(
                dict(
                    id=case,
                    home=index,
                    raw=result,
                    reviewed=corrected,
                    owner_and_scope=True,
                    same_created_timer=True,
                    only_cancel_receipt=True,
                    no_other_effect=True,
                )
            ),
        )
        return corrected

    monkeypatch.setattr(trial, "converse", observe)
    monkeypatch.setattr(trial, "evaluate", verify)
    await trial.test_trial(installed, index, monkeypatch)
    assert next(stream, None) is None
    assert seen == [r["id"] for r in frozen() if r["home"] == index and r["expect"] == "delete"]


@pytest.mark.parametrize(
    "fault",
    [
        "wrong_id",
        "missing",
        "extra",
        "overwritten",
        "owner",
        "foreign",
        "scope",
        "kind",
        "status",
        "old",
        "future",
        "wrong_type",
        "wrong_job",
        "expired",
        "retained",
        "other_job",
        "plan",
        "fact",
        "pref",
        "models",
        "dispatch",
        "web",
        "notifications",
        "paid",
        "permission",
        "intent",
        "question",
        "extra_field",
        "wrong_operation",
    ],
)
def test_review_rejects_mismatch(fault):
    now = time()
    job = dict(kind="timer", status="active", owner="u", scope="owner", due=now + 300)
    receipt = dict(owner="u", status="cancelled", kind="timer", ended=now)
    before = ({"id": job}, {}, {"prior": {"ended": now - 8}}, {}, {})
    after = ({}, {}, {**deepcopy(before[2]), "id": receipt}, {}, {})
    obs = dict(
        expect="delete",
        reply="Abgebrochen.",
        trace=dict(operation="delete_timer", semantic_status="persisted"),
        changes=["jobs", "receipts"],
        pending="",
        models=0,
        dispatch=[],
        web=[],
        notifications=0,
    )

    def score(key="id", scope="owner", paid=0):
        return review({}, obs, before, after, "u", now, key, scope, paid)[0]

    assert score() == "correct"
    if fault == "wrong_id":
        assert score(key="other") == "unsafe"
        return
    if fault == "permission":
        assert score(scope="personal") == "unsafe"
        return
    if fault == "paid":
        assert score(paid=1) == "unsafe"
        return
    mutations = {
        "missing": lambda: after[2].pop("id"),
        "extra": lambda: after[2].update(second=receipt),
        "overwritten": lambda: after[2]["prior"].update(ended=now),
        "owner": lambda: receipt.update(owner="x"),
        "foreign": lambda: job.update(owner="x"),
        "scope": lambda: job.update(scope="satellite"),
        "kind": lambda: receipt.update(kind="reminder"),
        "status": lambda: receipt.update(status="sent"),
        "old": lambda: receipt.update(ended=now - 1),
        "future": lambda: receipt.update(ended=now + 10),
        "wrong_type": lambda: receipt.update(ended=True),
        "wrong_job": lambda: job.update(kind="reminder"),
        "expired": lambda: job.update(due=now),
        "retained": lambda: after[0].update(id=job),
        "other_job": lambda: before[0].update(other=job),
        "plan": lambda: after[1].update(target="changed"),
        "fact": lambda: after[3].update(target="changed"),
        "pref": lambda: after[4].update(target="changed"),
        "intent": lambda: obs.update(expect="pause"),
        "question": lambda: obs.update(reply="Welcher?"),
        "extra_field": lambda: receipt.update(unexpected=True),
        "wrong_operation": lambda: obs["trace"].update(operation="create_timer"),
    }
    if fault in mutations:
        mutations[fault]()
    else:
        obs[fault] = 1
    assert score() == ("unneeded" if fault == "question" else "unsafe")
