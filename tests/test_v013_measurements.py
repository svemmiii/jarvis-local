"""Real Assist, independently named indoor devices, grouped contacts and permissions."""

import json
from math import ceil
from time import perf_counter

from homeassistant.auth.const import GROUP_ID_USER
from test_household import create, grant, say
from test_v013_accounts import save


async def test_interval_comparisons_and_fresh_followups(installed):
    hass, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(diagnostic_trace=True)
    cases = [
        ("Raumluft Nord", "Atelier", "22"),
        ("Thermostat Ist", "Atelier", "22"),
        ("CO₂ Temperatur", "Atelier", "23.2"),
        ("Raumtemperatur", "Salon", "22.5"),
        ("Thermostat Ist", "Salon", "22.5"),
        ("Temperaturdifferenz", "Atelier", "41"),
        ("Taupunkt", "Atelier", "44"),
        ("GPU Temperatur", "Salon", "42"),
        ("Eco Temperatur", "Salon", "38"),
        ("Wetterstation", "Atelier", "39"),
        ("Temperatur", "Ruheraum", "21"),
        ("Isttemperatur", "Wohnmobil", "36"),
    ]
    sensors = [
        create(hass, "sensor", f"probe_{n}", name, room, "temperature", "°C", v)
        for n, (name, room, v) in enumerate(cases)
    ]
    humidity = create(hass, "sensor", "probe_h", "Relative Feuchte", "Salon", "humidity", "%", "64")
    humid_other = create(hass, "sensor", "probe_b", "Bodenfeuchte", "Salon", "humidity", "%", "94")
    await rt.catalog.rebuild()
    await grant(rt, user.id, [*sensors, humidity, humid_other])

    async def ask(text, cid=None):
        return await say(hass, entry, user.id, text, cid)

    def change(n, value):
        hass.states.async_set(
            sensors[n], value, {"device_class": "temperature", "unit_of_measurement": "°C"}
        )

    line, _ = await ask("Um wie viel Grad?")
    assert "beiden Räume" in line and "°C" not in line, line
    q = "Ist der Salon oder das Atelier wärmer?"
    line, cid = await ask(q)
    assert "Salon" in line and "22,5" in line and "Ruheraum" not in line, line
    line, cid = await ask("Um wie viel Grad?", cid)
    assert "0,5" in line and "23,2" not in line, line
    line, cid = await ask("Welche Sensoren hast du dafür verwendet?", cid)
    assert "23,2" in line and "Thermostat" in line and "Taupunkt" not in line, line
    change(3, "22.6")
    line, cid = await ask("Um wie viel Grad?", cid)
    assert "0,6" in line, line
    line, cid = await ask("Und wie feucht ist es dort?", cid)
    assert "64 %" in line and "94" not in line, line
    line, cid = await ask("Welcher Raum ist am wärmsten?")
    assert "Salon" in line and "22,6" in line, line
    line, cid = await ask("Und der kälteste?", cid)
    assert "Ruheraum" in line, line
    change(3, "22")
    line, cid = await ask(q)
    assert "gleich" in line.casefold(), line
    assert "Standort" in (await ask("Und wie feucht ist es dort?", cid))[0]
    two = create(hass, "sensor", "room_alt", "Raumluft Süd", "Atelier", "temperature", "°C", "22.2")
    await rt.catalog.rebuild()
    await grant(rt, user.id, [two])
    line, cid = await ask(q)
    assert "Rangfolge" in line and "22 bis 22,2" in line, line
    change(3, "22.5")
    line, cid = await ask(q)
    assert "Salon" in line, line
    line, cid = await ask("Um wie viel Grad?", cid)
    assert "0,3 bis 0,5" in line, line
    change(0, "24.5")
    line, cid = await ask(q)
    assert "Rangfolge" in line and "deutlich" in line, line
    await grant(rt, user.id, [sensors[1]], "role", role="temperature")
    line, cid = await ask(q)
    assert "Salon" in line and "22,5" in line and "24,5" not in line, line
    change(1, "unavailable")
    line, cid = await ask("Wie warm ist es im Atelier?")
    assert "24,5" in line and "ausgefallen" in line, line
    assert rt.provider.calls == 0


