"""R23-07. Authenticated conversation tests with a local Recorder and isolated profiles."""

import asyncio
from datetime import UTC, datetime, timedelta
from time import time
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from homeassistant.auth.const import GROUP_ID_USER
from homeassistant.core import Context
from homeassistant.helpers import entity_registry as er
from homeassistant.util.dt import get_default_time_zone
from test_household import create, grant, say
from test_presence_sources import enable
from test_v021_devices import dialogue
from test_v021_sources import edit, start
from test_v022_arrival import CONSENT, QUESTION, fix

from custom_components.friday_local import console, habits, homecoming, recorder_rows
from custom_components.friday_local.access import identify
from custom_components.friday_local.model import Rejected

YESTERDAY = "Wann bin ich gestern nach Hause gekommen?"


async def test_live_guidance_and_rights(installed):
    hass, entry, owner = installed
    ask = dialogue(installed, "live-presence")
    assert "ausgeschaltet" in await ask("Bin ich gerade zuhause?")
    rt = await enable(hass, entry)
    actor = await identify(rt, Context(user_id=owner.id), None, None)
    assert "Benutzerzuordnung" in await ask("Bin ich denn jetzt daheim?")
    tracker = create(
        hass,
        "device_tracker",
        "gps_mobile",
        "Wanderer",
        value="home",
        attrs={"source_type": "gps", "gps_timestamp": time()},
    )
    attrs = {"source": tracker, "user_id": owner.id, "device_trackers": [tracker]}
    person = create(hass, "person", "live_owner", "Eigen", value="home", attrs=attrs, platform="person")
    await rt.catalog.rebuild()
    assert "HA-Person" in await ask("Bin ich gerade zuhause?")
    await grant(rt, owner.id, [person], "read_only")
    text = await ask("Kannst du mir sagen, ob ich gerade zu Hause bin?")
    assert "Leserechte" in text and "Tracker" in text and "Wanderer" not in text, text
    assert (await console.dashboard(rt, actor, owner))["presence_help"]["sources"] == []
    await grant(rt, owner.id, [tracker], "read_only")
    assert "Rolle" in await ask("Bin ich schon wieder zu Hause?")
    card = (await console.dashboard(rt, actor, owner))["presence_help"]
    assert card == {"reason": "role", "sources": [person, tracker]} and not rt.db.grants[person].role
    await grant(rt, owner.id, [person], "role", role="gps")
    assert "anwesend" in await ask("Bin ich aktuell anwesend?")
    hass.states.async_set(tracker, "home", {"source_type": "gps", "gps_timestamp": time() - 86400})
    assert "Frischefrist" in await ask("Bin ich gerade daheim?")
    hass.states.async_set(tracker, "home", {"source_type": "gps", "gps_timestamp": time()})
    assert "anwesend" in await ask("Bin ich zuhause?")
    hass.states.async_set("person.other", "home", {"user_id": "someone", "device_trackers": [tracker]})
    assert "anwesend" not in await ask("Bin ich gerade zuhause?")
    hass.states.async_remove("person.other")
    await grant(rt, owner.id, [tracker], "block")
    assert "anwesend" not in await ask("Bin ich gerade daheim?")
    assert not rt.provider.calls


async def test_live_conflicting_observations_and_unrelated_user(installed):
    h, entry, user = installed
    rt = await enable(h, entry)
    sources = [
        create(
            h,
            "device_tracker",
            "loc_" + state,
            "Standort",
            value=state,
            attrs={"source_type": "gps", "gps_timestamp": time()},
        )
        for state in ("home", "not_home")
    ]
    await rt.catalog.rebuild()
    for eid in sources:
        await grant(rt, user.id, [eid], "read_only")
        await grant(rt, user.id, [eid], "role", role="gps")
    line = "Bin ich gerade zu Hause?"
    assert "widersprechen" in await dialogue(installed)(line)
    peer = await h.auth.async_create_user("Else", group_ids=[GROUP_ID_USER])
    answer = (await say(h, entry, peer.id, line, "peer"))[0]
    assert all(t not in answer for t in ("anwesend", "widersprechen", "Standort"))
    assert not rt.provider.calls


@pytest.mark.parametrize(
    "line",
    [
        YESTERDAY,
        "Wann kam ich vorgestern heim?",
        "Wann bin ich heute nach Hause gekommen?",
        "Um wie viel Uhr bin ich gestern zuhause angekommen?",
        "Wann war meine Ankunft gestern?",
    ],
)
async def test_personal_opt_in_before_read(installed, line):
    h, entry, user = installed
    rt = entry.runtime_data
    ask = dialogue(installed)
    assert "Zustimmung" in await ask(line)
    await edit(rt, user, "analysis", CONSENT)
    assert "Benutzerzuordnung" in await ask(line)
    assert not rt.provider.calls


