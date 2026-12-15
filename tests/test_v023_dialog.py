"""R23-02/03/08/09/10. Public HA conversation path with synthetic devices and local jobs."""

from copy import deepcopy
from time import monotonic, time

import pytest
from homeassistant.components.media_player.const import MediaPlayerEntityFeature as Media
from test_household import create, grant
from test_v014 import lamp
from test_v022_job_dialog import pair
from test_v022_unit_dialog import session


async def lit(installed):
    rt, eid, calls, ask = await lamp(installed)
    await ask("Schalte das Fensterlicht ein")
    h = rt.hass
    h.states.async_set(
        eid,
        "on",
        {
            **h.states.get(eid).attributes,
            "brightness": 204,
            "color_mode": "color_temp",
            "color_temp_kelvin": 3860,
        },
    )
    calls.clear()
    return rt, eid, calls, ask


@pytest.mark.parametrize(
    ("line", "expected"),
    [
        ("Mach sie soll hell es geht", 100),
        ("Mach sie so hell wie möglich", 100),
        ("Die blendet mich, mach sie was dunkler", 75),
        ("Mach sie halb so hell", 40),
        ("Mach sie auf die Hälfte", 50),
    ],
)
async def test_relative_change(installed, line, expected):
    rt, eid, calls, ask = await lit(installed)
    answer = await ask(line)
    assert len(calls) == 1 and calls[0][1] == eid and calls[0][-1]["brightness_pct"] == expected, answer
    assert not rt.provider.calls


@pytest.mark.parametrize(
    "line", ["Wie warm ist sie?", "Wie warm leuchtet das Fensterlicht?", "Und wie warm ist die Lampe?"]
)
async def test_lamp_measurement(installed, line):
    rt, eid, calls, ask = await lamp(installed)
    h = rt.hass
    temp = create(h, "sensor", "sample", "Raumwert", "Salon", "temperature", "°C", "23.1")
    await rt.catalog.rebuild()
    await grant(rt, installed[2].id, [temp])
    await ask("Schalte das Fensterlicht ein")
    attrs = {**h.states.get(eid).attributes, "brightness": 204, "color_temp_kelvin": 3860}
    h.states.async_set(eid, "on", {**attrs, "color_mode": "color_temp"})
    assert "80" in await ask("Wie hell ist sie gerade?")
    answer = await ask(line)
    assert "3860" in answer and "Kelvin" in answer and "°C" not in answer, answer
    for status, mode in (("on", "rgb"), ("on", None), ("off", "color_temp"), ("unavailable", "color_temp")):
        h.states.async_set(eid, status, {**attrs, "color_mode": mode})
        answer = await ask(line)
        assert not any(token in answer for token in ("3860", "°C", "23,1")), answer
    assert len(calls) == 1 and not rt.provider.calls


async def test_titled_timer_after_duration(installed):
    rt, calls, ask = await pair(installed, ())
    start = time()
    answer = await ask("Stelle einen Timer für zwei Minuten für meine Fußpflege")
    assert len(rt.db.jobs) == 1, answer
    ((key, row),) = rt.db.jobs.items()
    assert row["name"] == "Fußpflege" and start + 119 < row["due"] <= time() + 120, row
    assert "Minute" in await ask("Wieviel Zeit hab ich noch?")
    assert "Minute" in await ask("Ist gerade kein Timer aktiv oder wie?")
    assert "Minute" in await ask("Pausier ihn")
    assert rt.db.jobs[key]["status"] == "paused"
    result = await ask("Ich brauch den ned mehr, lösch den bitte")
    assert not rt.db.jobs and rt.journal.data["receipts"][key]["status"] == "cancelled", result
    assert not calls and not rt.provider.calls


