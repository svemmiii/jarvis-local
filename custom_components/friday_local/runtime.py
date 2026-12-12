"""Entry-owned work, conversations, subscriptions and shutdown."""

import asyncio
import hashlib
import json
from collections import Counter, deque
from contextvars import Context as TaskContext
from contextvars import ContextVar
from dataclasses import dataclass
from datetime import UTC, datetime
from time import monotonic
from uuid import uuid4

from homeassistant.auth.permissions.const import POLICY_CONTROL
from homeassistant.core import Context, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from . import memory, policy, trace_data
from .access import check_actor, identify
from .bindings import bound, current_wake_grants
from .catalog import Catalog
from .const import DEFAULTS, MAX_REQUEST_BYTES, VERSION
from .context import Dialogs
from .creative import local_reply
from .delivery import job_rights
from .history import CURRENT, complex_question, general_followup
from .intents import FOLLOW, STOP, clean
from .journal import Journal
from .messages import Messages, load_catalogs
from .model import Rejected
from .plans import Planner
from .presence import Presence
from .profiles import preferences
from .provider import Provider
from .resources import HostResources
from .retrospect import RecorderQueries
from .router import route
from .schedule import Scheduler, is_job_followup
from .storage import Database


@dataclass(slots=True, eq=False)
class Turn:
    """Only execution metadata. Timer callbacks can never retain user text here."""

    received: float
    deadline: float
    reason: str = ""
    finished: bool = False
    model_calls: int = 0
    decision: tuple = ()
    actor: object = None
    language: str = "de"
    task: asyncio.Task | None = None


_CURRENT_TURN: ContextVar[Turn | None] = ContextVar("friday_local_turn", default=None)
MAX_IN_FLIGHT = 48


