"""Bounded registry index. Household state values are read separately on demand."""

import asyncio
import re
from collections.abc import Callable
from hashlib import sha256
from itertools import islice

from homeassistant.components.homeassistant.const import DATA_EXPOSED_ENTITIES
from homeassistant.components.homeassistant.exposed_entities import async_listen_entity_updates
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import floor_registry as fr
from homeassistant.helpers import label_registry as lr

from .const import DOMAIN, MAX_INDEX
from .model import Item, words

SENSITIVE = {
    "person",
    "device_tracker",
    "camera",
    "lock",
    "alarm_control_panel",
    "cover",
    "button",
    "update",
    "calendar",
    "todo",
    "notify",
    "assist_satellite",
}
RISK = {
    "alarm",
    "lock",
    "schloss",
    "garage",
    "herd",
    "stove",
    "ofen",
    "oven",
    "heizung",
    "heating",
    "boiler",
    "medizin",
    "medical",
    "life support",
    "oxygen",
    "sauerstoff",
    "rauchmelder",
    "smoke alarm",
    "brandmelder",
    "hauptschalter",
    "hauptstrom",
    "notaus",
    "notstrom",
    "emergency",
    "furnace",
    "wasserkocher",
    "fireplace",
    "gefrier",
    "freezer",
    "kuehlschrank",
    "fridge",
    "refrigerator",
    "sicherheit",
    "safety",
    "charger",
    "router",
    "server",
    "aquarium",
    "pumpe",
    "pump",
    "siren",
    "sirene",
    "door",
    "tuer",
    "valve",
    "ventil",
    "sleep",
    "schlafstatus",
    "presence",
    "anwesenheit",
    "gps",
    "latitude",
    "longitude",
    "password",
    "passwort",
    "token",
}


def sensitive_name(text: str) -> bool:
    # Remove common harmless compounds before matching safety-related roots.
    # "ventilator" is a fan; "magnetventil" is a valve.
    text = re.sub(r"indoor|outdoor|ventilator|ventilation|clock", " ", text)
    return any(word in text for word in RISK)