@pytest.mark.parametrize("answer", ["Timer 2", "den Timer 2", "Nummer 2"])
async def test_typed_selection(installed, answer):
    rt, calls, ask = await pair(installed)
    one, two = rt.db.jobs
    original = deepcopy(rt.db.jobs)
    await ask("Pausiere den Timer")
    out = await ask(answer)
    assert (
        list(rt.db.jobs) == [one, two]
        and rt.db.jobs[one] == original[one]
        and rt.db.jobs[two]["status"] == "paused"
    ), out
    assert not session(installed).pending and not calls and not rt.provider.calls


@pytest.mark.parametrize("answer", ["Beide", "Alle", "Brich alle ab", "Brich sämtliche Timer ab"])
async def test_cancel_set(installed, answer):
    rt, calls, ask = await pair(installed)
    await ask("Pausiere den Brot Timer")
    original = deepcopy(rt.db.jobs)
    if "sämtliche" not in answer:
        await ask("Brich den Timer ab")
        assert session(installed).pending["type"] == "job_choice"
    out = await ask(answer)
    assert not rt.db.jobs and "2" in out, out
    receipts = rt.journal.data["receipts"]
    assert set(receipts) == set(original) and all(rec["status"] == "cancelled" for rec in receipts.values())
    await ask("Ja")
    assert not rt.db.jobs and not calls and not rt.provider.calls


async def test_keep_and_withdraw(installed):
    rt, calls, ask = await pair(installed, ())
    await ask("Stelle einen Timer für 6 Minuten")
    original = deepcopy(rt.db.jobs)
    answer = await ask("Brich den Timer nicht ab")
    assert rt.db.jobs == original and "unverändert" in answer, answer
    answer = await ask("Pausier ihn")
    assert next(iter(rt.db.jobs.values()))["status"] == "paused", answer
    answer = await ask("Ich brauche ihn nicht mehr, lösche ihn bitte")
    assert not rt.db.jobs and not calls, answer


async def test_numeric_repair_needs_bound_reply(installed):
    rt, calls, ask = await pair(installed, ("Tee",))
    ((key, before),) = deepcopy(rt.db.jobs).items()
    answer = await ask("Mach ihn zweit Minuten länger")
    assert "Tee" in answer and "Minuten" in answer and rt.db.jobs[key] == before, answer
    assert monotonic() < session(installed).pending["expires"] <= monotonic() + 30
    await ask("Ja")
    assert rt.db.jobs[key] == before
    answer = await ask("Zwei Minuten")
    assert len(rt.db.jobs) == 1 and abs(rt.db.jobs[key]["due"] - before["due"] - 120) < 1, answer
    assert not calls and not rt.provider.calls


async def tv(installed, level, reply):
    rt, _, log, ask = await lamp(installed)
    h = rt.hass
    eid = create(
        h,
        "media_player",
        "panel",
        "Panorama",
        "Salon",
        "tv",
        value="playing",
        attrs={"supported_features": Media.VOLUME_STEP, "volume_level": level},
    )
    await rt.catalog.rebuild()
    await grant(rt, installed[2].id, [eid], "control")
    rt.settings.update(confirmation_seconds=0.07, diagnostic_trace=True)

    async def device(call):
        log.append((call.service, call.data["entity_id"]))
        h.states.async_set(
            eid, "playing", {**h.states.get(eid).attributes, "volume_level": reply}, context=call.context
        )

    for service in ["volume_up", "volume_down"]:
        h.services.async_register("media_player", service, device)
    return rt, eid, log, ask


