"""Tri-state sleep and quiet indicators for the single configured profile."""

from homeassistant.components.binary_sensor import BinarySensorEntity

from .sensor import ProfileEntity


class Indicator(ProfileEntity, BinarySensorEntity):
    @property
    def is_on(self):
        rest = self.rt.presence.rest
        presence = self.rt.presence.state
        if presence == "away":
            return False
        if self.key == "sleeping":
            if presence not in {"present", "probably_present"} and rest != "awake":
                return None
            return True if rest == "asleep" else False if rest == "awake" else None
        if self.rt.presence.window and presence == "unknown":
            return True
        if rest == "awake":
            return False
        if rest in {"quiet", "asleep"} and presence in {"present", "probably_present"}:
            return True
        return None


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Indicator(entry.runtime_data, key) for key in ("sleeping", "quiet")])