class Catalog:
    def __init__(self, hass: HomeAssistant, spawn: Callable):
        self.hass = hass
        self.spawn = spawn
        self.items: dict[str, Item] = {}
        self.exact_names = {}
        self.revision = 0
        self.over_limit = False
        self.closed = False
        self._epoch = 0
        self._timer = None
        self._building = False
        self._rebuild_lock = asyncio.Lock()
        self._unsubs = []
        self.after = None
        self._dirty = set()
        self._full = False
        self.delta = None

    @property
    def selection_version(self):
        """Detect catalog replacement and registry edits still awaiting the debounced rebuild."""
        return self.revision, self._epoch

    @property
    def listener_count(self) -> int:
        return len(self._unsubs)

    def live(self, entity_id: str) -> Item | None:
        entry = er.async_get(self.hass).async_get(entity_id)
        if entry is None or entry.entity_id != entity_id or entry.platform == DOMAIN:
            return None
        device = dr.async_get(self.hass).async_get(entry.device_id) if entry.device_id else None
        area_id = entry.area_id or (dr.async_get_effective_area_id(self.hass, device) if device else None)
        area = ar.async_get(self.hass).async_get_area(area_id) if area_id else None
        floor = fr.async_get(self.hass).async_get_floor(area.floor_id) if area and area.floor_id else None
        domain = entity_id.partition(".")[0]
        device_name = (device.name_by_user or device.name or "") if device else ""
        name = (
            er.async_get_full_entity_name(self.hass, entry)
            or entry.name
            or entry.original_name
            or entity_id
        )
        aliases = tuple(a for a in er.async_get_entity_aliases(self.hass, entry) if a)
        # HA may prepend the parent device or integration. Keep the current
        # entity name, never a replaced factory name, as a second exact key.
        short = entry.name or entry.original_name
        if short and name.endswith(" " + short) and short not in aliases:
            aliases = (*aliases, short)
        label_ids = (
            set(entry.labels) | (device.labels if device else set()) | (area.labels if area else set())
        )
        labels = tuple(
            sorted(
                label.name for key in label_ids if (label := lr.async_get(self.hass).async_get_label(key))
            )
        )
        haystack = words(" ".join((entity_id, name, device_name, *labels, *aliases)))
        private = bool(
            domain in SENSITIVE
            or domain == "media_player"
            and (entry.device_class or entry.original_device_class) not in {"tv", "speaker", "receiver"}
            or entry.hidden_by
            or entry.entity_category
            or sensitive_name(haystack)
        )
        fingerprint = sha256(
            "\0".join(
                (
                    entry.id,
                    entry.platform,
                    str(entry.unique_id),
                    entry.device_id or "",
                    entry.config_entry_id or "",
                    "protected" if private else "ordinary",
                )
            ).encode()
        ).hexdigest()
        exposure = self.hass.data.get(DATA_EXPOSED_ENTITIES)
        return Item(
            entity_id,
            fingerprint,
            name,
            aliases,
            area.name if area else "",
            tuple(area.aliases) if area else (),
            device_name,
            entry.platform,
            entry.device_class or entry.original_device_class or "",
            entry.unit_of_measurement or "",
            labels,
            private,
            bool(entry.disabled_by or (device and device.disabled_by)),
            bool(exposure and exposure.async_get_should_expose("conversation", entity_id)),
            floor.name if floor else "",
            entry.device_id or "",
        )

    @callback
    def changed(self, _event=None):
        self._epoch += 1
        if _event is None or self.over_limit:
            self._full = True
        elif not self._full:
            self._affected(_event)
            if len(self._dirty) > 256:
                self._dirty.clear()
                self._full = True
        self._schedule()

    def _affected(self, event):
        data = event.data
        if event.event_type == er.EVENT_ENTITY_REGISTRY_UPDATED:
            self._dirty.add(data["entity_id"])
            if old := data.get("old_entity_id"):
                self._dirty.add(old)
            return
        entities = er.async_get(self.hass)
        devices = dr.async_get(self.hass)
        areas = ar.async_get(self.hass)
        area_ids = set()
        device_ids = set()
        if event.event_type == dr.EVENT_DEVICE_REGISTRY_UPDATED:
            device_ids.add(data["device_id"])
            if children := getattr(dr, "async_entries_for_parent_device", None):
                device_ids.update(d.id for d in children(devices, data["device_id"]))
        elif event.event_type == ar.EVENT_AREA_REGISTRY_UPDATED:
            area_ids.add(data["area_id"])
        elif event.event_type == fr.EVENT_FLOOR_REGISTRY_UPDATED:
            area_ids.update(a.id for a in ar.async_entries_for_floor(areas, data["floor_id"]))
        elif event.event_type == lr.EVENT_LABEL_REGISTRY_UPDATED:
            key = data["label_id"]
            self._dirty.update(e.entity_id for e in er.async_entries_for_label(entities, key))
            area_ids.update(a.id for a in ar.async_entries_for_label(areas, key))
            device_ids.update(d.id for d in dr.async_entries_for_label(devices, key))
        for key in area_ids:
            self._dirty.update(e.entity_id for e in er.async_entries_for_area(entities, key))
            device_ids.update(d.id for d in dr.async_entries_for_area(devices, key))
        for key in device_ids:
            self._dirty.update(e.entity_id for e in er.async_entries_for_device(entities, key, True))

    def _schedule(self):
        if not self.closed and not self._building and self._timer is None:
            self._timer = self.hass.loop.call_later(0.25, self._start)

    @callback
    def _start(self):
        self._timer = None
        if not self.closed:
            self.spawn(self.rebuild(incremental=True), "index")

    async def rebuild(self, *, incremental=False):
        async with self._rebuild_lock:
            if self.closed:
                return
            if self._timer:
                self._timer.cancel()
                self._timer = None
            dirty, self._dirty = self._dirty, set()
            full, self._full = self._full, False
            if incremental and not full and not self.over_limit:
                if not dirty or self._patch(dirty):
                    return
            self.delta = None
            await self._refresh()

    def _patch(self, ids):
        """Publish atomically. Iterators over previous snapshots stay valid."""
        updated = {}
        for eid in ids:
            old = self.items.get(eid)
            new = self.live(eid)
            if new != old or new and old and new.exposed != old.exposed:
                updated[eid] = new
        if not updated:
            return True
        result = self.items.copy()
        for eid, item in updated.items():
            if item:
                result[eid] = item
            else:
                result.pop(eid, None)
        if len(result) > MAX_INDEX:
            return False
        for eid, new in updated.items():
            if old := self.items.get(eid):
                for label in (old.name, old.entity_id, *old.aliases):
                    key = words(label)
                    if bucket := self.exact_names.get(key):
                        bucket.discard(eid)
                        if not bucket:
                            del self.exact_names[key]
            if new:
                for label in (new.name, new.entity_id, *new.aliases):
                    self.exact_names.setdefault(words(label), set()).add(eid)
        self.items = result
        self.delta = frozenset(updated)
        self.revision += 1
        if self.after:
            self.after()
        return True

    async def _refresh(self):
        self._building = True
        epoch = self._epoch
        try:
            entries = er.async_get(self.hass).entities
            previous_limit = self.over_limit
            # The limit applies to indexable entities. FRIDAY's own diagnostics
            # never enter the catalog. Stop scanning as soon as the limit is exceeded.
            ids = tuple(
                islice((eid for eid, row in entries.items() if row.platform != DOMAIN), MAX_INDEX + 1)
            )
            self.over_limit = len(ids) > MAX_INDEX
            if self.over_limit:
                ids = ()
            result = {}
            exact_names = {}
            for i, entity_id in enumerate(ids):
                if i and i % 64 == 0:
                    await asyncio.sleep(0)
                if item := self.live(entity_id):
                    result[entity_id] = item
                    for label in (item.name, item.entity_id, *item.aliases):
                        exact_names.setdefault(words(label), set()).add(entity_id)
            changed = (
                previous_limit != self.over_limit
                or self.items != result
                or any(self.items[key].exposed != item.exposed for key, item in result.items())
            )
            if not self.closed and changed:
                self.exact_names = exact_names
                self.items = result
                self.revision += 1
                if self.after:
                    self.after()
        finally:
            self._building = False
            if epoch != self._epoch and not self.closed:
                self._schedule()

    async def start(self):
        for event in (
            er.EVENT_ENTITY_REGISTRY_UPDATED,
            dr.EVENT_DEVICE_REGISTRY_UPDATED,
            ar.EVENT_AREA_REGISTRY_UPDATED,
            fr.EVENT_FLOOR_REGISTRY_UPDATED,
            lr.EVENT_LABEL_REGISTRY_UPDATED,
        ):
            self._unsubs.append(self.hass.bus.async_listen(event, self.changed))
        self._unsubs.append(async_listen_entity_updates(self.hass, "conversation", self.changed))
        await self.rebuild()

    def close(self):
        self.closed = True
        if self._timer:
            self._timer.cancel()
        for unsub in self._unsubs:
            unsub()
        self._unsubs.clear()