@pytest.mark.parametrize(
    ("level", "reply", "word", "service", "confirmed"),
    [
        (0, 0, "leiser", "volume_down", False),
        (1, 1, "lauter", "volume_up", False),
        (None, 0.6, "lauter", "volume_up", False),
        (0.3, None, "leiser", "volume_down", False),
        (0.7, 0.65, "leiser", "volume_down", True),
        (0.4, 0.6, "leiser", "volume_down", False),
    ],
)
async def test_native_tv_step(installed, level, reply, word, service, confirmed):
    rt, eid, calls, ask = await tv(installed, level, reply)
    out = await ask("Mach den Fernseher etwas " + word)
    assert calls == [(service, eid)], out
    assert ("nicht bestätigt" not in out) == confirmed, out
    assert rt.traces[-1][1]["sent"] == 1 and rt.traces[-1][1]["confirmed"] == int(confirmed)
    if not confirmed:
        answer = await ask("Okay und wieder leiser?")
        assert calls == [(service, eid), ("volume_down", eid)], answer
    await ask("Ja")
    assert len(calls) == (1 if confirmed else 2) and not rt.provider.calls


@pytest.mark.parametrize(
    "line",
    [
        "Brich den Timer nicht ab",
        "Ich brauche ihn nicht mehr",
        "Ich brauch den ned mehr, lösch ihn nicht",
        "Ich brauch den ned mehr, lösch den bitte?",
        "Lösch den Timer nicht",
        "Ich brauche ihn nicht, brich den Timer nciht ab",
        "Lösche ihn nur wenn das Licht an ist",
        "Ich brauche ihn nicht, lösche ihn und schalte das Licht ein",
        "Ich brauch ihn net mehr, lösch den anderen",
    ],
)
async def test_negative_or_ambiguous_never_cancels(installed, line):
    rt, calls, ask = await pair(installed, ())
    await ask("Timer für 90 Sekunden")
    assert len(rt.db.jobs) == 1
    original = deepcopy(rt.db.jobs)
    await ask(line)
    await ask("Ja")
    assert rt.db.jobs == original and not calls and not rt.journal.data["receipts"]


@pytest.mark.parametrize(
    "change",
    [
        "expire",
        "mutate",
        "due",
        "revoke",
        "claim",
        "new",
        "other",
        "receipt",
        "duplicate",
        "signed",
        "quote",
        "update_after_encode",
    ],
)
async def test_batch_is_bounded(installed, change, monkeypatch):
    from uuid import uuid4

    rt, calls, ask = await pair(installed, ("Brot", "Brot"))
    ids = set(rt.db.jobs)
    key = next(iter(ids))
    if change == "receipt":
        from test_v022_reminder_dialog import inbox

        _, sent, notify, _ = await inbox(installed)
        await notify("Erinnere mich in 15 Minuten an den Brief", "extra")
        assert not sent
        assert any(j["kind"] == "reminder" for j in rt.db.jobs.values())
    if change == "other":
        async with rt.db.lock:
            stranger = uuid4().hex
            await rt.db.commit(
                jobs={
                    **rt.db.jobs,
                    uuid4().hex: {**rt.db.jobs[key], "owner": stranger, "service_user": stranger},
                }
            )
    await ask("Brich den Timer ab")
    slot = session(installed).pending
    assert slot["type"] == "job_choice"
    answer = "Beide"
    if change == "expire":
        slot["expires"] = monotonic() - 1
    if change == "mutate":
        await ask("Pausiere den Timer", "other")
        await ask("2", "other")
        assert any(j["status"] == "paused" for j in rt.db.jobs.values())
    if change == "due":
        rt.scheduler.clocks[key] = (rt.db.jobs[key]["due"], monotonic() - 1)
    if change == "revoke":
        rt.settings["owner_timer"] = False
    if change == "claim":
        async with rt.db.lock:
            await rt.db.commit(
                jobs={**rt.db.jobs, key: {**rt.db.jobs[key], "status": "uncertain", "ended": time()}}
            )
    if change == "new":
        await ask("Stelle einen Timer namens Suppe für zehn Minuten", "other")
        assert len(rt.db.jobs) == 3
    if change == "signed":
        answer = "Timer -2"
    if change == "quote":
        answer = "„Alle“"
    if change == "update_after_encode":
        original_executor = rt.hass.async_add_executor_job

        async def change_after_encode(fn, *args):
            result = await original_executor(fn, *args)
            if getattr(fn, "__name__", None) == "encode_snapshot":
                rt.settings["owner_timer"] = False
            return result

        monkeypatch.setattr(rt.hass, "async_add_executor_job", change_after_encode)
    before = deepcopy(rt.db.jobs)
    await ask(answer)
    if change == "duplicate":
        await ask(answer)
    removed = ids if change in {"new", "other", "receipt", "duplicate"} else set()
    assert rt.db.jobs == {k: j for k, j in before.items() if k not in removed}
    assert set(rt.journal.data["receipts"]) == removed
    assert not calls and not rt.provider.calls


