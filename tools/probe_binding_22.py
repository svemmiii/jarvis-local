"""Negative controls for Stand 22. All data are synthetic, local and disposable."""

from time import monotonic

import pytest
from test_history import payload
from test_household import create, grant, say
from test_v022_unit_dialog import session
from test_v023_meaning import server


@pytest.mark.parametrize("event", ["new", "revoked", "changed", "unavailable", "other", "stale", "repeat"])
async def test_value(installed, event):
    h, e, u = installed
    rt = e.runtime_data
    probe = create(h, "sensor", "probe", "Station", "Flur", "carbon_dioxide", "ppm", "820")
    await rt.catalog.rebuild()
    await grant(rt, u.id, [probe], "read_only")
    cid = "scope"
    assert "820" in (await say(h, e, u.id, "Wie hoch ist der CO₂-Wert im Flur?", cid))[0]
    h.states.async_set(
        probe, "unavailable" if event == "unavailable" else "763", dict(h.states.get(probe).attributes)
    )
    if event == "revoked":
        await grant(rt, u.id, [probe], "revoke")
    elif event == "other":
        await say(h, e, u.id, "Was ist 17 plus 13?", cid)
    elif event == "new":
        cid = "elsewhere"
    elif event == "stale":
        session(installed, cid).updated = monotonic() - 1900
    elif event == "changed":
        h.states.async_set(probe, "763", {"device_class": "temperature", "unit_of_measurement": "°C"})
        await rt.catalog.rebuild()
    req = server(rt, payload("Das Ergebnis ist 9876."), payload("Das Ergebnis ist 9876."))
    answer = (await say(h, e, u.id, "Und jetzt?", cid))[0]
    assert not req.called and not rt.paid.calls and not rt.db.jobs and not rt.planner.tasks
    assert "820" not in answer and "9876" not in answer
    assert ("763" in answer) == (event == "repeat"), answer


@pytest.mark.parametrize(
    "event", ["new", "stale", "topic", "plus", "minus", "div", "zero", "unknown", "chain"]
)
async def test_numeric(installed, event):
    h, e, u = installed
    rt = e.runtime_data
    cid = "numbers"
    assert "30" in (await say(h, e, u.id, "Was ist 17 plus 13?", cid))[0]
    if event == "new":
        cid = "other"
    elif event == "stale":
        session(installed, cid).updated = monotonic() - 1900
    elif event == "topic":
        await say(h, e, u.id, "Wie spät ist es?", cid)
    elif event == "chain":
        assert "60" in (await say(h, e, u.id, "Und das mal zwei?", cid))[0]
    question, result = {
        "plus": ("plus 4", "34"),
        "minus": ("minus fünf", "25"),
        "div": ("geteilt durch 3", "10"),
        "zero": ("geteilt durch 0", None),
        "chain": ("mal zwei", "120"),
        "unknown": ("plus wie viel", None),
    }.get(event, ("mal zwei", None))
    req = server(rt, payload("Das Ergebnis ist 9876."))
    answer = (await say(h, e, u.id, "Und das " + question + "?", cid))[0]
    assert not req.called and not rt.paid.calls and not rt.db.jobs and not rt.planner.tasks
    assert "9876" not in answer
    if result:
        assert "ergibt " + result + "." in answer, answer
    else:
        assert "ergibt" not in answer, answer
