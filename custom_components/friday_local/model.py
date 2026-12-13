"""Immutable entity metadata and permissions used by the local router."""

import re
import unicodedata
from dataclasses import dataclass, field

from .const import CONTROL_DOMAINS


def norm(text: str) -> str:
    s = (
        unicodedata.normalize("NFKC", text.casefold())
        .replace("ä", "ae")
        .replace("ö", "oe")
        .replace("ü", "ue")
    )
    return " ".join(re.sub(r"[^\w.]+", " ", s).split())


def words(text: str) -> str:
    return norm(text).replace("_", " ").strip(" .")


def original_label(raw, normalized):
    """Recover a parsed label's spelling without interpreting any new tokens."""
    width = len(normalized.split())
    if not width:
        return normalized
    for part in re.findall(r"[\w]+(?:[- ][\w]+)*", raw):
        tokens = list(re.finditer(r"[\w]+", part))
        for start in range(len(tokens) - width + 1):
            phrase = part[tokens[start].start() : tokens[start + width - 1].end()]
            if words(phrase) == normalized:
                return phrase
    return normalized


@dataclass(frozen=True, slots=True)
class Item:
    entity_id: str
    identity: str
    name: str
    aliases: tuple[str, ...] = ()
    area: str = ""
    area_aliases: tuple[str, ...] = ()
    device: str = ""
    platform: str = ""
    kind: str = ""
    unit: str = ""
    labels: tuple[str, ...] = ()
    restricted: bool = False
    excluded: bool = False
    exposed: bool = field(default=False, compare=False)

    floor: str = ""
    device_id: str = ""
    selection_only: bool = False

    @property
    def domain(self):
        return self.entity_id.partition(".")[0]

    @property
    def physical(self):
        return (
            self.domain in CONTROL_DOMAINS | {"media_player", "remote"}
            and not self.restricted
            and not self.excluded
            and self.platform
            not in {
                "group",
                "template",
                "switch_as_x",
                "homeassistant",
                "universal",
                "automation",
                "script",
                "rest",
                "command_line",
            }
        )

    @property
    def bulk(self):
        return (
            not self.selection_only
            and not self.restricted
            and not self.excluded
            and (
                self.domain in CONTROL_DOMAINS | {"weather"}
                or self.domain == "sensor"
                and (
                    self.kind
                    in {
                        "temperature",
                        "humidity",
                        "carbon_dioxide",
                        "power",
                        "energy",
                        "voltage",
                        "current",
                        "frequency",
                        "battery",
                        "illuminance",
                        "wind_speed",
                        "pressure",
                        "data_rate",
                        "data_size",
                        "signal_strength",
                    }
                    or not self.kind
                    and self.unit in {"°C", "°F", "ppm", "W", "kW", "kWh", "lx", "Hz", "V", "A"}
                )
                or self.domain == "binary_sensor"
                and self.kind in {"window", "moisture", "motion", "occupancy", "connectivity"}
            )
        )


@dataclass(frozen=True, slots=True)
class Grant:
    identity: str
    level: int = 0
    shared: int = 0
    role: str = ""
    fresh_minutes: int = 30
    purpose: str = ""
    alias: str = ""
    room: str = ""
    evidence: str = ""
    block_bulk: bool = False
    rule: str = ""
    function: str = ""


@dataclass(frozen=True, slots=True)
class Reply:
    text: str
    ask: bool = False
    follow: bool = True
    # Assigned by terminal read-only handlers, never by intent recognition.
    completed_read: str = ""


class Rejected(Exception):
    def __init__(self, key, *, capacity=""):
        super().__init__(key)
        self.capacity = capacity
        self.key = key
