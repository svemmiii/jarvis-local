"""Versioned private companion store for personal preferences, facts and one-shot tasks."""

import asyncio
import json
from time import time
from uuid import uuid4

from homeassistant.auth import EVENT_USER_REMOVED
from homeassistant.core import callback
from homeassistant.helpers.storage import Store

from .model import Rejected
from .storage import verify


def journal_store(hass, entry_id):
    return Store(
        hass,
        1,
        f"friday_local.personal.{entry_id}",
        private=True,
        atomic_writes=True,
        serialize_in_event_loop=False,
    )


def size(data):
    return len(json.dumps(data, ensure_ascii=False, allow_nan=False).encode())


def validate(data):
    if not isinstance(data, dict) or set(data) != {"facts", "tasks", "prefs", "revision", "receipts"}:
        raise Rejected("disk")
    for section, limit in (("facts", 1000), ("tasks", 32), ("prefs", 512), ("receipts", 128)):
        table = data[section]
        if (
            not isinstance(table, dict)
            or len(table) > limit
            or any(not isinstance(row, dict) or not row.get("owner") for row in table.values())
        ):
            raise Rejected("capacity")
    if size(data["facts"]) > 1048576 or size(data) > 2 * 1048576:
        raise Rejected("capacity")
    for j in data["tasks"].values():
        if (
            j.get("version") != 1
            or j.get("action") not in {"on", "off"}
            or j.get("mode") not in {"duration", "delay", "clock"}
            or j.get("status") not in {"waiting", "starting", "claimed"}
            or not all(
                isinstance(j.get(k), str) and j[k]
                for k in ("entity", "identity", "owner", "context", "stamp")
            )
            or type(j.get("due")) not in (int, float)
        ):
            raise Rejected("disk")


class Journal:
    def __init__(self, rt):
        self.rt = rt
        self.store = journal_store(rt.hass, rt.entry.entry_id)
        self.lock = asyncio.Lock()
        self.data = {"facts": {}, "tasks": {}, "prefs": {}, "revision": "", "receipts": {}}
        self.bytes = 0
        self.unsub = None

    async def load(self):
        data = await self.store.async_load()
        if data is not None:
            await self.rt.hass.async_add_executor_job(validate, data)
            self.bytes = await self.rt.hass.async_add_executor_job(
                verify, self.store.path, data["revision"]
            )
            self.data = data
            for uid in {
                row["owner"]
                for section in ("prefs", "facts", "tasks", "receipts")
                for row in self.data[section].values()
            }:
                if not await self.rt.hass.auth.async_get_user(uid):
                    await self.forget(uid)
        self.unsub = self.rt.hass.bus.async_listen(EVENT_USER_REMOVED, self.removed)

    @callback
    def removed(self, event):
        if not self.rt.closed:
            self.rt.spawn(self.forget(event.data["user_id"]), "remove personal data")

    async def forget(self, uid):
        async with self.lock:
            for key in list(self.rt.dialogs.sessions):
                if key[0] == uid:
                    self.rt.dialogs.sessions.pop(key).reset()
            await self.save(
                **{
                    k: {i: r for i, r in self.data[k].items() if r["owner"] != uid}
                    for k in ("prefs", "facts", "tasks", "receipts")
                }
            )
            self.rt.scheduler.arm()

    def receipts(self, key, row, status):
        return self.receipt_batch({key: row}, status)

    def receipt_batch(self, rows, status):
        ended = time()
        recent = {k: v for k, v in self.data["receipts"].items() if v["ended"] > ended - 604800}
        for key, row in rows.items():
            recent[key] = {
                "owner": row["owner"],
                "ended": ended,
                "status": status,
                "kind": row.get("mode", row.get("kind")),
            }
        return dict(list(recent.items())[-128:])

    async def save(self, **changes):
        assert self.lock.locked()
        self.rt.check_request()
        data = {**self.data, **changes, "revision": uuid4().hex}
        hass = self.rt.hass
        await hass.async_add_executor_job(validate, data)
        self.rt.check_request()

        async def persist():
            await self.store.async_save(data)
            n = await hass.async_add_executor_job(verify, self.store.path, data["revision"])
            if not n:
                raise Rejected("disk")
            self.bytes, self.data = n, data

        task = hass.async_create_task(persist(), "friday_local personal commit")
        try:
            await asyncio.shield(task)
        except asyncio.CancelledError:
            await task
            raise
