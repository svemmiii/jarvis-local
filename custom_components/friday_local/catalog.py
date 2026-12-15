"""Bounded registry index. Household state values are read separately on demand."""

import asyncio
import re
from collections.abc import Callable
from dataclasses import fields
from functools import lru_cache
from hashlib import sha256
from itertools import chain, islice
from operator import attrgetter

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

# Item equality intentionally ignores exposure. Reuse needs *every* field,
# including exposure, in the same order as the frozen dataclass constructor.
_item_values = attrgetter(*(f.name for f in fields(Item)))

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


def _name_risk(entity_id, name, device_name, labels, aliases):
    """Return (protected, explicit selection only). This never grants access."""
    text = words(" ".join((entity_id, name, device_name, *labels, *aliases)))
    if not sensitive_name(text):
        return False, False
    if entity_id.startswith("light.") and "glocke" in text:
        # German nouns ending in -glocke(n) contain "lock". Only reconsider
        # the light's own ID and display name. Preserve the leading g (heating),
        # parent, labels, aliases, and all independent risk terms.
        own = words(f"{entity_id} {name}")
        adjusted = re.sub(r"(?<=g)lock(?=en?\b)", " ", own)
        # HA can include the computed name itself in its alias list.
        other = words(" ".join((device_name, *labels, *(a for a in aliases if a != name))))
        if adjusted != own and not sensitive_name(f"{adjusted} {other}"):
            return False, True
    return True, False


def _identity(entry_id, platform, unique_id, device_id, config_entry_id, protected, selection_only=False):
    parts = (
        entry_id,
        platform,
        unique_id,
        device_id,
        config_entry_id,
        "protected" if protected else "selection" if selection_only else "ordinary",
    )
    return sha256("\0".join(parts).encode()).hexdigest()


def names(item):
    """Player names may come from the parent device. A platform name alone is never a label."""
    if item.domain == "media_player" and item.device:
        return item.name, item.entity_id, item.device, *item.aliases
    return item.name, item.entity_id, *item.aliases


def _index_item(exact, areas, item, *, remove=False):
    """Update both metadata indexes together. No permissions or states are indexed."""
    for mapping, labels in ((exact, names(item)), (areas, (item.area, *item.area_aliases))):
        for label in labels:
            if not label or not (key := words(label)):
                continue
            if remove:
                if bucket := mapping.get(key):
                    bucket.discard(item.entity_id)
                    if not bucket:
                        del mapping[key]
            else:
                mapping.setdefault(key, set()).add(item.entity_id)


ROOM_METRICS = frozenset({"temperature", "humidity", "carbon_dioxide"})


def _source_group(item):
    """Metadata only. Unknown classes still need the live unit and any manual role."""
    if item.domain == "climate":
        return "temperature"
    if item.domain in {"sensor", "binary_sensor"}:
        if not item.kind or item.kind == "enum":
            return "unknown"
        if item.kind in ROOM_METRICS:
            return item.kind
    elif item.physical:
        return "control"
    return None


def _source_buckets():
    return {name: set() for name in (*ROOM_METRICS, "unknown", "control")}


