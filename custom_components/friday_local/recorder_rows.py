"""One bounded read of changes with at most one preceding state. Recorder executor only."""

from datetime import UTC, datetime

from .model import Rejected


def transitions(hass, eid, created, start, end, budget):
    from homeassistant.components.recorder.history import state_changes_during_period

    if created <= 0 or created >= end:
        raise Rejected("history_empty")

    # HA's change query has open endpoints. Keep exactly-midnight changes in the
    # period and the immediately preceding state separate, including after a rename.
    def read(a, b, cap, back=False):
        states = state_changes_during_period(
            hass,
            datetime.fromtimestamp(a, UTC),
            datetime.fromtimestamp(b, UTC),
            entity_id=eid,
            descending=back,
            limit=cap,
            include_start_time_state=False,
        )
        return states.get(eid, [])

    prior = read(max(created, start - 30 * 86400) - 0.000001, start, 1, True) if created < start else []
    limit = budget - len(prior)
    samples = read(max(created, start) - 0.000001, end, limit + 1)
    if len(samples) > limit:
        raise Rejected("history_limit")
    return [s for s in (*prior, *samples) if s.last_updated.timestamp() >= created]
