"""X17. Reference totals use manually counted local minutes and exact boundary cases."""

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from custom_components.friday_local.activity_stats import Sparse, interval_days, statistic

ZONE = ZoneInfo("Europe/Berlin")


@pytest.mark.parametrize("start,minutes", [("2026-03-29", 1380), ("2026-10-25", 1500)])
def test_dst_and_coverage_threshold(start, minutes):
    dt = datetime.fromisoformat(start).replace(tzinfo=ZONE)
    day = dt.date()
    tomorrow = day + timedelta(days=1)

    def split(rows):
        return interval_days(rows, ZONE, day, tomorrow, set(), "weekend")

    rows = [(dt.timestamp() - 100, "on")]
    starts, episodes, days, excluded, missing = split(rows)
    assert days == {day: minutes} and not starts and not episodes and not excluded and not missing
    rows.append((dt.timestamp() + minutes * 57, "unknown"))
    assert split(rows)[2][day] == minutes * 0.95 and split(rows)[4] == 5
    rows[-1] = (rows[-1][0] - 1, "unknown")
    assert not split(rows)[2] and split(rows)[3] == 1 and split(rows)[4] > 5


def test_cross_midnight_and_gap():
    monday = datetime(2026, 3, 2, tzinfo=ZONE)
    first = monday.date()
    second = first + timedelta(days=1)
    stop = first + timedelta(days=2)
    raw = [
        (-60, "on"),
        (5, "off"),
        (60, "on"),
        (70, "unknown"),
        (80, "on"),
        (90, "off"),
        (1430, "on"),
        (1460, "off"),
        (1470, "on"),
        (1473, "on"),
        (1480, "off"),
        (2870, "on"),
        (2890, "off"),
    ]
    events = [(monday.timestamp() + 60 * m, s) for m, s in raw]
    starts, episodes, days, excluded, missing = interval_days(events, ZONE, first, stop, set(), "weekday")
    assert days == {first: 35, second: 40} and not excluded
    assert starts == {first: [60, 1430], second: [30, 1430]}
    assert episodes == {first: [30], second: [10]}
    assert missing == pytest.approx(1000 / 2880)
    _, episodes, days, skipped, _ = interval_days(events, ZONE, first, stop, {second}, "weekday")
    assert not episodes and days == {first: 35} and skipped == 1