@pytest.mark.parametrize("recovery", ["no", "slot", "changed", "deleted", "invalid", "purpose"])
async def test_duration_repair_cannot_rebind(installed, recovery):
    rt, calls, ask = await pair(installed, ("Suppe",))
    await ask("Mach ihn zweit Minuten kürzer")
    slot = session(installed).pending
    assert slot["type"] == "job_duration"
    if recovery == "no":
        await ask("Nein")
    if recovery == "slot":
        slot["expires"] = monotonic() - 1
    if recovery == "changed":
        await ask("Pausiere den Timer", "other")
    if recovery == "deleted":
        await ask("Beende den Timer", "other")
        await ask("Stelle einen Timer namens Suppe für 6 Minuten", "other")
    before = deepcopy(rt.db.jobs)
    await ask({"invalid": "-2 Minuten", "purpose": "zwei Stunden"}.get(recovery, "2 Minuten"))
    assert rt.db.jobs == before and not calls


@pytest.mark.parametrize("list_first", [False, True])
async def test_retract_delayed_plan(installed, list_first):
    from unittest.mock import patch

    from custom_components.friday_local import plans

    rt, _, calls, ask = await lamp(installed)
    await ask("Schalte das Fensterlicht in acht Minuten ein")
    ((key, job),) = rt.planner.tasks.items()
    if list_first:
        await ask("Ist noch etwas geplant?")
    result = await ask("Okay ne lass das doch")
    assert not rt.planner.tasks and rt.journal.data["receipts"][key]["status"] == "cancelled", result
    with patch.object(plans, "time", return_value=job["due"] + 2):
        await rt.planner.execute(key)
        await rt.planner.restore()
        await rt.hass.async_block_till_done()
    assert not calls and not rt.provider.calls


async def test_class_target_among_others_and_invalidated_followup(installed):
    rt, eid, calls, ask = await tv(installed, 0, 0)
    h = rt.hass
    box = create(
        h,
        "media_player",
        "box",
        "Musikbox",
        "Salon",
        "speaker",
        value="playing",
        attrs={"supported_features": Media.VOLUME_STEP, "volume_level": 0.5},
    )
    await rt.catalog.rebuild()
    await grant(rt, installed[2].id, [box], "control")
    answer = await ask("Mach den Fernseher leiser")
    assert calls == [("volume_down", eid)], answer
    await grant(rt, installed[2].id, [eid], "block")
    await ask("Okay und wieder lauter?")
    await ask("Ja")
    assert len(calls) == 1


async def test_two_televisions_require_choice(installed):
    rt, eid, calls, ask = await tv(installed, 0, 0)
    h = rt.hass
    second = create(
        h,
        "media_player",
        "second",
        "Leinwand",
        "Salon",
        "tv",
        value="playing",
        attrs={"supported_features": Media.VOLUME_STEP, "volume_level": 0.5},
    )
    await rt.catalog.rebuild()
    await grant(rt, installed[2].id, [second], "control")
    answer = await ask("Mach den Fernseher leiser")
    assert not calls and "Panorama" in answer and "Leinwand" in answer, answer
    await ask("Panorama")
    assert calls == [("volume_down", eid)]


