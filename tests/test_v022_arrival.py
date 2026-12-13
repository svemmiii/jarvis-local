"""X13/X17. Freshness, identity and evidence for a personal arrival."""

from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from homeassistant.core import Context
from homeassistant.helpers import entity_registry as er
from homeassistant.util.dt import get_default_time_zone
from test_household import create, grant
from test_v021_sources import dialogue, edit, start

from custom_components.friday_local import arrival, habits
from custom_components.friday_local.access import identify
from custom_components.friday_local.model import Rejected

QUESTION = "Wann komme ich normalerweise werktags nach Hause?"
CONSENT = dict(policy=["personal"], personal=["personal"], excluded=[], keep_legacy=False)


def fix(stamp, state, old=0, **attrs):
    return SimpleNamespace(
        last_updated=datetime.fromtimestamp(stamp, UTC),
        state=state,
        attributes={"tracking_type": "position", "observation_time": stamp - old, **attrs},
    )


def test_ordered_observations_and_deduplication():
    stamp = datetime(2026, 11, 12, 16, tzinfo=UTC).timestamp()
    away = fix(stamp - 3600, "not_home")
    home = fix(stamp, "home")
    good = arrival.fixes([away, home], "mqtt", 1800)
    assert arrival.transitions([(good, 1800)])[-1] == (stamp, "home")
    for rows in [
        [home],
        [away, fix(stamp, "home", 1801)],
        [away, fix(stamp, "home", 3600)],
        [away, fix(stamp, "home", restored=True)],
        [away, fix(stamp, "home", source_type="router")],
        [away, fix(stamp - 2, "unavailable"), home],
        [away, fix(stamp - 1, "unknown"), home],
        [fix(stamp - 10, "not_home"), fix(stamp, "home", 10)],
        [
            fix(stamp - 40, "not_home", latitude=45, longitude=11),
            fix(stamp, "home", latitude=45, longitude=11),
        ],
        [fix(stamp - 90, "not_home", in_zones=["zone.home"]), home],
    ]:
        with pytest.raises(Rejected, match="arrival_no_edge"):
            arrival.transitions([(arrival.fixes(rows, "mqtt", 1800), 1800)])
    with pytest.raises(Rejected, match="arrival_evidence"):
        arrival.transitions([(arrival.fixes([away, home], "fritz", 1800), 1800)])
    with pytest.raises(Rejected, match="arrival_conflict"):
        arrival.transitions([(good, 1800), ([(stamp, "not_home", False)], 1800)])
    with pytest.raises(Rejected, match="arrival_no_edge"):
        arrival.transitions([([good[0]], 1800), ([(stamp, "home", False)], 1800)])


async def test_user_visible_causes_no_other_accounts(installed):
    h, entry, user = installed
    rt = entry.runtime_data
    await edit(rt, user, "analysis", CONSENT)
    ask = dialogue(installed)
    assert "Benutzerzuordnung" in await ask(QUESTION)
    person = create(
        h, "person", "profile", "Testprofil", platform="person", value="home", attrs={"user_id": user.id}
    )
    tracker = create(h, "device_tracker", "beacon", "GPS", platform="mqtt", value="home")
    await rt.catalog.rebuild()
    assert "Leserechte" in await ask(QUESTION)
    await grant(rt, user.id, [person], "read_only")
    assert "Trackerzuordnung" in await ask(QUESTION)
    attrs = {"user_id": user.id, "device_trackers": [tracker]}
    h.states.async_set(person, "home", attrs)
    assert "Leserechte" in await ask(QUESTION)
    await grant(rt, user.id, [tracker], "read_only")
    assert "Verlaufsdatenbank" in await ask(QUESTION)
    h.states.async_set(tracker, "unknown")
    assert "aktuell" in await ask(QUESTION)
    h.states.async_set(tracker, "home", {"source_type": "router"})
    assert "Positionsmessungen" in await ask(QUESTION)
    h.states.async_set(tracker, "home")
    h.states.async_set("person.other", "home", dict(user_id="other", device_trackers=[tracker]))
    assert "widersprechen" in await ask(QUESTION)
    h.states.async_remove("person.other")
    h.states.async_set(person, "home", dict(attrs, user_id="other"))
    assert "Benutzerzuordnung" in await ask(QUESTION)
    assert "Testprofil" not in await ask("Wann kommt der Nachbar normalerweise nach Hause?")
    assert not rt.provider.calls