def test_variable_episodes_include_proven_zero_days():
    # 28 calendar days include 20 weekdays. Ten logged runs, ten fully observed zero days.
    start = datetime(2026, 4, 6, tzinfo=ZONE)
    events = [(start.timestamp() - 300, "off")]
    for n, length in enumerate([1, 1, 2, 2, 4, 8, 20, 30, 60, 120]):
        t = (start + timedelta(days=n + n // 5 * 2, hours=6)).timestamp()
        events.extend([(t, "on"), (t + 60 * length, "off")])
    end = (start + timedelta(days=28)).timestamp()
    result = statistic(events, "duration", ZONE, end, "weekday", [], window=28)
    assert (result["days"], result["samples"], result["sample_days"]) == (20, 10, 10)
    assert (result["minimum"], result["low"], result["median"], result["high"], result["maximum"]) == (
        1,
        2,
        6,
        27.5,
        120,
    )
    assert result["mean"] == 24.8 and result["daily"] == 12.4
    assert result["scattered"] and not result["learnable"]
    counts = statistic(events, "frequency", ZONE, end, "weekday", [], window=28)
    assert counts["median"] == counts["mean"] == 0.5 and counts["days"] == 20
    with pytest.raises(Sparse):
        statistic(events[:9], "duration", ZONE, end, "weekday", [], window=28)


def test_period_and_start_choice():
    from custom_components.friday_local.habits import operation, period_days
    from custom_components.friday_local.model import Rejected

    assert period_days("in den vergangenen zwei wochen") == 14
    assert period_days("past 90 days") == 90
    for text in (
        "in den letzten monaten",
        "last 0 days",
        "letzten 100 tagen",
        "last 8 weeks and last 3 days",
    ):
        with pytest.raises(Rejected, match="routine_days"):
            period_days(text)
    assert operation("wann startet das licht zuletzt") == "last_start"
    assert operation("wann startet das licht") == "light"
    start = datetime(2026, 3, 2, tzinfo=ZONE)
    data = [(start.timestamp() - 300, "off")]
    for n in range(28):
        t = (start + timedelta(days=n, hours=6)).timestamp()
        data.extend([(t, "on"), (t + 1800, "off"), (t + 36000, "on"), (t + 36900, "off")])
    end = (start + timedelta(days=28)).timestamp()
    last = statistic(data, "last_start", ZONE, end, "weekday", [], window=28)
    assert last["median"] == 16 * 60 and last["learnable"]
    morning = statistic(data, "last_start", ZONE, end, "weekend", [], morning=True, window=28)
    assert morning["median"] == 360 and not morning["learnable"]
    assert statistic(data, "frequency", ZONE, end, "weekday", [], window=28)["mean"] == 2


@pytest.mark.parametrize("installed", ["recorder"], indirect=True)
async def test_relay_statistics_dialog_and_consent(installed):
    from datetime import UTC
    from unittest.mock import patch

    from homeassistant.helpers import entity_registry as er
    from homeassistant.util.dt import get_default_time_zone
    from test_household import create, grant
    from test_v021_sources import dialogue, edit, start

    from custom_components.friday_local import admin, habits

    h, entry, user = installed
    rt = entry.runtime_data
    db = await start(h)
    today = datetime.now(get_default_time_zone()).replace(hour=8, minute=0, second=0, microsecond=0)
    with patch.object(er, "utcnow", return_value=datetime.now(UTC) - timedelta(days=39)):
        lamp = create(h, "light", "panel_a", "Nord", "Flur")
        second = create(h, "light", "panel_b", "Süd", "Salon")
        fan = create(h, "switch", "vent", "Relais", "Bad")
    for n in range(31, 0, -1):
        instant = (today - timedelta(days=n)).timestamp()
        for eid, minutes in [(lamp, 9), (second, 22), (fan, 60 if n % 2 else 4)]:
            for delta, value in ((-5, "off"), (0, "on"), (minutes * 60, "off")):
                h.states.async_set(eid, value, timestamp=instant + delta)
    await db.async_block_till_done()
    await rt.catalog.rebuild()
    await grant(rt, user.id, [lamp, second, fan], "read_only")
    plan = await admin.prepare(rt, user.id, "selected", "classify", [fan], purpose="comfort_fan")
    await admin.apply(rt, user.id, plan["token"])
    consent = dict(policy=["devices"], personal=["devices"], excluded=[], keep_legacy=False)
    await edit(rt, user, "analysis", consent)
    ask = dialogue(installed)
    line = await ask("Wie lange lief das Flurlicht gestern?")
    assert "540 s" in line and "Süd" not in line, line
    line = await ask("Wie lange läuft der Badlüfter werktags in den letzten 28 Tagen?")
    assert (
        "32 min" in line
        and "20 gültige Tage" in line
        and "kein verlässliches" in line
        and "merken" not in line
    ), line
    line = await ask("Details")
    assert "Minimum 4 min" in line and "Maximum 60 min" in line and "95 %" in line, line
    await ask("Ja")
    assert not habits.own(rt, user.id).get("habits")
    line = await ask("Wie oft am Tag läuft der Badlüfter werktags?")
    assert "1 Mal" in line and "merken" in line, line
    assert "Relais" in await ask("Zeitraum?")
    assert "Wochenende" in await ask("Und am Wochenende?")
    assert "1 Mal" in await ask("Und werktags?")
    assert "1 Mal" in await ask("Und in den letzten vier Wochen?")
    assert "32 min" in await ask("Wie lange?")
    assert "1 Mal" in await ask("Wie oft am Tag?")
    await ask("Nein")
    line = await ask("Wann geht das Flurlicht normalerweise werktags an?")
    assert "08:00" in line and "merken" in line, line
    await edit(rt, user, "forget_habits", {})
    await ask("Ja")
    assert not habits.own(rt, user.id).get("habits")
    assert not rt.provider.calls


def test_recovery_is_observation_not_proof_of_switch():
    from custom_components.friday_local.retrospect import aggregate

    rows = [(0, "on", ""), (100, "unavailable", ""), (101, "off", ""), (103, "on", "")]
    off = aggregate(rows, 5, 111, "last", "", False)
    on = aggregate(rows, 5, 111, "last", "", True)
    assert not off.transition and off.stamp == 101 and on.transition and on.stamp == 103
    assert on.value == 103 and on.coverage == pytest.approx(105 / 106)


def test_large_window_compacts_only_counts():
    from json import dumps

    start = datetime(2026, 1, 1, tzinfo=ZONE)
    data = [(start.timestamp() - 300, "off")]
    for n in range(90):
        for hour in range(1, 23):
            stamp = (start + timedelta(days=n, hours=hour)).timestamp()
            data.extend([(stamp, "on"), (stamp + 120, "off")])
    result = statistic(
        data, "duration", ZONE, (start + timedelta(days=90)).timestamp(), "weekday", [], window=90
    )
    assert len(data) == 3961 and len(dumps(result)) < 1024
    assert result["samples"] == 64 * 22 and result["daily"] == 44 and result["median"] == 2
    assert not result["learnable"]
