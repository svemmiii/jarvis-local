"""X06, X07, X10, X11. Assert state, service arguments and ownership via HA Assist."""

from copy import deepcopy
from time import time
from unittest.mock import patch

import pytest
from homeassistant.components.media_player.const import MediaPlayerEntityFeature as Media
from test_household import create, grant
from test_v014 import lamp
from test_v022_levels import player

from custom_components.friday_local import plans
from custom_components.friday_local.model import Rejected
from custom_components.friday_local.schedule import new_reminder


@pytest.mark.parametrize(
    "utterance",
    (
        '"Schalte das Fensterlicht ein"',
        "„Mach das Fensterlicht an“",
        "»Fensterlicht einschalten«",
        "„Stelle einen Timer für fünf Minuten“",
        "„Schalte das Fensterlicht in acht Minuten ein“",
        "Bitte zitiere: Schalte Fensterlicht an",
        "Hat jemand gesagt, ich soll Fensterlicht anmachen?",
        "Müsste ich die Lampe in siebzehn Minuten einschalten?",
        "Was bedeutet es, wenn ich sage, mach das Fensterlicht an?",
        "Fensterlicht soll nur dann angehen, wenn ich da bin",
        "Soll das Fensterlicht in vier Minuten angehen?",
    ),
)
async def test_reported_request_is_not_executable(installed, utterance):
    rt, eid, calls, ask = await lamp(installed)
    rt.settings.update(everyday=True, jobs=True)
    await ask(utterance)
    await ask("Ja")
    assert not calls and not rt.db.jobs and not rt.planner.tasks


@pytest.mark.parametrize(
    "line",
    [
        "Erinnere mich nicht wenn ich nach Hause komme an den Anruf",
        "Erinnere mich wenn ich nach Hause komme lieber doch nicht",
        "Remind me when I get home only if I am alone",
        "Erinnere mich wenn ich nach Hause komme oder in zehn Minuten an Tee",
        "Erinnere mich in 15 Minuten wenn ich nach Hause komme an Tee",
        "Erinnere mich in 15 Minuten in einer Stunde an die Post",
        "Erinnere mich in 15 Minuten und 9 Stunden an etwas",
    ],
)
def test_one_reminder_trigger_only(line):
    from datetime import UTC

    from custom_components.friday_local.intents import clean

    with pytest.raises(Rejected):
        new_reminder(line, clean(line), UTC, time())


async def test_no_deferred_service_on_unclear_unit_or_duration(installed):
    rt, eid, calls, ask = await lamp(installed)
    rt.settings.update(everyday=True, jobs=True)
    for n, line in enumerate(
        (
            "Mach das Fensterlicht in zehn Minnuten an",
            "Schalte das Fensterlicht in acht Minunten ein",
            "Schalte das Fensterlicht in einer Minute und sieben Sekuden ein",
            "Schalte Fensterlicht in einer Minute und in neun Minuten an",
            "Lass das Fensterlicht für 1.5.2 Minuten laufen",
            "Schalte Fensterlicht in sieben Minutem aus",
            "Schalte Fensterlicht in zwölf Tagen und elf Sekunden ein",
            "Schalte Fensterlicht in 4? Minuten ein",
        )
    ):
        answer = await ask(line, f"invalid-{n}")
        await ask("Ja", f"invalid-{n}")
        assert not calls and not rt.planner.tasks and not rt.db.jobs, (line, answer)


async def test_polite_and_request_with_target(installed):
    rt, eid, log, ask = await lamp(installed)
    for line, service, parameters in (
        ("Wärst du so nett und würdest das Fensterlicht einschalten?", "turn_on", {}),
        ("Ich möchte das Fensterlicht auf 47 Prozent Helligkeit haben", "turn_on", {"brightness_pct": 47}),
        ("Die darf noch ein wenig dunkler werden", "turn_on", {"brightness_pct": 42}),
        ("Dreh das Fensterlicht auf halbe Helligkeit", "turn_on", {"brightness_pct": 50}),
        ("Ich brauche die maximale Helligkeit", "turn_on", {"brightness_pct": 100}),
        ("Knips sie gleich wieder aus", "turn_off", {}),
        ("Get the light in the Salon turned on", "turn_on", {}),
        ("Wiedder abschalten", "turn_off", {}),
    ):
        before = len(log)
        answer = await ask(line)
        assert len(log) == before + 1 and log[-1][:2] == (service, eid), (line, answer)
        assert log[-1][-1] == {"entity_id": eid, **parameters}
    assert not rt.provider.calls


