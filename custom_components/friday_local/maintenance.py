"""Opt-in maintenance of one pinned local OlliteRT server.

Inference owns the provider while it is queued, waking, or running. A management
slot never serializes ordinary HA actions. Timers use the HA time zone.
"""

import asyncio
import hashlib
import json
import re
from collections import deque
from datetime import UTC, datetime, timedelta
from math import isfinite
from secrets import token_urlsafe
from time import monotonic, time

import aiohttp
from homeassistant.auth.permissions.const import POLICY_CONTROL
from homeassistant.const import EVENT_CORE_CONFIG_UPDATE
from homeassistant.core import callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import async_track_point_in_utc_time
from homeassistant.helpers.storage import Store
from homeassistant.util.dt import get_default_time_zone

from . import trace_data
from .bindings import bound
from .model import Rejected
from .provider import local_base
from .storage import unique_object

DEFAULT = dict(
    confirm=False, automatic=False, exclusive=False, force=False, stop=False, restart=False, clock="00:00"
)
CLOCK = re.compile(r"(?:[01]\d|2[0-3]):[0-5]\d")
BUSY = {"busy", "unknown", "loading", "offline", "timeout"}
POLL = 2
VERIFY = 60


def maintenance_store(hass, entry_id):
    return Store(
        hass,
        1,
        f"friday_local.maintenance.{entry_id}",
        private=True,
        atomic_writes=True,
        serialize_in_event_loop=False,
    )


def next_daily(now, clock, last):
    """Skip nonexistent local times. A repeated hour is eligible only once."""
    zone = get_default_time_zone()
    hour, minute = map(int, clock.split(":"))
    for offset in range(3):
        day = now.astimezone(zone).date() + timedelta(days=offset)
        if day.isoformat() == last:
            continue
        local = datetime(day.year, day.month, day.day, hour, minute, tzinfo=zone, fold=0)
        instant = local.astimezone(UTC)
        if instant > now and instant.astimezone(zone) == local:
            return instant
    raise Rejected("maintenance_invalid")


def binding(settings):
    """Pin origin, model and start/stop paths without persisting another token."""
    try:
        base = local_base(settings["local_url"])
    except Rejected:
        return ""
    if not settings.get("local_model"):
        return ""
    fields = [
        base,
        *(
            settings.get(k)
            for k in (
                "local_model",
                "local_token",
                "wake_script",
                "wake_base",
                "stop_script",
                "stop_base",
                "stop_idle_minutes",
                "cold",
            )
        ),
    ]
    return hashlib.sha256(json.dumps(fields, sort_keys=True).encode()).hexdigest()


def validate(values):
    if (
        set(values) != set(DEFAULT)
        or not isinstance(values["clock"], str)
        or not CLOCK.fullmatch(values["clock"])
        or any(type(v) is not bool for k, v in values.items() if k != "clock")
        or values["automatic"]
        and not (values["confirm"] and values["exclusive"])
        or (values["force"] or values["stop"])
        and not values["automatic"]
        or values["stop"]
        and not values["restart"]
    ):
        raise Rejected("maintenance_invalid")
    return dict(values)


def health(data, model):
    """Require positive non-inference evidence. Silence or an unknown value is not proof."""
    if not isinstance(data, dict):
        return "unknown"
    if "version" in data and (
        not isinstance(data["version"], str)
        or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9.+_-]{0,62}", data["version"])
    ):
        return "unknown"
    status = data.get("status")
    idle = data.get("is_idle_unloaded")
    metrics = data.get("metrics")
    if status == "loading":
        return "loading"
    if status == "stopped":
        return "offline"
    if not isinstance(metrics, dict) or type(idle) is not bool or status not in ("idle", "ok"):
        return "unknown"
    if data.get("model") != model:
        return "different_model"
    if metrics.get("is_inferring") is True:
        return "busy"
    for part in (metrics, data):
        for key in ("queue_size", "queue_depth", "pending_requests", "queued_requests", "active_requests"):
            count = part.get(key, 0)
            if type(count) is not int or count < 0:
                return "unknown"
            if count:
                return "busy"
    if metrics.get("is_inferring") is not False:
        return "unknown"
    if idle and status in {"idle", "ok"}:
        return "standby"
    return "ready" if status == "ok" else "unknown"