class Catalog:
    def __init__(self, hass: HomeAssistant, spawn: Callable):
        self.hass = hass
        self.spawn = spawn
        self.items: dict[str, Item] = {}
        self.exact_names = {}
        self._area_ids = {}
        self.reading_ids = frozenset()
        self._sources = dict.fromkeys(_source_buckets(), frozenset())
        self.revision = 0
        self.over_limit = False
        self.closed = False
        self._epoch = 0
        self._timer = None
        self._building = False
        self._rebuild_lock = asyncio.Lock()
        self._settled = asyncio.Event()
        self._settled.set()
        self._unsubs = []
        self.after = None
        self.prepare = None
        self._dirty = set()
        self._full = False
        self.delta = None
        self._name_risk = lru_cache(maxsize=64)(_name_risk)
        self._identity = lru_cache(maxsize=64)(_identity)

    @property
    def control_ids(self):
        """Potential physical controls. No grants or authorization decisions."""
        return self._sources["control"]

    def measurement_candidates(self, role, limit):
        """Take a snapshot of a strict subset, leaving ambiguous classes in scope.

        A manual climate role on a typed sensor is valid only when device
        class agrees (supports_sensor_role). Other classes cannot satisfy
        the reading. No state or authorization is retained between turns.
        """
        if (
            role not in ROOM_METRICS
            or self.over_limit
            or self.closed
            or self._building
            or self._dirty
            or self._full
        ):
            return None
        typed, unknown = self._sources[role], self._sources["unknown"]
        if 0 < len(typed) + len(unknown) < min(limit, len(self.reading_ids)):
            return chain(typed, unknown)
        return None

    def area_candidates(self, term):
        """Superset for multiword room terms after exact names have been excluded.

        area_target_terms accepts a compound prefix or a space-delimited suffix.
        Include all overlaps, not just the longest. Leave large or changing sets
        to the ordinary yielding search. Never hand a mutable bucket to a caller.
        """
        if (
            self._building
            or self._full
            or self._dirty
            or self.over_limit
            or len(term) > 128
            or " " not in term
            or "." in term
            or term in self.exact_names
        ):
            return None
        found = set()
        for i in range(1, len(term)):
            for name in (term[:i], term[i:] if term[i - 1] == " " else ""):
                if bucket := self._area_ids.get(name):
                    if len(bucket) > 512:
                        return None
                    found.update(bucket)
                    if len(found) > 512:
                        return None
        return tuple(sorted(found)) if found else None

    @property
    def selection_ready(self):
        """A room-wide choice needs a complete, stable snapshot."""
        if self.closed or self.over_limit or self._building or self._full or len(self._dirty) > 32:
            return False
        # A queued registry event can refer to an already indexed entry or
        # our own excluded conversation entity. live() reuses an Item only
        # when *all* values, including exposure, are still identical.
        return all(self.live(key) is self.items.get(key) for key in self._dirty)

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
        raw_aliases = er.async_get_entity_aliases(self.hass, entry)
        aliases = tuple(filter(None, raw_aliases)) if raw_aliases else ()
        # HA may prepend the parent device or integration. Keep the current
        # entity name, never a replaced factory name, as a second exact key.
        short = entry.name or entry.original_name
        if short and name.endswith(" " + short) and short not in aliases:
            aliases = (*aliases, short)
        labels = ()
        if entry.labels or (device and device.labels) or (area and area.labels):
            label_ids = set(entry.labels)
            if device:
                label_ids.update(device.labels)
            if area:
                label_ids.update(area.labels)
            registry = lr.async_get(self.hass)
            labels = tuple(
                sorted(label.name for key in label_ids if (label := registry.async_get_label(key)))
            )
        # No HA object or registry revision is trusted as a cache key. Re-read all
        # inputs above even before the registry change listener has run.
        classify = _name_risk if self._building or self.closed else self._name_risk
        private = bool(
            domain in SENSITIVE
            or domain == "media_player"
            and (entry.device_class or entry.original_device_class) not in {"tv", "speaker", "receiver"}
            or entry.hidden_by
            or entry.entity_category
        )
        selection_only = False
        if not private:
            private, selection_only = classify(entity_id, name, device_name, labels, aliases)
        identify = _identity if self._building or self.closed else self._identity
        fingerprint = identify(
            entry.id,
            entry.platform,
            str(entry.unique_id),
            entry.device_id or "",
            entry.config_entry_id or "",
            private,
            selection_only,
        )
        exposure = self.hass.data.get(DATA_EXPOSED_ENTITIES)
        values = (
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
            selection_only,
        )
        # Reuse only an immutable value already in the bounded index. No new
        # cache, registry shortcut, state value or permission decision.
        if not self._building and not self.closed:
            indexed = self.items.get(entity_id)
            if indexed is not None and _item_values(indexed) == values:
                return indexed
        return Item(*values)

    @callback
    def changed(self, _event=None):
        self._name_risk.cache_clear()
        self._identity.cache_clear()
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
            self._settled.clear()
            self._timer = self.hass.loop.call_later(0.25, self._start)

    @callback
    def _start(self):
        self._timer = None
        if not self.closed:
            self.spawn(self.rebuild(incremental=True), "index")

    async def wait_for_snapshot(self):
        """Only for the settings view. Never force a refresh or delay a command."""
        if self._settled.is_set() or self.closed:
            return
        try:
            async with asyncio.timeout(0.5):
                await self._settled.wait()
        except TimeoutError:
            # Sustained churn must not block opening the view. Its revision
            # is still compared with the current one before every edit.
            pass

    async def rebuild(self, *, incremental=False):
        async with self._rebuild_lock:
            self._settled.clear()
            try:
                await self._rebuild(incremental)
            finally:
                if self._timer is None or self.closed:
                    self._settled.set()

    async def _rebuild(self, incremental):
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
        # A registry or policy edit while yielding invalidates the private draft.
        # Retry once immediately. Under sustained churn leave a single scheduled rebuild.
        for _ in range(2):
            if self.closed or await self._refresh() is not False:
                return
        self._full = True
        self._schedule()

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
        additions = _source_buckets()
        for eid, new in updated.items():
            if old := self.items.get(eid):
                _index_item(self.exact_names, self._area_ids, old, remove=True)
            if new:
                _index_item(self.exact_names, self._area_ids, new)
                if group := _source_group(new):
                    additions[group].add(eid)
        self._sources = {
            group: bucket.difference(updated).union(additions[group])
            for group, bucket in self._sources.items()
        }
        self.items = result
        self.reading_ids = self.reading_ids.difference(updated).union(
            key
            for key, item in updated.items()
            if item and item.domain in {"sensor", "binary_sensor", "climate"}
        )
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
            area_ids = {}
            reading_ids = set()
            sources = _source_buckets()
            for i, entity_id in enumerate(ids):
                if i and i % 64 == 0:
                    await asyncio.sleep(0)
                if item := self.live(entity_id):
                    result[entity_id] = item
                    if item.domain in {"sensor", "binary_sensor", "climate"}:
                        reading_ids.add(entity_id)
                    if group := _source_group(item):
                        sources[group].add(entity_id)
                    _index_item(exact_names, area_ids, item)
            changed = (
                previous_limit != self.over_limit
                or self.items != result
                or any(self.items[key].exposed != item.exposed for key, item in result.items())
            )
            if not self.closed and changed:
                prepared = await self.prepare(result) if self.prepare else {}
                if self.closed or prepared is None or self._epoch != epoch:
                    return False
                self.exact_names = exact_names
                self._area_ids = area_ids
                self.reading_ids = frozenset(reading_ids)
                self._sources = {group: frozenset(keys) for group, keys in sources.items()}
                self.items = result
                self.revision += 1
                if self.after:
                    if self.prepare:
                        self.after(prepared)
                    else:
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
        self._name_risk.cache_clear()
        self._identity.cache_clear()
        self.closed = True
        self._settled.set()
        if self._timer:
            self._timer.cancel()
        for unsub in self._unsubs:
            unsub()
        self._unsubs.clear()