async def test_media_step_requests_require_a_live_target(installed):
    rt, eid, log, ask = await player(installed, Media.VOLUME_STEP | Media.VOLUME_SET)
    for question in (
        "Mach den Fernseher lauter",
        "Geht das auch ein bisschen leiser?",
        "A little quieter again, thanks",
    ):
        n = len(log)
        answer = await ask(question)
        assert len(log) == n + 1 and log[-1][:2] == ("volume_down" if n else "volume_up", eid), answer
    await ask("Ist es jetzt leiser?")
    await ask("Warum geht das nicht noch leiser?")
    assert len(log) == 3 and not rt.provider.calls


@pytest.mark.parametrize(
    "command",
    [
        "Das Fensterlicht soll in acht Minuten angehen",
        "Kannst du das Fensterlicht nach acht Minuten einschalten?",
        "Würdest du in sieben Minuten und sechzig Sekunden das Fensterlicht anmachen?",
        "Could you turn the light in the Salon on in eight minutes?",
        "Das Fensterlicht soll nach sieben Minuten und sechzig Sekunden eingeschaltet werden",
    ],
)
async def test_delayed_request_and_followup(installed, command):
    rt, eid, calls, ask = await lamp(installed)
    before = time()
    answer = await ask(command)
    assert not calls and len(rt.planner.tasks) == 1, (command, answer)
    ((key, row),) = rt.planner.tasks.items()
    assert row["entity"] == eid and row["action"] == "on"
    assert before + 480 <= row["due"] <= time() + 480
    assert "storniert" in await ask("Jetzt die letzte Schaltung abbre chen")
    with patch.object(plans, "time", return_value=row["due"] + 1):
        await rt.planner.execute(key)
        await rt.planner.restore()
    assert not calls and not rt.planner.tasks
    assert rt.journal.data["receipts"][key]["status"] == "cancelled"


async def test_cancel_switch_is_not_a_timer_command(installed):
    rt, eid, calls, ask = await lamp(installed)
    rt.settings.update(everyday=True, jobs=True)
    await ask("Stelle einen Timer für 18 Minuten")
    before = deepcopy(rt.db.jobs)
    for cancel in (
        "Storniere den vorgemerkten Schaltauftrag",
        "Storneire die geplante Schaltung",
        "Den letzten Zeitauftrag loeschen",
        "Lass das Licht aus und brich den Plan ab",
    ):
        await ask("Schalte Fensterlicht in 18 Minuten ein")
        assert len(rt.planner.tasks) == 1
        assert "storniert" in await ask(cancel), cancel
        assert not rt.planner.tasks and not calls and rt.db.jobs == before


async def test_never_cancel_wrong_target_or_revive_plan(installed):
    h, entry, user = installed
    rt, eid, calls, ask = await lamp(installed)
    other = create(h, "light", "amber", "Bogenlicht", "Werkraum")
    await rt.catalog.rebuild()
    await grant(rt, user.id, [other], "control")
    for n, cancel in enumerate(
        (
            "Lass das Bogenlicht aus und brich den Plan ab",
            "Lass den Fernseher aus und brich den Plan ab",
            "Lass die Lampe an und brich den Plan ab",
            "Stonriere den Auftrag lieber nicht",
            "Kann ich den Plan löschen?",
            "Lass das Licht aus und brich den Plan ab?",
        )
    ):
        cid = f"plan-{n}"
        if not rt.planner.tasks:
            await ask("Schalte Fensterlicht in neun Minuten ein", cid)
        else:
            await ask("Zeige meine Pläne", cid)
        before = deepcopy(rt.planner.tasks)
        await ask(cancel, cid)
        await ask("Ja", cid)
        assert before and before == rt.planner.tasks and not calls, cancel


