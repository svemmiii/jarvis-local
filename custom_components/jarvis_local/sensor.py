"""Optional localized profile sensors, disabled by default."""

from datetime import datetime, timezone

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.const import EntityCategory

from .const import DOMAIN


class ProfileEntity:
    _attr_should_poll = False
    _attr_has_entity_name = True
    _attr_entity_registry_enabled_default = False

    def __init__(self, rt, key):
        self.rt = rt
        self.key = key
        self._attr_unique_id = f"{rt.entry.entry_id}_{key}"
        self._attr_translation_key = key
        self._attr_device_info = {
            "identifiers": {(DOMAIN, rt.entry.entry_id)},
            "name": rt.entry.title,
            "entry_type": "service",
        }

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        topic = "model" if self.key == "local_model_status" else "presence"
        self.async_on_remove(self.rt.listen(topic, self.async_write_ha_state))


class ProfileSensor(ProfileEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.ENUM

    def __init__(self, rt, key, options):
        super().__init__(rt, key)
        self._attr_options = options

    @property
    def native_value(self):
        profile = self.rt.presence
        return {"presence": profile.state, "presence_reason": profile.reason, "rest": profile.rest}[
            self.key
        ]


class LocalModelStatus(ProfileEntity, SensorEntity):
    """Report observed transitions without polling or waking the model."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = [
        "disabled",
        "untested",
        "starting",
        "idle_unloaded",
        "ready",
        "busy",
        "offline",
        "error",
    ]

    @property
    def native_value(self):
        return self.rt.provider.status if self.rt.settings["local_url"] else "disabled"


class LastPresence(ProfileEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.TIMESTAMP

    @property
    def native_value(self):
        stamp = self.rt.presence.last
        return datetime.fromtimestamp(stamp, timezone.utc) if stamp is not None else None


class PresenceCount(ProfileEntity, SensorEntity):
    @property
    def native_value(self):
        state = self.rt.presence.state
        if state == "unknown":
            return None
        return int(state == "present" or (self.key == "expected_count" and state == "probably_present"))


async def async_setup_entry(hass, entry, async_add_entities):
    rt = entry.runtime_data
    async_add_entities(
        [
            ProfileSensor(
                rt, "presence", ["present", "probably_present", "unknown", "probably_away", "away"]
            ),
            LocalModelStatus(rt, "local_model_status"),
            LastPresence(rt, "last_presence"),
            PresenceCount(rt, "confirmed_count"),
            PresenceCount(rt, "expected_count"),
            ProfileSensor(
                rt, "presence_reason", ["manual", "gps", "router", "companion", "conflict", "no_evidence"]
            ),
            ProfileSensor(rt, "rest", ["awake", "asleep", "quiet", "unknown"]),
        ]
    )
