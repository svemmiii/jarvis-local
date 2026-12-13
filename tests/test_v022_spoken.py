"""Cross-check natural command forms through HA. Use new names, values and separate sessions."""

import pytest
from test_household import create, grant
from test_v014 import lamp
from test_v021_devices import dialogue
from test_v021_homes import converse
from test_v022_personal import household

from custom_components.friday_local.durations import seconds
from custom_components.friday_local.model import Rejected


async def test_manual_spelling_and_effects(installed):
    rt, eid, calls, ask = await lamp(installed)
    for line, service, extras in (
        ("Sc halte mir das Fensterlicht an", "turn_on", {}),
        ("Stellen Sie das Fensterlicht auf 29 Prozent", "turn_on", {"brightness_pct": 29}),
        ("Mach sie um zwölf Prozentpunkte heller", "turn_on", {"brightness_pct": 41}),
        ("Könntest du sie auf 63 % dimmen?", "turn_on", {"brightness_pct": 63}),
        ("Dimm sie mal um elf Prozentpunkte runter", "turn_on", {"brightness_pct": 52}),
        ("Jetzt noch ein klein wenig heller", "turn_on", {"brightness_pct": 57}),
        ("Knips sie doch aus", "turn_off", {}),
    ):
        n = len(calls)
        response = await ask(line)
        assert len(calls) == n + 1 and calls[-1][:2] == (service, eid), (line, response)
        assert calls[-1][3] == {"entity_id": eid, **extras}
    assert "ausgeschaltet" in await ask("Ist sie denn wirklich noch an?")
    assert len(calls) == 7 and not rt.provider.calls


async def test_no_repair_of_negation_or_bad_values(installed):
    rt, eid, calls, ask = await lamp(installed)
    for n, line in enumerate(
        (
            "Schallte Fensterlicht nciht ein",
            "Knips das Fensterlicht doch niemals an",
            "Mach mal das Fensterlicht auf –27 Prozent",
            "Schalte Fensterlicht an oder aus",
            "Schallte Fensterlicht morgen an",
            "Ist das Fensterlicht an?",
            "Kann ich das Fensterlicht ausschalten?",
            "Kannst du mir erklären wie man das Fensterlicht einschaltet?",
            "Schalte Fensterlicht ein wenn ich zu Hause bin",
            "Stell das Fensterlicht um 2,7 % heller",
            "Stell das Fensterlicht auf minus acht Prozent",
        )
    ):
        await ask(line, f"veto-{n}")
        await ask("Ja", f"veto-{n}")
        assert not calls and not rt.planner.tasks, line


async def test_preserve_registered_words(installed):
    h, entry, user = installed
    rt, eid, calls, ask = await lamp(installed)
    other = create(h, "light", "other", "Mal Fensterlicht", "Turm")
    await rt.catalog.rebuild()
    await grant(rt, user.id, [other], "control")
    await ask("Schalte Mal Fensterlicht an")
    assert len(calls) == 1 and calls[0][1] == other
    await grant(rt, user.id, [other], "block")
    await ask("Schalte Mal Fensterlicht aus")
    assert len(calls) == 1


async def test_metric_and_exact_revoke(installed):
    h, entry, user = installed
    rt = entry.runtime_data
    pair = [
        create(h, "sensor", name, area + " Temperatur", area, "temperature", "°C", temp)
        for name, area, temp in (("coil_one", "Atelier", "21"), ("coil_two", "Gewölbe", "17"))
    ]
    await rt.catalog.rebuild()
    await grant(rt, user.id, pair, "read_only")
    ask = dialogue(installed)
    assert "17" in await ask("Zeige die T emperatur im Gewölbe")
    assert "21" in await ask("Lufttemperatur im Atelier")
    assert "17" in await ask("Was meldet sensor.coil_two?")
    await grant(rt, user.id, [pair[1]], "block")
    for line in (
        "Temperatur von sensor.coil_two",
        "Temperatur von sensor.unknown_probe",
        "Wie warm ist sensor.coil_one oder sensor.coil_two?",
    ):
        reply = await ask(line)
        assert "21" not in reply and "17" not in reply, reply
    assert not rt.provider.calls


async def test_arithmetic_and_context(installed):
    h, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(language="auto")
    ask = dialogue(installed)
    assert "127" in await ask("Addiere 96 und 31")
    assert "126" in await ask("Kannst du 315 durch 2,5 teilen?")
    assert "469" in await ask("Was ergibt 67 mal sieben?")
    assert "4800" in await ask("Wandle achtzig Minuten in Sekunden um")
    assert "93600" in await ask("Mach das auch für 26 Stunden")
    assert "2760" in await converse(
        h, entry, user, "en", "Convert forty six minutes into seconds", "unit-test"
    )
    assert not rt.provider.calls and not rt.db.jobs and not rt.planner.tasks


async def test_mobiles_and_followup(installed):
    rt, actor, phone, p, tablet, t, ask = await household(installed)
    assert "71" in await ask("Wie viel Saft ist in meinem H andy?")
    assert "39" in await ask("Korrektur, mein Tablet statt Telefon")
    assert "Basalt" in await ask("Und wird es gerade gelaaden?")
    assert "71" in await ask("Wie hoch ist mein Handyakku?")
    for text in (
        "Meine Handys oder ihre Tablets",
        "Sein Smartphone statt meinem",
        "Ist es mein Handy oder das vom Nachbarn?",
    ):
        line = await ask(text)
        assert "71" not in line and "39" not in line, line


@pytest.mark.parametrize("sign", list("–—‐−±～＜－"))
def test_duration_signs(sign):
    with pytest.raises(Rejected):
        seconds("Timer für " + sign + "12 Minuten")


async def test_cancel_only_recent_timer(installed):
    rt, eid, calls, ask = await lamp(installed)
    rt.settings.update(everyday=True, jobs=True)
    await ask("Stelle einen Timer für neun Minuten")
    (first,) = rt.db.jobs
    await ask("Ich möchte einen Timer für 23 Minuten")
    second = next(k for k in rt.db.jobs if k != first)
    await ask("Lösch den Timer von eben")
    assert list(rt.db.jobs) == [first]
    assert rt.journal.data["receipts"][second]["status"] == "cancelled"
    await ask("Halte den Timer kurz an")
    assert rt.db.jobs[first]["status"] == "paused"
    await ask("Timer fortsetzen")
    assert rt.db.jobs[first]["status"] == "active"
    await ask("Lösch den Timer bitte nicht")
    assert first in rt.db.jobs
    assert not calls and not rt.planner.tasks


async def test_real_nouns_are_not_job_commands(installed):
    rt, eid, calls, ask = await lamp(installed)
    rt.settings.update(everyday=True, jobs=True)
    await ask("Mach mir bitte einen T imer für dreizehn Minuten")
    (key,) = rt.db.jobs
    for request in ("Stoppe den Tiger", "Lösch das Tier", "Pausiere den Turner", "Beende den Titel"):
        await ask(request)
        assert rt.db.jobs[key]["status"] == "active"
    assert not calls and not rt.planner.tasks


def test_repair_never_edits_message_or_label():
    from custom_components.friday_local.intents import clean
    from custom_components.friday_local.schedule import conversational_job

    for raw, known in (
        ("Lösche den Tmier", {"tmier"}),
        ("Erinnere mich in 4 Minuten an Tmier", set()),
        ("Stoppe den Tiger", set()),
        ("Lösche den Tier", set()),
    ):
        assert not conversational_job(raw, clean(raw), True, known)