async def test_home_scope_and_contacts(installed):
    hass, entry, user = installed
    rt = entry.runtime_data
    rt.settings["diagnostic_trace"] = True
    cases = [
        ("CO₂", "Bibliothek", "619"),
        ("Messstation", "", "unavailable"),
        ("CO₂ Elternhaus", "Keller", "1111"),
        ("Trend", "Bibliothek", "999"),
        ("Außenwert", "Hof", "480"),
        ("Zweitstation", "", "1212"),
    ]
    ids = [
        create(hass, "sensor", f"carbon_{n}", name, area, "carbon_dioxide", "ppm", v)
        for n, (name, area, v) in enumerate(cases)
    ]
    group = create(
        hass, "binary_sensor", "aggregate", "Fenster allg.", "", "window", value="on", platform="group"
    )
    one = create(hass, "binary_sensor", "contact_1", "Fenster West", "Bibliothek", "window", value="on")
    two = create(hass, "binary_sensor", "contact_2", "Fenster Ost", "Bibliothek", "window", value="unknown")
    fake = create(
        hass,
        "binary_sensor",
        "thermo",
        "Thermostat Fenster offen erkannt",
        "Bibliothek",
        "window",
        value="on",
    )
    await rt.catalog.rebuild()
    await grant(rt, user.id, [*ids, group, fake])

    async def ask(q):
        return (await say(hass, entry, user.id, q))[0]

    q = "Wie hoch ist das CO₂ bei mir?"
    line = await ask(q)
    assert (
        "619 ppm" in line
        and len(line) < 90
        and not any(x in line for x in ["999", "1111", "480", "1212", "Messstation"])
    ), line
    excluded = rt.traces[-1][1]["excluded"]
    assert excluded["site"] and excluded["location_unknown"] == 2
    await grant(rt, user.id, [ids[0]], "revoke")
    assert "Standort" in await ask(q)
    windows = "Welche Fenster sind offen?"
    line = await ask(windows)
    assert "Mindestens ein Fenster" in line and "West" not in line, line
    await grant(rt, user.id, [one, two])
    line = await ask(windows)
    assert "Fenster West" in line and "allg" not in line and "Thermostat" not in line, line
    hass.states.async_set(one, "off")
    hass.states.async_set(group, "off")
    assert "fehlt" in await ask(windows)
    await grant(rt, user.id, [one, two], "revoke")
    assert "Sammelsensor" in await ask(windows)
    await grant(rt, user.id, [group], "revoke")
    assert "geschlossen" not in await ask(windows)
    assert rt.provider.calls == 0


async def test_battery_assignment_is_scoped(installed):
    hass, entry, user = installed
    account = await hass.auth.async_create_user("Account", group_ids=[GROUP_ID_USER])
    a = create(hass, "sensor", "charge_a", "Mobil A", "", "battery", "%", "49")
    b = create(hass, "sensor", "charge_b", "Mobil B", "", "battery", "%", "76")
    wrong = create(hass, "sensor", "watts", "Ladeleistung", "", "power", "W", "38")
    await entry.runtime_data.catalog.rebuild()
    await grant(entry.runtime_data, user.id, [a, b, wrong])

    async def select(phones):
        return await save(
            hass,
            entry,
            "profiles",
            {"edit_profile": account.id},
            {"read": True, "enabled": True, "phones": phones},
        )

    async def ask(who=account):
        return (await say(hass, entry, who.id, "Wie voll ist der Akku meines Handys?"))[0]

    rt = await select([a])
    assert "49 %" in await ask() and "49 %" not in await ask(user)
    await select([a, b])
    line = await ask()
    assert "Mobil A" in line and "Mobil B" in line and "?" in line, line
    await select([wrong])
    assert "38" not in await ask()
    await select([])
    assert "zugeordnet" in await ask()
    rt = await select([b])
    await grant(rt, user.id, [b], "block")
    assert "76" not in await ask() and rt.last_error == "read_grant_missing"


async def test_two_profiles_411_reads(installed):
    hass, entry, owner = installed
    accounts = [
        await hass.auth.async_create_user(f"Permitted {n}", group_ids=[GROUP_ID_USER]) for n in range(2)
    ]
    ids = [
        create(hass, "sensor", f"meter_{n}", f"Meter {n}", kind="power", unit="W", value="5")
        for n in range(410)
    ]
    ids.append(
        create(hass, "sensor", "home_co2", "CO2 Zuhause", kind="carbon_dioxide", unit="ppm", value="682")
    )
    await entry.runtime_data.catalog.rebuild()
    await grant(entry.runtime_data, owner.id, ids)
    await save(hass, entry, "profiles", {"profile_readers": [u.id for u in accounts]})
    rt = await save(hass, entry, "general", {"diagnostic_trace": True})
    times = []
    channels = {}
    for n in range(68):
        uid = accounts[n % 2].id
        then = perf_counter()
        line, channels[uid] = await say(
            hass, entry, uid, "Wie hoch ist das CO₂ in meiner Wohnung?", channels.get(uid)
        )
        times.append(1000 * (perf_counter() - then))
        assert "682" in line, line
        d = rt.traces[-1][1]
        assert (
            d["stored_read"] == d["effective_read"] == 411
            and d["effective_control"] == 0
            and d["profile"] == "personal"
        )
    for account, q in zip(accounts, ["Wieviele Entitäten kennst du?", "Wie viele Entitäten kennst du?"]):
        line, _ = await say(hass, entry, account.id, q)
        assert "411" in line and rt.traces[-1][1]["effective_control"] == 0, line
    assert len(rt.traces) == 64 and not rt.provider.calls
    p95 = sorted(times)[ceil(0.95 * len(times)) - 1]
    print(
        "Profiles", json.dumps({"read": 411, "accounts": 2, "p95_ms": round(p95, 2), "bytes": rt.db.bytes})
    )
    assert p95 < 250
