"""Anonymized, bounded counters, also available for inactive entries."""

from .const import VERSION


async def async_get_config_entry_diagnostics(hass, entry):
    runtime = getattr(entry, "runtime_data", None)
    if runtime is None or runtime.closed:
        return {"version": VERSION, "entry_state": entry.state.value}
    return runtime.report()
