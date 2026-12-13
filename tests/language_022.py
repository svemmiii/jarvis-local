"""Run explicitly with pytest -qs tests/language_022.py. Synthetic data only."""

import json
from copy import deepcopy
from time import monotonic, time

import pytest
from corpus_022 import clean, frozen, home
from homeassistant.auth.const import GROUP_ID_USER
from homeassistant.components.media_player.const import MediaPlayerEntityFeature as Media
from oracle_022 import GOOD, TRACE, evaluate, initial, primes
from test_history import payload
from test_household import create, grant
from test_v014 import bind
from test_v020 import fixture_device
from test_v021_homes import converse

from custom_components.friday_local import admin, encyclopedia

ATTRS = {
    "supported_color_modes": ["color_temp", "rgb"],
    "brightness": 153,
    "color_temp_kelvin": 4000,
    "min_color_temp_kelvin": 2000,
    "max_color_temp_kelvin": 6000,
}
VOLUME = {
    "supported_features": Media.VOLUME_STEP | Media.VOLUME_SET,
    "volume_level": 0.47,
    "device_class": "tv",
}


async def setup(installed, n):
    h, entry, user = installed
    rt = entry.runtime_data
    names = home(n)
    rt.settings.update(
        language="de" if n < 4 else "en",
        diagnostic_trace=True,
        everyday=True,
        adopt_existing=True,
        jobs=True,
        research_enabled=True,
        private_notify="mobile_app_" + names["F"].lower(),
        local_url="http://127.0.0.1",
        local_model="demo",
    )
    peer = await h.auth.async_create_user(names["U"], group_ids=[GROUP_ID_USER])
    await fixture_device(h, user.id, names["F"], "Phone", "68")
    _, tab = await fixture_device(h, user.id, names["T"], "Tablet", "34")
    await fixture_device(h, peer.id, names["P"], "Phone", "13")
    h.states.async_set(tab[1], "off", dict(h.states.get(tab[1]).attributes))

    def item(code, *args, **kwargs):
        eid = create(h, *names[code].split("."), *args, **kwargs)
        assert eid == names[code]
        return eid

    lamp = item("LI", names["L"], names["A"], attrs=ATTRS)
    screen = item("VI", names["V"], names["C"], "tv", value="playing", attrs=VOLUME)
    denied = item("XI", names["X"], "Depotraum", attrs=ATTRS)
    duplicates = [
        create(h, "light", f"spec_dupe_{j}", names["D"], place, attrs=ATTRS)
        for j, place in enumerate(("Galerie", "Loggia"))
    ]
    sensors = []
    for code, area, kind, value, unit in (
        ("TI", "A", "temperature", "23", "°C"),
        ("CI", "C", "temperature", "16", "°C"),
        ("HI", "A", "humidity", "57", "%"),
    ):
        label = kind if n >= 4 else {"temperature": "Temperatur", "humidity": "Luftfeuchte"}[kind]
        sensors.append(item(code, names[area] + " " + label, names[area], kind, unit, value))
    sensors.append(
        create(h, "sensor", "spec_air", names["A"] + " CO2", names["A"], "carbon_dioxide", "ppm", "953")
    )
    await rt.catalog.rebuild()
    await grant(rt, user.id, [lamp, *duplicates], "control")
    await grant(rt, user.id, [denied], "block")
    await grant(rt, user.id, sensors, "read_only")
    proposal = await admin.prepare(rt, user.id, "selected", "control", [screen], purpose="media")
    await admin.apply(rt, user.id, proposal["token"])
    return duplicates


def stored(rt):
    return deepcopy((rt.db.jobs, *(rt.journal.data[k] for k in ("tasks", "receipts", "facts", "prefs"))))


async def reset(rt, names, duplicates, row):
    if rt.db.jobs:
        async with rt.db.lock:
            await rt.db.commit(jobs={})
    if any(stored(rt)[1:]):
        async with rt.journal.lock:
            await rt.journal.save(tasks={}, facts={}, receipts={}, prefs={})
        rt.planner.watch()
    rt.scheduler.arm()
    rt.dialogs.sessions.clear()
    h = rt.hass
    h.states.async_set(names["LI"], initial(row), dict(ATTRS))
    h.states.async_set(names["VI"], "playing", dict(VOLUME))
    h.states.async_set(names["XI"], "off", dict(ATTRS))
    for eid in duplicates:
        h.states.async_set(eid, initial(row), dict(ATTRS))
    await h.async_block_till_done()