async def lights(installed):
    rt, _, calls, ask = await lamp(installed)
    h = rt.hass
    lights = [create(h, "light", f"bed_{i}", f"Lampe Bett {i}", "Salon") for i in [1, 2, 3, 4]]
    display = create(h, "light", "panel", "Tablet Bildschirm", "Salon", platform="browser_mod")
    await rt.catalog.rebuild()
    await grant(rt, installed[2].id, [*lights, display], "control")
    return rt, lights, display, calls, ask


@pytest.mark.parametrize("spelling", ["Lampe Bet 1", "Lampr Bett 1", "Lampe Betr 1"])
@pytest.mark.parametrize("pending", [False, True])
async def test_numeric_target_requires_confirmation(installed, spelling, pending):
    rt, ids, display, calls, ask = await lights(installed)
    if pending:
        answer = await ask("Schalte die Lampe im Salon ein")
        assert "Bildschirm" not in answer and "Lampe Bett 1" in answer and not calls, answer
        assert session(installed).pending["type"] == "select"
    answer = await ask(spelling if pending else f"Mach die {spelling} an")
    assert "Lampe Bett 1" in answer and "Lampe Bett 2" not in answer and not calls, answer
    assert session(installed).pending["type"] == "proposed_control"
    await ask("Ja")
    assert [row[:2] for row in calls] == [("turn_on", ids[0])]
    await ask("Ja")
    assert len(calls) == 1 and not rt.provider.calls


@pytest.mark.parametrize("answer", ["Nein", "Später", "Stopp", "Nein, Lampe Bett 3", "block", "expire"])
async def test_never_confirm_after_cancel(installed, answer):
    rt, ids, _, calls, ask = await lights(installed)
    await ask("Schalte die Lampe Bet 2 ein")
    slot = session(installed).pending
    assert slot.get("type") == "proposed_control"
    if answer == "block":
        await grant(rt, installed[2].id, [ids[1]], "block")
    elif answer == "expire":
        slot["expires"] = monotonic() - 1
    else:
        await ask(answer)
    await ask("Ja")
    assert not calls


@pytest.mark.parametrize(
    "label",
    [
        "Lampe Bet 7",
        "Lampe Bet 12",
        "Lampe Bet -2",
        "Lampe Bet 1,2",
        "Lampe Bet 2 oder 1",
        "Lampe Bet eins",
        "Lampe Bet 02",
    ],
)
async def test_never_correct_number(installed, label):
    _, _, _, calls, ask = await lights(installed)
    answer = await ask("Schalte die " + label + " ein")
    await ask("Ja")
    assert not calls, answer


async def test_whole_light_sequence(installed):
    rt, eid, calls, ask = await lit(installed)
    for line, field, target in [
        ("Mach sie soll hell es geht", "brightness_pct", 100),
        ("Die blendet, mach sie was dunkler", "brightness_pct", 95),
        ("Stell sie auf die Hälfte", "brightness_pct", 50),
        ("Kannst du sie etwas wärmer machen?", "color_temp_kelvin", 3695),
    ]:
        n = len(calls)
        result = await ask(line)
        assert len(calls) == n + 1 and calls[-1][1] == eid and calls[-1][-1][field] == target, result
    assert "50 %" in await ask("Wie hell ist sie gerade?")
    assert "3695" in await ask("Wie warm ist sie?")
    assert "3695" in await ask("Wie warm leuchtet das Fensterlicht?")
    result = await ask("Wieder aus")
    assert len(calls) == 5 and calls[-1][:2] == ("turn_off", eid), result
    assert not rt.provider.calls


