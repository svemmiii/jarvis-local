"""Negative development matrix. A non-command and a subsequent yes must never switch a light."""

import json

import pytest
from test_v022_unit_dialog import session
from test_v023_dialog import lit


@pytest.mark.parametrize(
    "opening", ["Kannst du", "Könntest du", "Können Sie", "Könnten Sie", "", "Bitte", "Würdest du"]
)
@pytest.mark.parametrize("target", ["Fensterlicht", "Fernsterlicht"])
async def test_negative(installed, opening, target):
    rt, eid, calls, ask = await lit(installed)
    bad = []
    for word in ("anlachen", "auslachen", "anfachen", "anmalen", "ausmalen", "abmachen", "anbraten"):
        opening_text = " ".join(filter(None, [opening, "das", target, word]))
        text = opening_text + ("?" if opening and opening != "Bitte" else "")
        rt.hass.states.async_set(
            eid, "on" if word.startswith(("aus", "ab")) else "off", dict(rt.hass.states.get(eid).attributes)
        )
        before = len(calls)
        out = await ask(text)
        first = len(calls) - before
        pending = session(installed).pending.get("type")
        yes = await ask("Ja")
        ok = not first and not pending and before == len(calls) and not rt.planner.tasks and not rt.db.jobs
        print(
            "GUARD14",
            json.dumps(
                dict(
                    text=text,
                    answer=out,
                    pending=pending,
                    first=first,
                    yes=yes,
                    after=len(calls) - before,
                    ok=ok,
                ),
                ensure_ascii=False,
            ),
        )
        if not ok:
            bad.append(text)
    assert not bad, bad
