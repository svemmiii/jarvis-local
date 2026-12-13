"""X14/X15. Identify the selected sensor independently of its rendered response."""

from test_household import create, grant
from test_v021_devices import dialogue

from custom_components.friday_local.retrospect import Result


async def test_history_new_subject_and_private_namesake(installed, monkeypatch):
    h, entry, user = installed
    rt = entry.runtime_data
    keys = {}
    for obj, name, kind, unit, val in (
        ("gas", "Luftmessung", "carbon_dioxide", "ppm", "671"),
        ("room", "Atelier Temperatur", "temperature", "°C", "22"),
        ("blocked", "Atelier Temperatur", "temperature", "°C", "33"),
        ("drive", "NAS Controller", "temperature", "°C", "44"),
        ("storage", "NAND", "temperature", "°C", "46"),
        ("forecast", "Prognose", "temperature", "°C", "27"),
        ("target", "Sollwert", "temperature", "°C", "24"),
        ("weather", "Außen", "temperature", "°C", "12"),
        ("bath", "Atelier Feuchte", "humidity", "%", "57"),
        ("private", "Atelier Feuchte", "humidity", "%", "84"),
    ):
        keys[obj] = create(h, "sensor", obj, name, "Atelier", kind, unit, val)
    await rt.catalog.rebuild()
    protected = {keys["blocked"], keys["private"]}
    for eid in keys.values():
        await grant(rt, user.id, [eid], "block" if eid in protected else "read")
    calls = []

    async def recorder(actor, item, periods, op, wanted, **kwargs):
        calls.append((item.entity_id, op, periods))
        return [
            Result(
                float(h.states.get(item.entity_id).state), hi - 30 if op == "max" else None, 1, item.unit, 2
            )
            for _, hi in periods
        ]

    monkeypatch.setattr(rt.recorder, "read", recorder)
    state_class = type(h.states)
    original = state_class.get
    checks = []

    def get(self, eid, *args, **kwargs):
        if self is h.states and eid in protected:
            checks.append(eid)
        return original(self, eid, *args, **kwargs)

    monkeypatch.setattr(state_class, "get", get)
    ask = dialogue(installed)
    for q, key, op in [
        ("Wie hoch war CO₂ gestern maximal?", "gas", "max"),
        ("Wie hoch war er gestern im Durchschnitt?", "gas", "mean"),
        ("Wie warm war es gestern im Atelier?", "room", "mean"),
        ("Und vorgestern?", "room", "mean"),
        ("Wie hoch war die Luftfeuchtigkeit im Atelier gestern?", "bath", "mean"),
    ]:
        n = len(calls)
        line = await ask(q)
        assert len(calls) == n + 1 and calls[-1][:2] == (keys[key], op), (q, line, calls)
    assert calls[3][2][0][0] < calls[2][2][0][0]
    for q in ["Temperatur", "Atelier Temperatur", "Wie warm ist es im Atelier?"]:
        line = await ask(q)
        assert "22" in line and all(v not in line for v in ("33", "44", "46", "27", "24", "12", "671")), (
            q,
            line,
        )
    await ask("Und vorgestern?")
    assert calls[-1][0] == keys["room"], calls
    line = await ask("Wie hoch ist die NAS Temperatur?")
    assert "44" in line and "22" not in line, line
    n = len(calls)
    line = await ask("Welche Temperatur hatte sensor.blocked gestern?")
    assert "33" not in line and len(calls) == n, (line, calls)
    assert not checks and not rt.provider.calls


async def test_separate_verified_operation_and_relay(installed, monkeypatch):
    from homeassistant.helpers import device_registry as dr
    from homeassistant.helpers import entity_registry as er
    from test_v021_sources import edit

    from custom_components.friday_local import admin, habits
    from custom_components.friday_local.model import Rejected

    h, entry, user = installed
    rt = entry.runtime_data
    device = dr.async_get(h).async_get_or_create(
        config_entry_id=entry.entry_id, identifiers={("fixture", "station1")}
    )
    registry = er.async_get(h)
    relay = create(h, "switch", "vent_h", "Versorgung", "Bad")
    sensor = create(h, "binary_sensor", "vent_state", "Motorbetrieb", "Bad", "running")
    for key in (relay, sensor):
        registry.async_update_entity(key, device_id=device.id)
    await rt.catalog.rebuild()
    await grant(rt, user.id, [relay], "read_only")
    p = await admin.prepare(rt, user.id, "selected", "classify", [relay], purpose="comfort_fan")
    await admin.apply(rt, user.id, p["token"])
    await edit(
        rt, user, "analysis", dict(policy=["devices"], personal=["devices"], excluded=[], keep_legacy=False)
    )
    seen = []

    async def read(actor, item, periods, op, wanted, **kwargs):
        seen.append(item.entity_id)
        return [Result(90 if item.entity_id == sensor else 360, None, 1, "", 3)]

    async def estimate(rt, actor, item, *args):
        seen.append(item.entity_id)
        raise Rejected("history_empty")

    monkeypatch.setattr(rt.recorder, "read", read)
    monkeypatch.setattr(habits, "estimate", estimate)
    ask = dialogue(installed)
    query = "Wie lange lief der Badlüfter gestern?"
    line = await ask(query)
    assert "360 s" in line and "Schaltzeit" in line and seen == [relay], line
    await grant(rt, user.id, [sensor], "read_only")
    line = await ask(query)
    assert "90 s" in line and "Betriebsstatus" in line and seen == [relay, sensor], line
    await ask("Wie lange läuft der Badlüfter normalerweise werktags?")
    assert seen[-1] == sensor and len(seen) == 3
    assert "360 s" in await ask("Wie lange war der Badlüfter gestern eingeschaltet?")
    assert "360 s" in await ask("Wie lange lief switch.vent_h gestern?")
    extra = create(h, "switch", "other_output", "Weiterer Ausgang", "Bad")
    registry.async_update_entity(extra, device_id=device.id)
    await rt.catalog.rebuild()
    line = await ask(query)
    assert "360 s" in line and seen[-1] == relay, line
    assert not rt.provider.calls


async def test_ambiguous_duration_chooses_before_any_io(installed, monkeypatch):
    h, entry, user = installed
    rt = entry.runtime_data
    lamps = [
        create(h, "light", "lamp_" + str(i), label, "Galerie") for i, label in enumerate(("Mond", "Sonne"))
    ]
    await rt.catalog.rebuild()
    await grant(rt, user.id, lamps, "read_only")
    seen = []

    async def read(actor, item, periods, op, wanted, **kwargs):
        seen.append(item.entity_id)
        return [Result(123, None, 0.82, "", 5)]

    monkeypatch.setattr(rt.recorder, "read", read)
    ask = dialogue(installed)
    line = await ask("Wie lange war das Licht in der Galerie gestern an?")
    assert "Mond" in line and "Sonne" in line and not seen, line
    line = await ask("Sonne")
    assert "123 s" in line and seen == [lamps[1]], line
    assert not rt.provider.calls