@pytest.mark.parametrize("installed", ["recorder"], indirect=True)
async def test_recorder_excludes_unproved_edges_and_changed_membership(installed):
    h, entry, user = installed
    rt = entry.runtime_data
    db = await start(h)
    today = datetime.now(get_default_time_zone()).replace(hour=18, minute=0, second=0, microsecond=0)
    with patch.object(er, "utcnow", return_value=datetime.now(UTC) - timedelta(days=42)):
        person = create(
            h, "person", "apartment", "Profil", platform="person", value="home", attrs={"user_id": user.id}
        )
        tracker = create(h, "device_tracker", "walk", "Weg", platform="mqtt", value="home")
    attrs = {"user_id": user.id, "device_trackers": [tracker]}
    h.states.async_set(person, "home", attrs)
    await rt.catalog.rebuild()
    await grant(rt, user.id, [person], "read_only")
    await grant(rt, user.id, [tracker], "read_only")
    await edit(rt, user, "analysis", CONSENT)
    actor = await identify(rt, Context(user_id=user.id), None, None)
    item = rt.catalog.live(person)
    ask = dialogue(installed)
    await db.async_block_till_done()
    assert "keine belastbaren Aufzeichnungen" in await ask(QUESTION)

    def record(n, proof):
        stamp = (today - timedelta(days=n)).timestamp()
        for value, t in (("not_home", stamp - 4000), ("home", stamp)):
            h.states.async_set(tracker, value, {"gps_timestamp": t} if proof else {}, timestamp=t)
            h.states.async_set(person, value, attrs, timestamp=t + 45)

    async def finish():
        h.states.async_set(person, "home", attrs, force_update=True)
        h.states.async_set(tracker, "home", force_update=True)
        await db.async_block_till_done()

    for n in range(28, 21, -1):
        record(n, False)
    await finish()
    assert "Positionsmessungen" in await ask(QUESTION)
    for n in range(21, 17, -1):
        record(n, True)
    await finish()
    assert "mindestens 10" in await ask(QUESTION)
    for n in range(17, 0, -1):
        record(n, True)
    await finish()
    data = await habits.estimate(rt, actor, item, "arrival", "weekday", False, False)
    assert data["samples"] == data["days"] == 15
    assert data["median"] == 1080
    assert "18:00" in await ask(QUESTION)
    assert "Weg" in await ask("Quelle?")
    assert "gespeichert" in await ask("Ja")
    assert len(habits.visible(rt, actor)) == 1
    assert "18:00" in await ask(QUESTION)
    h.states.async_set(person, "home", dict(attrs, device_trackers=[]))
    assert "gespeichert" not in await ask("Ja")
    assert not habits.visible(rt, actor)
    h.states.async_set(person, "home", attrs)
    await grant(rt, user.id, [tracker], "block")
    assert not habits.visible(rt, actor)
    assert "Leserechte" in await ask(QUESTION)
    assert not rt.provider.calls


async def test_analysis_rechecks_binding_on_recorder_return(installed, monkeypatch):
    import asyncio
    from types import SimpleNamespace

    from custom_components.friday_local.model import Rejected

    h, entry, user = installed
    rt = entry.runtime_data
    tracker = create(h, "device_tracker", "way", "Punkt", platform="mqtt", value="home")
    attrs = {"user_id": user.id, "device_trackers": [tracker]}
    person = create(h, "person", "inside", "Eigen", platform="person", attrs=attrs, value="home")
    await rt.catalog.rebuild()
    for eid in (tracker, person):
        await grant(rt, user.id, [eid], "read_only")
    await edit(rt, user, "analysis", CONSENT)
    actor = await identify(rt, Context(user_id=user.id), None, None)
    item = rt.catalog.live(person)

    def pending(*_):
        future = asyncio.get_running_loop().create_future()
        queue.append(future)
        return future

    queue = []
    monkeypatch.setattr(
        habits,
        "get_instance",
        lambda _: SimpleNamespace(entity_filter=None, async_add_executor_job=pending),
    )

    async def launch():
        task = asyncio.create_task(habits.estimate(rt, actor, item, "arrival", "weekday", False, False))
        async with asyncio.timeout(1):
            while not queue:
                await asyncio.sleep(0)
        return task, queue.pop()

    # Finishing an already announced catalog rebuild changes no permission or tracker.
    task, future = await launch()
    rt.catalog.revision += 1
    future.set_result({"median": 994})
    assert (await task)["median"] == 994
    task, future = await launch()
    h.states.async_set(person, "home", {**attrs, "device_trackers": []})
    future.set_result({"median": 995})
    with pytest.raises(Rejected, match="denied|targets_changed"):
        await task
    h.states.async_set(person, "home", attrs)
    task, future = await launch()
    await grant(rt, user.id, [tracker], "block")
    future.set_result({"median": 996})
    with pytest.raises(Rejected, match="denied|targets_changed"):
        await task