@pytest.mark.parametrize("mode", ["rgb", "brightness", None])
async def test_do_not_compute_from_stale_kelvin(installed, mode):
    rt, eid, calls, ask = await lit(installed)
    h = rt.hass
    h.states.async_set(eid, "on", {**h.states.get(eid).attributes, "color_mode": mode})
    reply = await ask("Mach sie etwas wärmer")
    assert not calls and "3860" not in reply, reply
    h.services.async_remove("light", "turn_on")

    async def unchanged(call):
        calls.append(call)

    h.services.async_register("light", "turn_on", unchanged)
    rt.settings.update(confirmation_seconds=0.08, diagnostic_trace=True)
    reply = await ask("Stelle das Fensterlicht auf 3860 Kelvin")
    assert len(calls) == 1 and rt.traces[-1][1]["confirmed"] == 0 and "3860" not in reply, reply


@pytest.mark.parametrize(
    "line",
    [
        "Soll sie hell sein?",
        "Mach sie nicht halb so hell",
        "Mach sie soll hell es geht?",
        "Er sagt, mach sie soll hell es geht",
        "Die blendet, mach sie nicht dunkler",
        "„Mach sie halb so hell“",
        "Die blendet, mach sie „was dunkler“",
    ],
)
async def test_no_inferred_light_change(installed, line):
    _, _, calls, ask = await lit(installed)
    await ask(line)
    await ask("Ja")
    assert not calls


@pytest.mark.parametrize("verb", ["Brich", "Brisch"])
async def test_active_only_does_not_cancel_paused(installed, verb):
    rt, calls, ask = await pair(installed)
    await ask("Pausiere den Brot Timer")
    first, second = rt.db.jobs
    original = deepcopy(rt.db.jobs)
    out = await ask(verb + " alle Timer ab die noch laufen")
    if verb == "Brisch":
        assert "Reis" in out and "Brot" not in out and "abbrechen" in out and rt.db.jobs == original, out
        await ask("Ja")
        assert rt.db.jobs == original
        out = await ask("Alle")
    assert rt.db.jobs == {first: original[first]} and set(rt.journal.data["receipts"]) == {second}, out
    assert not calls and not rt.provider.calls


@pytest.mark.parametrize("op", ["Pausiere", "Beende"])
async def test_single_slot_permission_at_persistence(installed, op, monkeypatch):
    rt, calls, ask = await pair(installed)
    before = deepcopy(rt.db.jobs)
    await ask(op + " den Timer")
    original = rt.hass.async_add_executor_job

    async def revoke(fn, *args):
        result = await original(fn, *args)
        if getattr(fn, "__name__", None) == "encode_snapshot":
            rt.settings["owner_timer"] = False
        return result

    monkeypatch.setattr(rt.hass, "async_add_executor_job", revoke)
    await ask("Timer 2")
    assert rt.db.jobs == before and not rt.journal.data["receipts"] and not calls


async def test_no_second_alarm_while_repairing(installed):
    rt, calls, ask = await pair(installed, ("Gebäck",))
    ((key, original),) = deepcopy(rt.db.jobs).items()
    await ask("Mach ihn zwei Minuten länger")
    assert abs(rt.db.jobs[key]["due"] - original["due"] - 120) < 1
    await ask("Mach ihn eine Minute kürzer")
    assert abs(rt.db.jobs[key]["due"] - original["due"] - 60) < 1
    await ask("Pausier ihn")
    remaining = rt.db.jobs[key]["left"]
    assert rt.db.jobs[key]["status"] == "paused"
    await ask("Setze ihn fort")
    assert list(rt.db.jobs) == [key] and abs(rt.db.jobs[key]["due"] - time() - remaining) < 1
    assert not calls and not rt.provider.calls


async def test_pause_resume_all_explicit_choices(installed):
    rt, calls, ask = await pair(installed)
    for operation, reply, expected in [
        ("Pausiere den Timer", "beide", "paused"),
        ("Setze den Timer fort", "alle", "active"),
    ]:
        await ask(operation)
        result = await ask(reply)
        assert len(rt.db.jobs) == 2 and all(j["status"] == expected for j in rt.db.jobs.values()), result
    assert not calls and not rt.provider.calls and not rt.journal.data["receipts"]
