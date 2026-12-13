"""X02/X03/X05. A stated preference alone never changes a device."""

from time import monotonic

from test_household import create, grant
from test_v014 import lamp
from test_v022_unit_dialog import session


async def test_exact_wish_requires_fresh_answer(installed):
    rt, eid, calls, ask = await lamp(installed)
    for line, expected in (
        ("Ich hätte das Fensterlicht gerne eingeschaltet", "turn_on"),
        ("Das Fensterlicht hätte ich gern ausgeschaltet", "turn_off"),
        ("Ich möchte gern das Fensterlicht eingeschaltet haben", "turn_on"),
    ):
        before = len(calls)
        result = await ask(line)
        assert "Fensterlicht" in result and len(calls) == before, result
        slot = session(installed).pending
        assert slot["type"] == "proposed_control" and 0 < slot["expires"] - monotonic() <= 30
        await ask("Ja", "unrelated")
        assert len(calls) == before
        await ask("Ja")
        await ask("Ja")
        assert len(calls) == before + 1 and calls[-1][:2] == (expected, eid)
    assert not rt.provider.calls and not rt.planner.tasks


async def test_wish_denial_ambiguity_and_quotations(installed):
    h, _, owner = installed
    rt, eid, calls, ask = await lamp(installed)
    msg = "Ich hätte das Fensterlicht gerne eingeschaltet"
    for line in (
        msg + "?",
        "„" + msg + "“",
        "Wenn ich da wäre, hätte ich das Fensterlicht gerne eingeschaltet",
        msg + ", falls jemand da ist",
        "Ich hätte das Fensterlicht gestern gern eingeschaltet",
        "Ich hätte das Fensterlicht nicht gern eingeschaltet",
        "Ich hätte das Fensterlicht gern ni cht eingeschaltet",
        "Ich hätte das Fensterlich gern eingeschaltet",
        "Ich hätte es gern eingeschaltet",
        "Ich hätte das Fensterlicht und den Flur gern eingeschaltet",
        "Ich hätte das Fensterlicht gerne eingeschaltet und ausgeschaltet",
    ):
        await ask(line)
        assert session(installed).pending.get("type") != "proposed_control", line
        await ask("Ja")
        assert not calls
    for action in ("Nein", "Stopp", "expire", "revoke"):
        await ask(msg)
        slot = session(installed).pending
        assert slot["type"] == "proposed_control"
        if action == "expire":
            slot["expires"] = monotonic() - 0.1
        elif action == "revoke":
            await grant(rt, owner.id, [eid], "block")
        else:
            await ask(action)
        await ask("Ja")
        assert not calls
    other = create(h, "light", "other_west", "Fensterlicht", "Werkstatt")
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [other], "control")
    await ask(msg)
    await ask("Ja")
    assert not calls and not rt.provider.calls