async def test_timer_creation_control_and_collection(installed):
    rt, eid, calls, ask = await lamp(installed)
    rt.settings.update(everyday=True, jobs=True)
    start = time()
    line = await ask("Würdest du mir einen Timer über eine halbe Stunde erstlelen?")
    assert len(rt.db.jobs) == 1, line
    ((key, job),) = rt.db.jobs.items()
    assert start + 1800 <= job["due"] <= time() + 1800
    await ask("Meinen Timer jetzt anahlt en")
    assert rt.db.jobs[key]["status"] == "active"
    await ask("Den Timer jetzt pausierren")
    assert rt.db.jobs[key]["status"] == "paused"
    await ask("Timer fortsetzen")
    assert rt.db.jobs[key]["status"] == "active"
    assert "30" in await ask("Wie viele Minutten hat der Timer noch?")
    assert not calls and not rt.planner.tasks and not rt.provider.calls


@pytest.mark.parametrize(
    "line",
    [
        "Schalte das Fensterlicht in acht Minutten ein",
        "Schalte das Fensterlicht in elf Sek unden aus",
        "Erinnere mich in 3 Minuten und 29 Sekuden an die Pause",
        "Timer für vierzehn Minutne",
        "Stell das Fensterlicht auf 61 Przoent",
        "Dimme das Fensterlicht auf 3700 Kelivn",
        "Turn the light on after nine secnods",
    ],
)
async def test_unit_typos_demand_new_request(installed, line):
    rt, eid, calls, ask = await lamp(installed)
    rt.settings.update(everyday=True, jobs=True, local_url="http://127.0.0.1", local_model="demo")
    answer = await ask(line)
    assert "Einheit" in answer and "nichts ausgeführt" in answer, answer
    await ask("Ja")
    assert not calls and not rt.planner.tasks and not rt.db.jobs and not rt.provider.calls


async def test_negated_arrival_never_enters_delivery_queue(installed):
    from test_v020 import fixture_device

    h, entry, user = installed
    rt, eid, calls, ask = await lamp(installed)
    await fixture_device(h, user.id, "Rubin", "Phone", "49")
    await rt.catalog.rebuild()
    rt.settings.update(
        everyday=True,
        adopt_existing=True,
        jobs=True,
        private_notify="mobile_app_rubin",
        presence_enabled=True,
    )

    async def transport(call):
        raise AssertionError("no notification before actual arrival")

    h.services.async_register("notify", "mobile_app_rubin", transport)
    for line in (
        "Erinnere mich nicht wenn ich nach Hause komme an Werkzeug",
        "Erinnere mich wenn ich nach Hause komme nicht an das Paket",
        "Erinnere mich morgen um 8 Uhr wenn ich nach Hause komme an Socken",
        "Erinnere mich in 14 Minuten oder in 30 Minuten an Kleidung",
    ):
        await ask(line)
        await ask("ja")
        assert not calls and not rt.planner.tasks and not rt.db.jobs, line
    answer = await ask("Erinnere mich bitte wenn ich nach Hause komme an meinen Schal")
    assert len(rt.db.jobs) == 1, answer
    (row,) = rt.db.jobs.values()
    assert row["name"] == "meinen Schal" and row["status"] == "arrival" and row["due"] is None


@pytest.mark.parametrize(
    "negative",
    [
        "n icht",
        "ni cht",
        "nic ht",
        "nich t",
        "nie mals",
        "n i cht",
        "ke inesfalls",
        "n o t",
        "ne ver",
        "d ont",
    ],
)
async def test_split_negation_is_a_veto(installed, negative):
    from unittest.mock import AsyncMock

    rt, eid, calls, ask = await lamp(installed)
    rt.settings.update(local_url="http://127.0.0.1", local_model="demo", jobs=True)
    rt.provider.request = AsyncMock(side_effect=AssertionError("unexpected proposal"))
    answer = await ask(f"Schalte Fensterlicht {negative} ein")
    assert answer == rt.messages("de").say("uncertain_negation"), answer
    await ask("Ja")
    assert not calls and not rt.planner.tasks and not rt.db.jobs
    rt.provider.request.assert_not_awaited()