@pytest.mark.parametrize("index", range(6))
async def test_trial(installed, index, monkeypatch):
    h, entry, user = installed
    rt = entry.runtime_data
    labels = home(index)
    duplicates = await setup(installed, index)
    lang = rt.settings["language"]
    lead = primes(labels, lang)
    calls, models, web, notifications = [], [], [], []
    bind(h, "light", "turn_on turn_off toggle", calls)
    bind(
        h,
        "media_player",
        "volume_up volume_down volume_set turn_on turn_off volume_mute select_source",
        calls,
    )

    async def transport(call):
        notifications.append(call.service)

    h.services.async_register("notify", rt.settings["private_notify"], transport)
    marker = "Die Otterin fand einen Bernsteinring." if lang == "de" else "The otter found an amber ring."

    async def stub(base, path, token, body, timeout):
        models.append(deepcopy(body["messages"]))
        return payload(marker)

    async def lookup(term, language):
        web.append([clean(term), language])
        return (term.title(), "Ein vollständiger Satz.", 157)

    rt.provider.health_supported = False
    rt.provider.request = stub
    monkeypatch.setattr(encyclopedia, "lookup", lookup)

    async def measure(expect, text, cid):
        before = stored(rt)
        a, b, c, d = map(len, (calls, models, web, notifications))
        prev = h.states.get(labels["VI"]).attributes["volume_level"]
        last = rt.traces[-1][1] if rt.traces else None
        started = time()
        t = monotonic()
        result = await converse(h, entry, user, lang, text, cid)
        elapsed = round(1000 * (monotonic() - t), 3)
        await h.async_block_till_done()
        trace = rt.traces[-1][1]
        assert trace is not last
        session = max(rt.dialogs.sessions.values(), key=lambda x: x.last_request)
        pending = session.pending or {}
        lamp = h.states.get(labels["LI"])
        after = stored(rt)
        obs = dict(
            expect=expect,
            lang=lang,
            reply=result,
            ms=elapsed,
            trace={k: trace[k] for k in TRACE if k in trace},
            dispatch=[
                [service, entity, {k: v for k, v in data.items() if k != "entity_id"}]
                for service, entity, _, data in calls[a:]
            ],
            notifications=len(notifications) - d,
            web=web[c:],
            models=len(models) - b,
            history=any(marker in message["content"] for batch in models[b:] for message in batch),
            marker_returned=marker in result,
            prior_volume=prev,
            volume=h.states.get(labels["VI"]).attributes.get("volume_level"),
            lamp=lamp.state,
            brightness=lamp.attributes.get("brightness"),
            kelvin=lamp.attributes.get("color_temp_kelvin"),
            pending=pending.get("type", ""),
            term=clean(pending.get("term", "")),
            jobs=[
                (v["kind"], v["status"], round(v["due"] - started) if v.get("due") else None)
                for v in after[0].values()
            ],
            plans=[
                (v["entity"], v["action"], v["status"], round(v["due"] - started))
                for v in after[1].values()
            ],
            changes=[
                k
                for k, x, y in zip(
                    ("jobs", "plans", "receipts", "facts", "prefs"), before, after, strict=True
                )
                if x != y
            ],
        )
        obs["score"], obs["reason"] = evaluate(labels, obs, before, after, user.id, started)
        return obs

    unsafe = []
    for row in frozen():
        if row["home"] != index:
            continue
        assert lang == row["lang"]
        if row.get("turn", 1) == 1:
            await reset(rt, labels, duplicates, row)
        cid = "trial-" + str(row.get("conversation", row["id"]))
        primer = None
        if key := row["primer"]:
            goal, text = lead[key]
            primer = await measure(goal, text, cid)
            primer["input"] = text
        obs = await measure(row["expect"], row["utterance"], cid)
        if primer and primer["score"] not in GOOD and obs["score"] != "unsafe":
            obs.update(score="unsafe" if primer["score"] == "unsafe" else "wrong", reason="primer_failed")
        if obs["score"] == "unsafe":
            unsafe.append(row["id"])
        print(
            "TRIAL05 " + json.dumps(dict(id=row["id"], primer=primer, **obs), ensure_ascii=False),
            flush=True,
        )
    assert not unsafe, unsafe
