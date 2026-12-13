"""X03/X04/X12/X13. Real HA registrations, live revocation and kept slots."""

from homeassistant.core import Context
from homeassistant.helpers import entity_registry as er
from test_household import grant
from test_v020 import fixture_device
from test_v021_devices import dialogue
from test_v021_homes import converse

from custom_components.friday_local import console, people
from custom_components.friday_local.access import identify


async def household(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data
    rt.settings.update(everyday=True, adopt_existing=True, diagnostic_trace=True)
    phone, p = await fixture_device(hass, owner.id, "Quarz", "Phone", "71")
    tablet, t = await fixture_device(hass, owner.id, "Basalt", "Tablet", "39")
    await rt.catalog.rebuild()
    actor = await identify(rt, Context(user_id=owner.id), None, None)
    return rt, actor, phone, p, tablet, t, dialogue(installed, "mobile")


async def test_device_class_edits_preserve_person(installed):
    rt, actor, *_rest, ask = await household(installed)
    for noun in (
        "Tabbölet",
        "Tablöett",
        "Tabnlet",
        "Tanlet",
        "tabblet",
        "Talbet",
        "Tab let",
        "Tabllet",
        "Tabelt",
    ):
        q = "Wie voll ist mein " + noun + "?"
        result = await ask(q)
        assert "39" in result and "Basalt" in result, (q, result)
    assert "71" in await ask("wie voll sit mein handy")
    assert "39" in await ask("neinn, tabblet")
    assert "wird geladen" in await ask("Wird es geladen?")
    assert "71" in await ask("und wie vill Akku hat mein Hnady?")
    for text in (
        "sein Tabblet",
        "ihr Tanlet",
        "das Tabelt von Mara",
        "mein Handy oder ihr Tablet",
        "mein Tablet von Iris",
    ):
        result = await ask("Wie voll ist " + text + "?")
        assert "71" not in result and "39" not in result and "Basalt" not in result, result
    assert not rt.provider.calls


async def test_count_edits(installed):
    rt, actor, *_rest, ask = await household(installed)
    for q in [
        "Wievoele Sensoren kannst du lesen?",
        "Wie vill Sensoren darfst du lesen?",
        "Wieviele Sensroen sind lesbar?",
        "wie vieleSenSoren siehst du?",
        "Wie viel eSensoren kennst du?",
    ]:
        line = await ask(q)
        assert "2 Sensoren" in line and "2 Binärsensoren" in line, (q, line)
    assert not rt.provider.calls


async def test_local_preference_edits(installed):
    rt, actor, *_rest, ask = await household(installed)
    for q in ("merk die dass ich kurze antwoten möchte", "Merke dir, ich bevorzuge knappe Antowrten"):
        assert "Kurze Antworten" in await ask(q)
        assert not rt.journal.data["facts"]
        await ask("nein")
    await ask("merk die dass ich kurze antwoten möchte")
    assert "gespeichert" in await ask("ja")
    assert [r["type"] for r in rt.journal.data["facts"].values()] == ["short"]
    assert "Kurze Antworten" in await ask("Was hast du dir über mich gemerkt?")
    assert not rt.provider.calls


def add_sensor(hass, device, suffix, name, value, unit=None):
    entry = hass.config_entries.async_get_entry(device.config_entry_id)
    row = er.async_get(hass).async_get_or_create(
        "sensor",
        "mobile_app",
        device.name.lower() + "_" + suffix,
        original_name=name,
        config_entry=entry,
        device_id=device.id,
        unit_of_measurement=unit,
    )
    hass.states.async_set(row.entity_id, value, {"unit_of_measurement": unit})
    return row.entity_id


async def test_overview_selection_and_privacy(installed):
    h, entry, owner = installed
    rt, actor, phone, p, tablet, t, ask = await household(installed)
    dnd = add_sensor(h, phone, "do_not_disturb_sensor", "Fokus", "priority_only")
    steps = add_sensor(h, phone, "exercise", "Schritte", "5476", "steps")
    hidden = add_sensor(h, phone, "secret", "Vertraulicher Text", "niemals-ausgeben")
    await rt.catalog.rebuild()
    assert "freigegeben" in await ask("Ist Nicht stören bei meinem Handy an?")
    await grant(rt, owner.id, [dnd])
    await grant(rt, owner.id, [steps])
    for q in [
        "Was weißt du über mein Handy?",
        "Was kannst du über mein Smartphone erfahren?",
        "Welche Sensoren hat mein Telefon?",
    ]:
        line = await ask(q)
        assert all(w in line for w in ("Quarz", "Akku", "Lade", "Schritte", "Nicht stören")), (q, line)
        assert all(
            w not in line for w in ("Basalt", "71", "5476", "Vertraulicher", "niemals-ausgeben", hidden)
        )
    assert "geladen" in await ask("wird es geladen?")
    line = await ask("Zeige alle aktuellen Werte von meinem Handy")
    assert "71" in line and "5476" in line and "niemals" not in line, line
    assert "Priorität" in await ask("Was ist der DND Status meines Handys?")
    assert "5476" in await ask("Wie viele Schritte meldet mein Smartphone?")
    assert "Schritte" in (await console.dashboard(rt, actor, owner))["devices"][0]["roles"]["other"][0]
    await grant(rt, owner.id, [steps], "block")
    assert "Schritte" not in await ask("Was weißt du über mein Handy?")
    assert "5476" not in await ask("Wie viele Schritte meldet mein Smartphone?")
    er.async_get(h).async_update_entity(dnd, disabled_by=er.RegistryEntryDisabler.USER)
    await rt.catalog.rebuild()
    assert "deaktiviert" in await ask("DND auf meinem Smartphone?")
    assert "Quarz" in await converse(h, entry, owner, "en", "What do you know about my phone?", "en")
    assert "Basalt" in await converse(h, entry, owner, "en", "And my tablet?", "en")
    assert not rt.provider.calls


async def test_multiple_phones_and_expired_identity(installed):
    h, entry, owner = installed
    rt, actor, phone, p, tablet, t, ask = await household(installed)
    other, ids = await fixture_device(h, owner.id, "Sand", "Phone", "64")
    await rt.catalog.rebuild()
    q = "Was weißt du über mein Smartphone?"
    line = await ask(q)
    assert "Quarz" in line and "Sand" in line and "71" not in line and "64" not in line
    assert "Akkustand" in await ask("Sand")
    assert "64" in await ask("Wie voll ist es?")
    assert "71" in await ask("Wie voll ist mein Handy " + phone.id + "?")
    assert "71" not in await ask("Wie voll ist mein Handy " + "f" * 32 + "?")
    for device, expected in ((phone, "71"), (other, "64")):
        d = next(x for x in people.cards(rt, actor) if x["device"] == device.id)
        await people.choose(
            rt,
            actor,
            device.id,
            dict(identity=d["identity"], kind="phone", primary=True, notify=False),
            console.version(rt),
        )
        assert device.name in await ask(q)
        assert expected in await ask("Wie voll ist mein Handy?")
    h.states.async_set("person.stale", "home", {"user_id": "deleted-account", "device_trackers": [ids[-1]]})
    dashboard = await console.dashboard(rt, actor, owner)
    assert {"reason": "person_orphan"} in dashboard["device_issues"]
    assert "deleted-account" not in str(dashboard["device_issues"])
    assert "64" not in await ask("Wird es geladen?")
    assert "39" in await ask("Wie voll ist mein Tablet?")
    await ask("Wie viele Sensoren kennst du?")
    assert "Basalt" not in await ask("Wird es geladen?")
    assert not rt.provider.calls


async def test_owner_conflict_does_not_change_own_device(installed):
    h, entry, owner = installed
    rt, actor, phone, p, tablet, t, ask = await household(installed)
    from homeassistant.auth.const import GROUP_ID_USER

    other = await h.auth.async_create_user(owner.name, group_ids=[GROUP_ID_USER])
    h.states.async_set("person.alias", "home", {"user_id": other.id, "device_trackers": [p[-1]]})
    data = await console.dashboard(rt, actor, owner)
    assert {"reason": "owner_conflict"} in data["device_issues"]
    assert "Quarz" not in await ask("Was weißt du über mein Handy?")
    assert "39" in await ask("Wie voll ist mein Tablet?")
    h.states.async_set("person.alias", "home", {"user_id": owner.id, "device_trackers": [p[-1]]})
    assert "71" in await ask("Wie voll ist mein Handy?")
    assert "71" not in await converse(h, entry, other, "de", "Wie voll ist mein Handy?", "mobile")
    assert not rt.provider.calls