async def control_http(rt, verb):
    """Only these fixed same-origin routes can receive the local token."""
    if verb not in {"health", "reload", "stop"}:
        raise Rejected("denied")
    settings = rt.settings
    base = local_base(settings["local_url"])
    headers = {}
    if token := settings.get("local_token"):
        headers["Authorization"] = "Bearer " + token
    post = verb != "health"
    if post:
        headers["Content-Length"] = "0"
    url = base + "/server/" + verb if post else base.removesuffix("/v1") + "/health?metrics=true"
    session = rt.provider.http
    try:
        async with (session() if callable(session) else session).request(
            "POST" if post else "GET",
            url,
            headers=headers,
            data=b"" if post else None,
            allow_redirects=False,
            timeout=aiohttp.ClientTimeout(total=4, connect=2),
        ) as result:
            if result.status in (401, 403):
                raise Rejected("auth")
            if result.status != 200:
                raise Rejected("unsupported" if result.status in (404, 405) else "http_error")
            content = bytearray()
            async for chunk in result.content.iter_chunked(8192):
                content.extend(chunk)
                if len(content) > 65536:
                    raise Rejected("invalid_response")
            obj = json.loads(content, object_pairs_hook=unique_object)
    except TimeoutError as exc:
        raise Rejected("timeout") from exc
    except (aiohttp.ClientError, OSError) as exc:
        raise Rejected("offline") from exc
    except (ValueError, RecursionError) as exc:
        raise Rejected("invalid_response") from exc
    if (
        not isinstance(obj, dict)
        or post
        and (
            obj.get("success") is not True
            or obj.get("model", settings["local_model"]) != settings["local_model"]
        )
    ):
        raise Rejected("invalid_response")
    return obj