class Runtime:
    def __init__(self, hass, entry):
        self.hass, self.entry = hass, entry
        self.settings = {**DEFAULTS, **entry.data, **entry.options}
        self.db = Database(hass, entry.entry_id)
        self.catalog = Catalog(hass, self.spawn)
        self.dialogs = Dialogs()
        self.journal = Journal(self)
        self.planner = Planner(self)
        self.hardware_slots = asyncio.Semaphore(4)
        self.relation_preview = {}
        self.recorder = RecorderQueries(self)
        self.scheduler = Scheduler(self)
        self.presence = Presence(self)
        self.catalog.after = self.catalog_changed
        self.provider = Provider(lambda: async_get_clientsession(hass))
        self.stop_handle = None
        self.stop_task = None
        self.power_epoch = 0
        self.provider.on_idle = self.schedule_server_stop
        self.provider.before_slot = self.wait_server_stop
        self.provider.wake = self.wake_local
        self.provider.cold_notice = self.cold_notice
        self.paid = Provider(lambda: async_get_clientsession(hass))
        self.web_active = set()
        self.tasks = set()
        self.requests = {}
        self.stopped_at = {}
        self.traces = deque(maxlen=min(128, max(16, self.settings["trace_count"])))
        self.automatic = {}
        self.trace_until = 0.0
        self.trace_test_completed = False
        self.trace_dropped = 0
        self.trace_sequence = 0
        self.trace_sizes = deque(maxlen=self.traces.maxlen)
        self.trace_salt = uuid4().bytes
        self._close_lock = asyncio.Lock()
        self._cleanup_done = False
        self.resources = HostResources(self)
        for provider in (self.provider, self.paid):
            provider.before_generate = self.resources.before_generate
            provider.on_call = self.mark_model_call
        self.provider.on_status = self.provider_changed
        self.listeners = {}
        self.closed = False
        self.pruner = None
        self.tables = {}
        self.counts = Counter()
        self.last_ms = 0
        self.last_error = ""
        self.plans = {}
        self.rights_revision = 0
        self.consent = None

    async def start(self):
        self.tables = await self.hass.async_add_executor_job(load_catalogs)
        await self.db.load()
        await self.journal.load()
        await self.planner.restore()
        await self.catalog.start()
        await self.presence.start()
        self.scheduler.arm()

    def messages(self, language):
        lang = self.settings["language"]
        if lang == "auto":
            lang = (language or self.hass.config.language or "de").split("-")[0].lower()
        lang = lang if lang in self.tables else "de"
        return Messages(lang, self.tables[lang], self.settings)

    def listen(self, topic, listener):
        self.listeners[listener] = topic
        return lambda: self.listeners.pop(listener, None)

    @callback
    def changed(self, topic=None):
        for listener, subscribed in tuple(self.listeners.items()):
            if topic is None or topic == subscribed:
                listener()

    def catalog_changed(self):
        policy.rebuild(self)
        if self.planner.tasks:
            self.spawn(self.planner.review(), "review device jobs")
        self.presence.bind()
        self.changed("rights")

    def provider_changed(self):
        if not self.closed:
            self.changed("model")

    def cold_notice(self):
        chat = CURRENT.get()
        turn = _CURRENT_TURN.get()
        if not chat or not turn or chat.progress_handle or not chat.progress:
            return

        def notify():
            if self.closed or turn.finished or turn.reason or not chat.progress:
                return
            chat.progress.set()

        chat.progress_handle = self.hass.loop.call_later(1.5, notify)

    async def wake_local(self, base):
        turn = _CURRENT_TURN.get()
        if (
            not turn
            or not turn.actor
            or not (turn.actor.owner or turn.actor.shared and turn.actor.local_voice)
        ):
            raise Rejected("offline")
        actor = turn.actor
        await check_actor(self, actor)
        self.check_request()
        item = bound(self, self.settings["wake_script"], "script")
        if (
            not self.settings["cold"]
            or self.settings["local_url"] != base
            or self.settings["wake_base"] != base
        ):
            raise Rejected("offline")
        if actor.shared:
            eid = actor.channel.removeprefix("sat:")
            grant = current_wake_grants(self.settings).get(eid)
            if (
                not grant
                or actor.key != actor.channel
                or not bound(self, grant["satellite"], "assist_satellite")
                or not all(user.permissions.check_entity(eid, POLICY_CONTROL) for user in actor.users)
            ):
                raise Rejected("offline")
        if not item or not all(
            user.permissions.check_entity(item.entity_id, POLICY_CONTROL) for user in actor.users
        ):
            raise Rejected("offline")
        self.provider.next_wake = monotonic() + 60
        await self.hass.services.async_call(
            "script", "turn_on", {"entity_id": item.entity_id}, blocking=True, context=actor.context
        )

    async def wait_server_stop(self):
        self.power_epoch += 1
        if self.stop_handle:
            self.stop_handle.cancel()
            self.stop_handle = None
        if self.stop_task and not self.stop_task.done():
            await asyncio.shield(self.stop_task)

    def schedule_server_stop(self):
        if self.stop_handle:
            self.stop_handle.cancel()
            self.stop_handle = None
        delay = self.settings.get("stop_idle_minutes", 0)
        if (
            not self.closed
            and self.settings.get("cold")
            and delay > 0
            and self.provider.last_activity is not None
            and self.provider.status == "ready"
            and self.settings.get("stop_script")
            and self.settings.get("stop_base") == self.settings["local_url"]
        ):
            self.stop_handle = self.hass.loop.call_later(
                delay * 60, self.start_server_stop, context=TaskContext()
            )

    def start_server_stop(self):
        self.stop_handle = None
        if not self.closed and not (self.provider.running or self.provider.waiting):
            self.stop_task = self.spawn(self.stop_server(self.power_epoch), "server_stop")

    async def stop_server(self, epoch=None):
        epoch = self.power_epoch if epoch is None else epoch
        base = self.settings.get("stop_base", "")
        if self.closed or not base or base != self.settings.get("local_url"):
            return
        # Probe once at the idle deadline. Other clients can also use this server.
        try:
            await self.provider.cold_state(base, self.settings["local_token"])
        except Rejected:
            return
        owner = await self.hass.auth.async_get_user(self.entry.data["owner"])
        script = bound(self, self.settings.get("stop_script"), "script")
        if (
            epoch != self.power_epoch
            or not self.provider.observed_idle
            or self.closed
            or self.provider.running
            or self.provider.waiting
            or not self.settings.get("cold")
            or not self.settings.get("stop_idle_minutes")
            or base != self.settings.get("stop_base")
            or base != self.settings.get("local_url")
            or not bound(self, self.settings.get("wake_script"), "script")
            or not script
            or not owner
            or not owner.is_owner
            or not owner.is_active
            or not owner.permissions.check_entity(script.entity_id, POLICY_CONTROL)
        ):
            return
        try:
            async with asyncio.timeout(10):
                await self.hass.services.async_call(
                    "script",
                    script.entity_id.split(".", 1)[1],
                    {},
                    blocking=True,
                    context=Context(user_id=owner.id),
                )
        except HomeAssistantError, TimeoutError:
            self.last_error = "stop_script_failed"
        finally:
            self.provider.last_activity = None
            self.provider.set_status("untested")

    def tracing(self):
        return (
            monotonic() < self.trace_until
            if self.trace_test_completed
            else self.settings["diagnostic_trace"]
        )

    def note(self, intent, role="", scope="", count=0):
        if (turn := _CURRENT_TURN.get()) and self.tracing():
            turn.decision = (intent, role, scope, count)

    def mark_model_call(self):
        if turn := _CURRENT_TURN.get():
            turn.model_calls += 1

    def check_request(self):
        """Check immediately before dispatch and after asynchronous boundaries."""
        if self.closed:
            raise Rejected("offline")
        turn = _CURRENT_TURN.get()
        if turn is None:
            return
        if turn.reason or turn.finished:
            raise Rejected("cancelled")
        if monotonic() >= turn.deadline:
            raise Rejected("timeout")
        if turn.task and turn.task.cancelling():
            raise asyncio.CancelledError

    def spawn(self, coro, name):
        if self.closed:
            coro.close()
            raise Rejected("offline")
        # Give maintenance tasks an independent execution lifetime.
        marker = _CURRENT_TURN.set(None) if name != "request" else None
        try:
            task = self.entry.async_create_background_task(self.hass, coro, f"friday_local {name}")
        finally:
            if marker is not None:
                _CURRENT_TURN.reset(marker)
        if not task.done():
            self.tasks.add(task)
            task.add_done_callback(self.tasks.discard)
        return task

    @callback
    def prune(self):
        self.pruner = None
        if not self.closed:
            self.dialogs.prune(self.settings["context_ttl"])
            self.stopped_at = {
                key: when
                for key, when in self.stopped_at.items()
                if key in self.dialogs.sessions and monotonic() - when < 60
            }
            if self.dialogs.sessions:
                self.pruner = self.hass.loop.call_later(30, self.prune)

    def _stop(self, scope, session, started, polite=False):
        self.stopped_at[scope] = max(started, self.stopped_at.get(scope, 0))
        for turn in self.requests.get(scope, ()):
            if turn.received > started:
                continue
            turn.reason = "stop"
            if turn.task and not turn.task.done():
                turn.task.cancel()
        if session.last_request <= started:
            session.reset(keep=polite)
            session.turns = 0
            session.started = monotonic()

    async def _process(self, turn, actor, msg, sess, text):
        marker = _CURRENT_TURN.set(turn)
        turn.task = asyncio.current_task()
        turn.actor, turn.language = actor, msg.lang
        try:
            try:
                async with asyncio.timeout(2):
                    await sess.lock.acquire()
            except TimeoutError as err:
                trace_data.record(stage="conversation_queue", timeout_kind="queue", phase_limit_s=2)
                raise Rejected("busy") from err
            try:
                self.check_request()
                sess.last_request = max(sess.last_request, turn.received)
                if monotonic() - sess.updated > self.settings["context_ttl"] or sess.turns >= 20:
                    sess.reset()
                    sess.started = monotonic()
                    sess.turns = 0
                if actor.shared and sess.voice_until and turn.received > sess.voice_until:
                    sess.reset()
                    sess.voice_until = 0
                sess.language = msg.lang
                sess.active = turn.task
                sess.turns += 1
                try:
                    result = await route(self, actor, msg, sess, text)
                    if sess.kind:
                        sess.remember(
                            sess.kind, (sess.ids, sess.action, sess.role, sess.measurement, sess.creative)
                        )
                    trace_data.record(
                        references=len(sess.refs),
                        pending_slot=sess.pending.get("type", "none"),
                        topic=sess.kind or "none",
                    )
                except Rejected as err:
                    if err.key != "duration_format":
                        raise
                    sess.reset()
                    result = msg.reply("duration_format", ask=True)
                self.check_request()
                return result
            except Rejected as err:
                sess.reset(keep=True)
                sess.remember("error", err.key)
                raise
            except BaseException:
                # A partially completed turn cannot authorize a follow-up.
                sess.reset()
                raise
            finally:
                sess.active = None
                sess.updated = monotonic()
                sess.lock.release()
        finally:
            turn.finished = True
            turn.task = None
            _CURRENT_TURN.reset(marker)

    async def handle(self, inp, cid):
        msg = self.messages(inp.language)
        started = monotonic()
        limit = self.settings["cold_timeout" if self.settings["cold"] else "warm_timeout"]
        if self.settings["auto_model"] and self.settings.get("local_url"):
            limit = min(120, max(self.settings["cold_timeout"], self.settings["warm_timeout"]))
        turn = Turn(started, started + limit)
        clock_token = trace_data.started_at.set(started)
        details = (
            {
                "agent": "friday_local",
                "request_ref": uuid4().hex[:16],
                "time_mode": "automatic" if self.settings["auto_model"] else "manual",
                "warmup": "none",
                "context": "none",
                "slots": [],
                "hardware_ms": 0,
                "model_calls": 0,
                "request_id": uuid4().hex,
                "utc": datetime.now(UTC).isoformat(timespec="milliseconds"),
                "version": VERSION,
                "cold": self.settings["cold"],
                "warm_timeout": self.settings["warm_timeout"],
                "cold_timeout": self.settings["cold_timeout"],
                "budget_s": limit,
                "prompt_tokens": None,
                "completion_tokens": None,
                "input_estimate": None,
                "fallback": None,
                "history_pairs": 0,
                "api_ms": 0.0,
                "stored_read": sum(g.level > 0 for g in self.db.grants.values()),
            }
            if self.tracing()
            else None
        )
        trace_token = trace_data.current.set(details)
        deadline_token = trace_data.deadline.set(turn.deadline)
        was_open = not self.closed
        scope = None
        outcome = "failed"
        try:
            if self.closed:
                raise Rejected("offline")
            if len(inp.text) > MAX_REQUEST_BYTES or len(inp.text.encode()) > MAX_REQUEST_BYTES:
                raise Rejected("too_long")
            stopping = clean(inp.text) in STOP
            # Keep capacity for Stop even when all regular requests await authorization.
            if sum(not task.done() for task in self.tasks) >= MAX_IN_FLIGHT + (4 if stopping else 0):
                raise Rejected("busy")
            async with asyncio.timeout_at(turn.deadline):
                actor = await self.spawn(
                    identify(self, inp.context, inp.device_id, inp.satellite_id), "identify"
                )
                if self.closed:
                    outcome = "unload"
                    return "", False
                if monotonic() >= turn.deadline:
                    raise Rejected("timeout")
                trace_data.record(
                    profile="owner"
                    if actor.owner
                    else "personal"
                    if actor.personal
                    else "shared"
                    if actor.shared
                    else "unverified",
                    channel="satellite"
                    if actor.channel.startswith("sat:")
                    else "assist_device"
                    if inp.device_id
                    else "assist_text",
                )
                if details is not None:
                    trace_data.record(
                        profile_ref=hashlib.blake2s(
                            actor.key.encode(), key=self.trace_salt, digest_size=6
                        ).hexdigest(),
                        **job_rights(self, actor),
                    )
                msg = Messages(
                    msg.lang,
                    msg.table,
                    memory.preferences(self, actor, preferences(self.settings, actor)),
                    owner=actor.owner or actor.personal,
                )
                scope = (actor.key, actor.channel, cid)
                sess = self.dialogs.get(scope, self.settings["context_ttl"])
                if (
                    self.settings["handoff"]
                    and actor.owner
                    and not stopping
                    and (
                        general_followup(inp.text)
                        or is_job_followup(clean(inp.text))
                        or FOLLOW.fullmatch(clean(inp.text))
                        or clean(inp.text)
                        in {"und in ppm", "in ppm", "wie ist er jetzt", "what about there"}
                    )
                ):
                    self.dialogs.transfer(scope, sess, msg.lang, self.settings["context_ttl"])
                if self.pruner is None:
                    self.pruner = self.hass.loop.call_later(30, self.prune)
                if started < self.stopped_at.get(scope, 0):
                    outcome = "stop"
                    return "", False
                if stopping:
                    self._stop(
                        scope,
                        sess,
                        started,
                        clean(inp.text) in {"danke", "danke friday", "thank you", "thanks"},
                    )
                    outcome = "stop"
                    return msg.say("stop"), False
                self.resources.on_local_request()
                self.dialogs.admit(
                    (actor.key, actor.channel, inp.context.id, hashlib.sha256(inp.text.encode()).digest())
                )
                if sum(not task.done() for task in self.tasks) >= MAX_IN_FLIGHT:
                    raise Rejected("busy")
                self.requests.setdefault(scope, set()).add(turn)
                result = await self.spawn(self._process(turn, actor, msg, sess, inp.text), "request")
                if turn.reason or self.closed:
                    outcome = turn.reason or "unload"
                    return "", False
                outcome = "model_answer" if turn.model_calls else "local_answer"
                self.counts["answered"] += 1
                now = monotonic()
                voice = actor.shared and self.settings["voice_followup"]
                keep = bool(
                    (result.ask or voice and result.follow) and sess.turns < 10 and now - sess.started < 120
                )
                if voice:
                    sess.voice_until = (
                        min(now + self.settings["followup_seconds"], sess.started + 120) if keep else 0
                    )
                if actor.shared and not keep and (sess.turns >= 10 or now - sess.started >= 120):
                    sess.reset()
                return result.text, keep
        except asyncio.CancelledError:
            caller = asyncio.current_task()
            if caller and caller.cancelling():
                outcome = "caller_cancelled"
                raise
            if turn.reason or self.closed:
                outcome = turn.reason or "unload"
                return "", False
            outcome = "caller_cancelled"
            raise
        except (Rejected, TimeoutError, HomeAssistantError, OSError) as err:
            if turn.reason or self.closed and was_open:
                outcome = turn.reason or "unload"
                return "", False
            code = (
                err.key
                if isinstance(err, Rejected)
                else "timeout"
                if isinstance(err, TimeoutError)
                else "failed"
            )
            self.last_error = code
            trace_data.record(error=code, exception=type(err).__name__)
            if code == "timeout" and details is not None:
                expired = monotonic() >= turn.deadline or monotonic() - started >= details.get(
                    "budget_s", limit
                )
                trace_data.record(
                    timeout_kind="overall" if expired else details.get("stage", "local"),
                    phase_limit_s=details.get("budget_s", limit)
                    if expired
                    else details.get("generation_budget_s", details.get("budget_s")),
                )
            outcome = "rejected"
            # The outer deadline cancels the HTTP task and resets its session. Only an
            # actual timeout may use a local fallback. Never resume a cancelled client.
            if (
                code == "timeout"
                and turn.model_calls
                and (chat := CURRENT.get())
                and chat.creative_hint
                and scope
                and not sess.lock.locked()
                and sess.last_request == turn.received
            ):
                answer = local_reply(actor, msg, sess, *chat.creative_hint, "timeout")
                trace_data.record(provider_error=code)
                outcome = "local_answer"
                self.counts["answered"] += 1
                return answer.text, answer.ask
            if code == "timeout" and turn.model_calls and complex_question(inp.text):
                return msg.say("timeout") + " " + msg.say("model_time_budget"), False
            return msg.say(code), False
        finally:
            if details is not None:
                trace_data.finish(details, outcome)
            if outcome in {"caller_cancelled", "stop", "unload"}:
                trace_data.record(error=outcome)
            trace_data.started_at.reset(clock_token)
            trace_data.current.reset(trace_token)
            trace_data.deadline.reset(deadline_token)
            if scope in self.requests:
                self.requests[scope].discard(turn)
                if not self.requests[scope]:
                    del self.requests[scope]
            self.counts[outcome] += 1
            self.last_ms = round((monotonic() - started) * 1000, 1)
            if self.tracing() and details is not None and not self.closed:
                chat = CURRENT.get()
                details.update(
                    progress_events=int(bool(chat and chat.progress_sent)),
                    final_events=int(outcome not in {"unload", "caller_cancelled"}),
                    hardware_ms=details.get("dispatch_ms", 0),
                    deadline_s=details["budget_s"],
                )
                self.trace_sequence += 1
                if len(self.traces) == self.traces.maxlen:
                    self.trace_dropped += 1
                self.traces.append(
                    (
                        monotonic(),
                        {
                            "sequence": self.trace_sequence,
                            **(details or {}),
                            "local_ms": round(
                                max(
                                    0,
                                    self.last_ms
                                    - details["api_ms"]
                                    - details.get("dispatch_ms", 0)
                                    - details.get("recorder_ms", 0)
                                    - details.get("model_wait_ms", 0),
                                ),
                                1,
                            ),
                            **dict(zip(("intent", "metric", "scope", "candidates"), turn.decision)),
                            "path": "model" if turn.model_calls else "local",
                            "result": outcome,
                            "model_calls": turn.model_calls,
                            "duration_ms": self.last_ms,
                        },
                    )
                )

                self.trace_sizes.append(len(json.dumps(self.traces[-1][1], indent=2).encode()) + 512)
                while self.traces and sum(self.trace_sizes) > 510000:
                    self.trace_dropped += 1
                    self.traces.popleft()
                    self.trace_sizes.popleft()

    def report(self):
        while not self.trace_test_completed and self.traces and monotonic() - self.traces[0][0] > 7 * 86400:
            self.traces.popleft()
            if self.trace_sizes:
                self.trace_sizes.popleft()
        return {
            "version": VERSION,
            "indexed": len(self.catalog.items),
            "index_over_limit": self.catalog.over_limit,
            "granted": sum(g.level > 0 for g in self.db.grants.values()),
            "watched_sources": len(self.presence.ids),
            "sessions": len(self.dialogs.sessions),
            "dedup_records": len(self.dialogs.seen),
            "tasks": sum(not t.done() for t in self.tasks),
            "stored_bytes": self.db.bytes + self.journal.bytes,
            "plans": len(self.planner.tasks),
            "jobs": len(self.db.jobs),
            "model_state": self.provider.status,
            "model_calls": self.provider.calls + self.paid.calls,
            "paid_model_state": self.paid.status,
            "local_token_usage": self._reported_usage(self.provider),
            "paid_token_usage": self._reported_usage(self.paid),
            "active_requests": sum(len(turns) for turns in self.requests.values()),
            "provider_capacity_limited": any(
                p.waiting >= 4 or p.blocked_until > monotonic() for p in (self.provider, self.paid)
            ),
            "host_resources": self.resources.report(),
            "registry_listeners": self.catalog.listener_count,
            "profile_listeners": self.presence.listener_count,
            "trace_dropped": self.trace_dropped,
            "trace_test_seconds": max(0, round(self.trace_until - monotonic())),
            "diagnostic_trace": [data for _, data in self.traces],
            "storage_budget_bytes": 50_000_000,
            "store_payload_limit_bytes": 8_000_000,
            "model_active": self.provider.running + self.paid.running,
            "model_queue": self.provider.waiting + self.paid.waiting,
            "last_ms": self.last_ms,
            "last_error": self.last_error,
            "requests": dict(self.counts),
            "persistent_chat": False,
        }

    @staticmethod
    def _reported_usage(provider):
        allowed = {"prompt_tokens", "completion_tokens", "reported_calls", "missing_calls", "estimated_usd"}
        return {
            key: value
            for key, value in getattr(provider, "usage", {}).items()
            if key in allowed and isinstance(value, (int, float))
        }

    async def close(self):
        async with self._close_lock:
            if self._cleanup_done:
                return
            await self._close()
            self._cleanup_done = True

    async def _close(self):
        self.closed = True
        for turns in self.requests.values():
            for turn in turns:
                turn.reason = "unload"
        self.catalog.close()
        self.presence.close()
        self.scheduler.close()
        self.planner.close()
        if self.journal.unsub:
            self.journal.unsub()
        if self.stop_handle:
            self.stop_handle.cancel()
            self.stop_handle = None
        if self.pruner:
            self.pruner.cancel()
        tasks = list(self.tasks)
        for task in tasks:
            task.cancel()
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
        self.tasks.clear()
        self.listeners.clear()
        self.plans.clear()
        self.dialogs.sessions.clear()
        self.dialogs.seen.clear()
        self.stopped_at.clear()
        self.traces.clear()
        await self.presence.flush()
