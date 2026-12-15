"""Shared contracts and resource limits."""

from homeassistant.components.binary_sensor import BinarySensorDeviceClass
from homeassistant.components.sensor import DEVICE_CLASS_UNITS

DOMAIN = "friday_local"
PANEL = "friday-local"
VERSION = "0.2.3"
MAX_INDEX = 10_000
MAX_GROUP = 24
MAX_SESSIONS = 32
MAX_REQUEST_BYTES = 8192
MAX_RESPONSE_BYTES = 256 * 1024
MAX_JOBS = {"timer": 32, "reminder": 200}
CONTROL_DOMAINS = frozenset({"light", "switch", "fan"})
ROLES = (
    "temperature",
    "carbon_dioxide",
    "humidity",
    "power",
    "weather",
    "ventilation",
    "sleep",
    "dnd",
    "gps",
    "router",
    "todo",
    *(
        sorted(
            ({str(k) for k in DEVICE_CLASS_UNITS} | {str(k) for k in BinarySensorDeviceClass})
            - {"temperature", "carbon_dioxide", "humidity", "power"}
        )
    ),
)
DEFAULTS = {
    "language": "auto",
    "context_ttl": 120,
    "trace_count": 64,
    "everyday": False,
    "adopt_existing": False,
    "research_enabled": False,
    "habit_categories": [],
    "analysis_scopes": [],
    "power_wait_seconds": 20,
    "wide_read": False,
    "household_read": False,
    "auto_model": True,
    "history_days": 7,
    "memory_read": True,
    "memory_write": True,
    "honorific": "Sir",
    "formal": True,
    "profile_name": "",
    "diagnostic_trace": False,
    "resource_guard": False,
    "quiet_timer_level": 0,
    "quiet_player": "",
    "quiet_player_identity": "",
    "humor": 35,
    "length": 40,
    "formality": 85,
    "initiative": 25,
    "satellite": "",
    "satellite_identity": "",
    "satellite_device_id": "",
    "voice_followup": False,
    "followup_seconds": 10,
    "handoff": False,
    "extra_satellite_pins": {},
    "extra_player_pins": {},
    "room_timers": False,
    "weather_locations": {},
    "location_tracker": {},
    "quiet_tts": {},
    "reply_gain": 10,
    "wake_script": {},
    "wake_base": "",
    "wake_grants": {},
    "shared_timers": False,
    "voice_delivery": False,
    "private_voice": False,
    "guest_user": "",
    "profile_readers": [],
    "profile_controllers": [],
    "stop_script": {},
    "stop_base": "",
    "stop_idle_minutes": 0,
    "private_notify": "",
    "presence_enabled": False,
    "jobs": False,
    "todo_write": False,
    "local_url": "",
    "local_model": "",
    "local_token": "",
    "paid_model": "",
    "paid_token": "",
    "paid_input_price": 0.0,
    "paid_output_price": 0.0,
    "paid_budget": 0.0,
    "cold": False,
    "warm_timeout": 30,
    "cold_timeout": 60,
    "profiles": {},
    "owner_timer": True,
    "owner_reminder": True,
    "owner_phones": [],
    "owner_tablets": [],
    "confirmation_seconds": 3,
    "cold_idle_minutes": 5,
    "complex_model": "",
    "local_context_limit": 8192,
    "quiet_start": "",
    "quiet_end": "",
}
