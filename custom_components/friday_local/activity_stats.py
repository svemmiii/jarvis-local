"""Pure, bounded Recorder statistics. Calendar dates follow HA, elapsed time follows UTC."""

from collections import defaultdict
from datetime import datetime, time, timedelta
from statistics import fmean, median, quantiles

from .model import Rejected

CLOCKS = {"arrival", "light", "first", "last_start"}


class Sparse(Rejected):
    def __init__(self, count, days, minimum=10):
        super().__init__("habits_sparse")
        self.count = count
        self.days = days
        self.minimum = minimum


def midnight(day, zone):
    return datetime.combine(day, time.min, tzinfo=zone).timestamp()


def interval_days(events, zone, cutoff, today, excluded, daytype):
    """Split known spans at local midnight. Only complete on/off pairs are episodes."""
    left, right = midnight(cutoff, zone), midnight(today, zone)
    known, active = defaultdict(float), defaultdict(float)
    starts, episodes = defaultdict(list), defaultdict(list)
    previous = started = None
    for ix, (stamp, status) in enumerate(events):
        if stamp > right:
            break
        # A sample preceding the window sets the initial state, never an inferred edge.
        if stamp >= left and status != previous:
            if previous == "off" and status == "on" and stamp < right:
                started = stamp
                local = datetime.fromtimestamp(stamp, zone)
                starts[local.date()].append(local.hour * 60 + local.minute)
            else:
                if status == "off" and started is not None and stamp > started:
                    day = datetime.fromtimestamp(started, zone).date()
                    last = datetime.fromtimestamp(stamp - 0.000001, zone).date()
                    if not any(day <= skip <= last for skip in excluded):
                        episodes[day].append((stamp - started) / 60)
                started = None
        previous = status
        if status not in {"on", "off"}:
            continue
        begin = max(stamp, left)
        until = min(right, events[ix + 1][0]) if ix + 1 < len(events) else right
        while begin < until:
            day = datetime.fromtimestamp(begin, zone).date()
            stop = min(until, midnight(day + timedelta(days=1), zone))
            known[day] += stop - begin
            if status == "on":
                active[day] += stop - begin
            begin = stop
    valid = {}
    requested = missing = skipped = 0
    day = cutoff
    while day < today:
        following = day + timedelta(days=1)
        if (day.weekday() < 5) == (daytype == "weekday"):
            if day in excluded:
                skipped += 1
            else:
                length = midnight(following, zone) - midnight(day, zone)
                requested += length
                missing += length - known[day]
                if known[day] >= length * 0.95:
                    valid[day] = active[day] / 60
                else:
                    skipped += 1
        day = following
    return starts, episodes, valid, skipped, 100 * missing / requested if requested else 100


def unwrap_clock(values):
    """Unwrap across the largest clock gap, e.g. 23:55 and 00:05 are ten minutes apart."""
    clock = sorted(values)
    gaps = [((clock[(n + 1) % len(clock)] - x) % 1440, n) for n, x in enumerate(clock)]
    start = clock[(max(gaps)[1] + 1) % len(clock)]
    return sorted(x + 1440 if x < start else x for x in clock)


def statistic(events, category, zone, end, daytype, excluded, late=False, morning=False, window=30):
    """A descriptive result is not necessarily eligible to become a routine."""
    from datetime import date

    today = datetime.fromtimestamp(end, zone).date()
    cutoff = today - timedelta(days=window)
    omitted = {date.fromisoformat(x) for x in excluded}
    by_day = {}
    today_value = None
    extra = {}
    if category == "arrival":
        previous = None
        for stamp, status in events:
            if previous == "not_home" and status == "home" and stamp <= end:
                local = datetime.fromtimestamp(stamp, zone)
                day = local.date()
                if (
                    cutoff <= day <= today
                    and day not in omitted
                    and (day.weekday() < 5) == (daytype == "weekday")
                    and (not morning or local.hour < 12)
                ):
                    by_day.setdefault(day, [local.hour * 60 + local.minute])
            previous = status
        today_value = by_day.pop(today, None)
        days = len(by_day)
        skipped = (
            sum(
                ((cutoff + timedelta(days=i)).weekday() < 5) == (daytype == "weekday")
                for i in range(window)
            )
            - days
        )
    else:
        starts, episodes, valid, skipped, missing = interval_days(
            events, zone, cutoff, today, omitted, daytype
        )
        days = len(valid)
        extra["missing"] = round(missing, 3)
        if category == "duration":
            by_day = {d: episodes[d] for d in valid if episodes[d]}
            if valid:
                extra["daily"] = round(fmean(valid.values()), 3)
        elif category == "frequency":
            by_day = {d: [len(starts[d])] for d in valid}
        else:
            for day in valid:
                candidates = [m for m in starts[day] if not morning or m < 720]
                if candidates:
                    by_day[day] = [candidates[-1 if category == "last_start" else 0]]
            days = len(by_day)
    data = [x for values in by_day.values() for x in values]
    minimum = 10 if category == "arrival" else 5
    if len(by_day) < minimum:
        raise Sparse(len(data), len(by_day), minimum)
    data = unwrap_clock(data) if category in CLOCKS else sorted(data)
    center = median(data)
    lo, _, hi = quantiles(data, n=4, method="inclusive")
    mad = median(abs(x - center) for x in data)
    limit = max(10, center * 0.5) if category == "duration" else 90
    if category == "frequency":
        limit = max(2, center)
    scattered = (
        hi - lo > limit or mad > limit / 2 or any(b - a > limit / 2 for a, b in zip(data[1:-2], data[2:-1]))
    )
    if scattered and category == "arrival":
        raise Rejected("habits_scattered")
    if category not in CLOCKS:
        extra.update(mean=round(fmean(data), 3), minimum=round(data[0], 3), maximum=round(data[-1], 3))
    result = {
        "median": round(center) if category in CLOCKS else round(center, 3),
        "low": round(lo) if category in CLOCKS else round(lo, 3),
        "high": round(hi) if category in CLOCKS else round(hi, 3),
        "samples": len(data),
        "days": days,
        "sample_days": len(by_day),
        "excluded": skipped,
        "from": cutoff.isoformat(),
        "until": (today - timedelta(days=1)).isoformat(),
        "category": category,
        "daytype": daytype,
        "scattered": scattered,
        "learnable": not scattered and len(by_day) >= 10 and window <= 30,
        **extra,
    }
    if late:
        if not today_value:
            raise Rejected("habits_today")
        now_value = today_value[0]
        now_value += 1440 * round((center - now_value) / 1440)
        result["late"] = now_value - hi >= 60
    return result