@pytest.mark.parametrize("installed", ["recorder"], indirect=True)
async def test_dated_returns_and_routine_are_distinct(installed):
    h, entry, user = installed
    rt = entry.runtime_data
    db = await start(h)
    day = datetime.now(get_default_time_zone()).replace(
        hour=0, minute=0, second=0, microsecond=0
    ) - timedelta(days=1)
    with patch.object(er, "utcnow", return_value=datetime.now(UTC) - timedelta(days=12)):
        registry = er.async_get(h)
        person = registry.async_get_or_create("person", "person", "me", original_name="Eigen").entity_id
        tracker = registry.async_get_or_create(
            "device_tracker", "mqtt", "walk", original_name="Wanderer"
        ).entity_id
    attrs = {"user_id": user.id, "device_trackers": [tracker], "source": tracker}
    for hour in (11, 18):
        t = day.replace(hour=hour, minute=7).timestamp()
        for state, stamp in [("not_home", t - 480), ("home", t)]:
            h.states.async_set(person, state, attrs, timestamp=stamp)
            h.states.async_set(
                tracker, state, {"source_type": "gps", "gps_timestamp": stamp}, timestamp=stamp
            )
    h.states.async_set(person, "home", attrs, force_update=True)
    h.states.async_set(tracker, "home", force_update=True)
    await db.async_block_till_done()
    await rt.catalog.rebuild()
    await edit(rt, user, "analysis", CONSENT)
    ask = dialogue(installed)
    assert "HA-Person" in await ask(YESTERDAY)
    await grant(rt, user.id, [person], "read_only")
    assert "Tracker" in await ask(YESTERDAY)
    await grant(rt, user.id, [tracker], "read_only")
    for question in (YESTERDAY, "Wann kam ich am " + day.strftime("%d.%m.%Y") + " heim?"):
        result = await ask(question)
        assert result.count("11:07") == 1 and result.count("18:07") == 1 and "Lücken" in result, result
    assert "mindestens 10" in await ask(QUESTION)
    assert "11:07" not in await ask("Wann bin ich gestern mit Paul nach Hause gekommen?")
    assert "11:07" not in await ask("Wann kam mein Nachbar gestern heim?")
    await edit(rt, user, "analysis", dict(CONSENT, excluded=[day.date().isoformat()]))
    assert "ausgeschlossen" in await ask(YESTERDAY)
    assert not rt.provider.calls and not rt.journal.data["prefs"][user.id].get("habits")


@pytest.mark.parametrize(
    "scenario", ["restore", "time", "gap", "nothing", "late", "cross", "stale", "wrong"]
)
def test_require_observed_return(monkeypatch, scenario):
    now = 1776300000
    away = fix(now - 480, "not_home")
    home = fix(now, "home")
    sets = {
        "restore": [away, fix(now, "home", restored=True)],
        "time": [away, SimpleNamespace(last_updated=home.last_updated, state="home", attributes={})],
        "gap": [fix(now - 86400, "not_home"), home],
        "nothing": [],
        "late": [away, fix(now + 500, "home")],
        "stale": [away, fix(now, "home", old=3600)],
        "wrong": [home, fix(now + 1, "not_home")],
    }
    sources = [("a", 1, "mqtt", 1800)]
    if scenario == "cross":
        sources.append(("b", 1, "mqtt", 1800))

    def rows(hass, key, *args):
        return sets[scenario] if scenario != "cross" else [away] if key == "a" else [home]

    monkeypatch.setattr(recorder_rows, "transitions", rows)
    with pytest.raises(Rejected, match="arrival_no_edge|arrival_conflict|arrival_evidence|history_empty"):
        homecoming.fetch(None, sources, now - 600, now + 120)


async def test_recheck_during_history_io(installed, monkeypatch):
    h, entry, user = installed
    rt = entry.runtime_data
    tracker = create(h, "device_tracker", "walk", "Weg", value="home", platform="mqtt")
    person = create(
        h,
        "person",
        "profile",
        "Eigen",
        platform="person",
        value="home",
        attrs={"user_id": user.id, "device_trackers": [tracker]},
    )
    await rt.catalog.rebuild()
    for key in (person, tracker):
        await grant(rt, user.id, [key], "read_only")
    await edit(rt, user, "analysis", CONSENT)
    queue = []

    def defer(*args):
        task = asyncio.get_running_loop().create_future()
        queue.append(task)
        return task

    monkeypatch.setattr(
        habits, "get_instance", lambda _: SimpleNamespace(entity_filter=None, async_add_executor_job=defer)
    )
    ask = dialogue(installed)
    future = asyncio.create_task(ask(YESTERDAY))
    async with asyncio.timeout(2):
        while not queue:
            await asyncio.sleep(0)
    await grant(rt, user.id, [tracker], "block")
    queue.pop().set_result({"moments": [time() - 86400], "truncated": False, "row_count": 2})
    text = await future
    assert "erfasst" not in text and ":" not in text, text
    assert not rt.provider.calls