class Maintenance:
    def __init__(self, rt):
        self.rt = rt
        self.store = maintenance_store(rt.hass, rt.entry.entry_id)
        self.cfg = DEFAULT.copy()
        self.pin = self.uid = self.day = ""
        self.records = []
        self.failures = deque(maxlen=3)
        self.last = {}
        self.revision = token_urlsafe(18)
        self.gate = asyncio.Lock()
        self.writes = asyncio.Lock()
        self.active = self.timer = self.retry = self.listener = None
        self.next = self.later = None
        self.phase = "idle"
        self.waiters = 0
        self.epoch = 0
        self.probe_required = False
        self.observed_version = None

    @property
    def enabled(self):
        return bool(
            self.cfg["confirm"]
            and self.pin
            and self.pin == binding(self.rt.settings)
            and not self.rt.closed
        )

    def start_path(self):
        d = self.rt.settings
        return bool(
            d["cold"]
            and d["wake_base"] == d["local_url"]
            and d["stop_idle_minutes"] > 0
            and bound(self.rt, d["wake_script"], "script")
            and (
                not d["stop_script"]
                or d["stop_base"] == d["local_url"]
                and bound(self.rt, d["stop_script"], "script")
            )
        )

    async def start(self):
        try:
            if data := await self.store.async_load():
                self.day = data["day"]
                self.records = [t for t in data["attempts"][-3:] if time() - 86400 < t]
                self.last = data["last"]
                if (
                    not isinstance(self.last, dict)
                    or not isinstance(self.last.get("reason", ""), str)
                    or not isinstance(data["uid"], str)
                    or not isinstance(self.day, str)
                ):
                    raise ValueError
                cfg = validate(data["options"])
                if data["pin"] == binding(self.rt.settings):
                    self.pin, self.uid, self.cfg = data["pin"], data["uid"], cfg
                elif cfg["confirm"]:
                    self.last = {"reason": "changed", "at": time()}
                    await self.save()
        except HomeAssistantError, OSError, Rejected, KeyError, AttributeError, TypeError, ValueError:
            self.cfg = DEFAULT.copy()
            self.records = []
            self.pin = self.uid = self.day = ""
            self.last = {"reason": "storage", "at": time()}
        self.listener = self.rt.hass.bus.async_listen(EVENT_CORE_CONFIG_UPDATE, self.reschedule)
        self.reschedule()

    async def save(self):
        async with self.writes:
            await self.store.async_save(
                dict(
                    options=self.cfg,
                    pin=self.pin,
                    uid=self.uid,
                    day=self.day,
                    attempts=self.records,
                    last=self.last,
                )
            )

    def status(self):
        supported = bool(binding(self.rt.settings))
        moment = self.later or self.next
        return dict(
            options=self.cfg if self.enabled else DEFAULT,
            timezone=self.rt.hass.config.time_zone,
            configured=supported,
            phase=self.phase,
            last=self.last,
            next=moment.timestamp() if moment else None,
            revision=self.revision,
            start_path=self.start_path(),
            pending=bool(self.retry),
            legacy=bool(self.rt.settings.get("stop_script")),
        )

    def cancel(self):
        self.epoch += 1
        self.revision = token_urlsafe(18)
        if self.retry:
            self.retry()
            self.retry = self.later = None
        if self.active and not self.active.done() and self.phase not in {"dispatch", "verify"}:
            self.last = {"reason": "cancelled", "at": time()}
            self.active.cancel()

    def close(self):
        self.cancel()
        for handle in (self.timer, self.listener):
            if handle:
                handle()
        self.timer = self.listener = None

    @callback
    def reschedule(self, event=None):
        if self.timer:
            self.timer()
        self.timer = self.next = None
        if not self.enabled or not self.cfg["automatic"]:
            return
        self.next = next_daily(datetime.now(UTC), self.cfg["clock"], self.day)
        self.timer = async_track_point_in_utc_time(self.rt.hass, self.fire, self.next)

    @callback
    def fire(self, now):
        due = self.next
        self.timer = self.next = None
        if not due or not self.enabled or not self.cfg["automatic"]:
            return
        self.reschedule()
        # A restart or a long suspension must never replay yesterday's action.
        if 0 <= (now - due).total_seconds() < 60:
            self.rt.spawn(self.daily(due), "daily maintenance")

    async def daily(self, due):
        day = due.astimezone(get_default_time_zone()).date().isoformat()
        if self.day == day or not self.enabled or not self.cfg["automatic"]:
            return
        self.day = day
        epoch = self.epoch
        try:
            await self.save()
        except HomeAssistantError, OSError:
            self.last = {"reason": "storage", "at": time()}
            self.rt.changed("model")
            return
        if self.epoch == epoch and self.enabled and self.cfg["automatic"]:
            await self.run("daily", due)

    def postpone(self, due):
        now = datetime.now(UTC)
        moment = now + timedelta(minutes=15)
        if self.retry or moment > due + timedelta(hours=2) or not self.enabled or not self.cfg["automatic"]:
            return False

        @callback
        def later(stamp):
            self.retry = self.later = None
            if stamp <= due + timedelta(hours=2) and self.enabled and self.cfg["automatic"]:
                self.rt.spawn(self.run("retry", due), "deferred maintenance")

        self.later = moment
        self.retry = async_track_point_in_utc_time(self.rt.hass, later, moment)
        return True

    async def configure(self, user, values):
        settings = validate(values)
        target = binding(self.rt.settings)
        if (
            settings["confirm"]
            and not target
            or settings["stop"]
            and (not self.start_path() or not user.is_owner)
        ):
            raise Rejected("maintenance_invalid")
        self.cancel()
        self.cfg = settings if settings["confirm"] else DEFAULT.copy()
        self.uid, self.pin = (user.id, target) if settings["confirm"] else ("", "")
        self.failures.clear()
        if self.rt.stop_handle:
            self.rt.stop_handle.cancel()
            self.rt.stop_handle = None
        try:
            await self.save()
        except (HomeAssistantError, OSError) as exc:
            self.cfg = DEFAULT.copy()
            raise Rejected("maintenance_storage") from exc
        self.reschedule()
        self.rt.schedule_server_stop()
        self.rt.changed()

    async def command(self, user, op, key, values):
        if not user.is_admin or not user.is_active or user.system_generated or key != self.revision:
            raise Rejected("denied")
        if op == "maintenance_save":
            await self.configure(user, values)
        elif op == "maintenance_cancel":
            self.cancel()
            self.rt.changed()
        elif (
            op == "maintenance_reload"
            and self.enabled
            and self.cfg["exclusive"]
            and values == {"confirm": True}
            and values["confirm"] is True
        ):
            if self.gate.locked() or self.active:
                raise Rejected("busy")
            self.revision = token_urlsafe(18)
            self.active = self.rt.spawn(self.run("manual", actor=user.id), "manual reload")
            self.active.add_done_callback(self.done)
        else:
            raise Rejected("maintenance_invalid")
        return {"saved": True}

    def done(self, task):
        if self.active is task:
            self.active = None

    def outcome(self, code):
        if (
            not self.enabled
            or not self.cfg["automatic"]
            or code not in {"timeout", "provider_error", "offline"}
        ):
            return
        now = time()
        self.failures.append(now)
        if len(self.failures) == 3 and now - self.failures[0] <= 600 and self.allowed_error(now):
            self.failures.clear()
            self.rt.hass.loop.call_soon(self.recover)

    def allowed_error(self, now):
        return sum(t > now - 86400 for t in self.records) < 3 and not any(
            t > now - 3600 for t in self.records
        )

    @callback
    def recover(self):
        if self.enabled and self.cfg["automatic"] and not self.gate.locked():
            self.rt.spawn(self.run("recovery"), "model recovery")

    async def wait(self):
        if not self.gate.locked():
            return
        trace_data.record(stage="maintenance", maintenance_phase=self.phase)
        try:
            async with asyncio.timeout_at(trace_data.deadline.get() or monotonic() + 30):
                async with self.gate:
                    pass
        except TimeoutError as exc:
            raise Rejected("maintenance_wait") from exc

    async def authorize(self, actor, epoch, kind):
        user = await self.rt.hass.auth.async_get_user(actor)
        if not user or not user.is_active or not user.is_admin or user.system_generated:
            raise Rejected("revoked")
        if not self.enabled or epoch != self.epoch:
            raise Rejected("changed")
        if not self.cfg["exclusive"] or kind != "manual" and not self.cfg["automatic"]:
            raise Rejected("revoked")
        return user

    def idle(self):
        p = self.rt.provider
        if self.waiters or p.running or p.waiting:
            raise Rejected("busy")

    async def stop_allowed(self, owner):
        rt = self.rt
        if not (owner.is_owner and self.cfg["stop"] and self.cfg["restart"] and self.start_path()):
            raise Rejected("restart_missing")
        if any(
            u.is_active and not u.system_generated and u.id != owner.id
            for u in await rt.hass.auth.async_get_users()
        ):
            raise Rejected("presence")
        rt.presence.update()
        if not (
            rt.settings["presence_enabled"] and rt.presence.state == "away" and rt.presence.reason == "gps"
        ):
            raise Rejected("presence")
        if rt.requests or rt.db.jobs or rt.planner.tasks:
            raise Rejected("busy")
        for key in ("wake_script", "stop_script"):
            ref = rt.settings.get(key)
            if ref and (
                not (item := bound(rt, ref, "script"))
                or not owner.permissions.check_entity(item.entity_id, POLICY_CONTROL)
            ):
                raise Rejected("revoked")

    async def probe(self):
        data = await control_http(self.rt, "health")
        state = health(data, self.rt.settings["local_model"])
        # Older servers may omit version. Validate their fields on every probe too.
        if state in {"ready", "standby"}:
            version = data.get("version")
            if self.phase == "checking":
                self.observed_version = version
            elif self.observed_version is not None and version != self.observed_version:
                raise Rejected("changed")
        return state, data.get("uptime_seconds")

    async def verify(self, prior, actor, epoch, kind):
        changed = False
        self.phase = "verify"
        try:
            async with asyncio.timeout(VERIFY):
                while True:
                    await asyncio.sleep(POLL)
                    await self.authorize(actor, epoch, kind)
                    try:
                        state, uptime = await self.probe()
                    except Rejected as exc:
                        if exc.key != "offline":
                            raise
                        continue
                    if state in {"loading", "offline"}:
                        changed = True
                    if state == "different_model":
                        raise Rejected(state)
                    if state in {"ready", "standby"}:
                        if (
                            type(prior) in (float, int)
                            and type(uptime) in (float, int)
                            and 0 <= uptime < prior <= 1e12
                            and isfinite(prior)
                        ):
                            changed = True
                        if changed:
                            return state
        except TimeoutError as exc:
            raise Rejected("unverified") from exc

    async def perform(self, kind, actor):
        rt = self.rt
        epoch = self.epoch
        await self.authorize(self.uid, epoch, kind)
        if actor != self.uid:
            await self.authorize(actor, epoch, kind)
        self.idle()
        if kind == "recovery" and not self.allowed_error(time()):
            raise Rejected("limited")
        self.phase = "checking"
        state, uptime = await self.probe()
        if state not in {"ready", "standby"}:
            raise Rejected(state)
        if state == "standby" and not (
            kind in {"manual", "stop"} or kind in {"daily", "retry"} and self.cfg["force"]
        ):
            return "idle_skip"
        if kind == "recovery":
            self.records = [*self.records[-2:], time()]
            await self.save()
        if kind == "stop":
            owner = await self.authorize(self.uid, epoch, kind)
            await self.stop_allowed(owner)
        if actor != self.uid:
            await self.authorize(self.uid, epoch, kind)
        await self.authorize(actor, epoch, kind)
        self.idle()
        self.phase = "dispatch"
        if kind == "stop":
            if rt.requests or rt.db.jobs or rt.planner.tasks:
                raise Rejected("busy")
            if rt.settings["stop_script"]:
                await rt.run_stop_script(owner)
            else:
                await control_http(rt, "stop")
            rt.provider.last_activity = None
            rt.provider.set_status("untested")
            return "stop_requested"
        self.probe_required = True
        await control_http(rt, "reload")
        result = await self.verify(uptime, actor, epoch, kind)
        self.probe_required = False
        rt.provider.set_status("ready" if result == "ready" else "idle_unloaded")
        return result

    async def run(self, kind, due=None, actor=None):
        start = monotonic()
        if self.gate.locked():
            if kind == "daily" and due and self.postpone(due):
                return "deferred_busy"
            return "busy"
        async with self.gate:
            self.active = asyncio.current_task()
            self.phase = "checking"
            self.rt.changed("model")
            try:
                reason = await self.perform(kind, actor or self.uid)
            except Rejected as exc:
                reason = exc.key
            except HomeAssistantError, OSError, TimeoutError:
                reason = "operation_error"
            finally:
                self.phase = "idle"
                self.active = None
                self.rt.changed("model")
            if reason in BUSY and kind == "daily" and due and self.postpone(due):
                reason = "deferred_" + reason
            self.last = dict(reason=reason, at=time(), kind=kind, seconds=round(monotonic() - start, 2))
            try:
                await self.save()
            except HomeAssistantError, OSError:
                self.last = {"reason": "storage", "at": time()}
            self.rt.changed("model")
            return reason
