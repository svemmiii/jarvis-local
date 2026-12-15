"""Entry-owned work, conversations, subscriptions and shutdown."""

import asyncio
import hashlib
import json
import re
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
from .intents import BLOCK, FOLLOW, GERMAN_ENDING, MULTI, POLITE_COMMAND, STOP, VERB, clean
from .journal import Journal
from .maintenance import Maintenance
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
    input_reserved: int = 0
    output_reserved: int = 0
    decision: tuple = ()
    actor: object = None
    language: str = "de"
    task: asyncio.Task | None = None
    confirmation: object = None
    wake_requested: bool = False
    had_pending: bool = False
    stop_scope: tuple = ()


_CURRENT_TURN: ContextVar[Turn | None] = ContextVar("friday_local_turn", default=None)
MAX_IN_FLIGHT = 48

# Hints only help to allocate capacity. They never select a handler,
# remove replay protection, authorize an action or bypass a session check.
_COMMAND_LIMIT = MAX_IN_FLIGHT - 8
_ADDRESSED_HINT = re.compile(
    r"(?:(?:now )?i (?:need|(?:d|would) like) you to (?:switch|turn) .+"
    r"|ich (?:moechte|will)(?: gerne?)? dass du .+ (?:ein|an|aus|ab)(?:schaltest|machst)"
    r"|(?:die|sie|es|diese) gleich wieder (?:ausmachen|abschalten|ausschalten|ausknipsen))"
)
_JOB_HINT = re.compile(
    r"^(?:erinnere?|merke|starte?|pausiere?|verlaengere?|verkuerze?|setze?|remind|start|pause|resume)\b"
)
_CANCEL_HINT = re.compile(
    r"^(?:abbrechen|brich|storniere?|beende?|stoppe?|loesche?|cancel|delete|stop|abort)\b"
)
_READ_HINT = re.compile(
    r"^(?:restzeit|wie lang(?:e)? (?:ist|laeuft) (?:mein|der) timer|wie ?viel zeit bleibt|ist|sind|is|are|wie (?:warm|kalt)|wie (?:hoch|niedrig) ist (?:der |die |das )?(?:co2|temperatur|luftfeuchte)|how (?:warm|cold))\b"
)


def task_limit(normalized):
    if normalized in STOP:
        return MAX_IN_FLIGHT
    if polite := POLITE_COMMAND.fullmatch(normalized):
        if GERMAN_ENDING.fullmatch(polite[1]) or VERB.match(polite[1]):
            return _COMMAND_LIMIT
    if _CANCEL_HINT.match(normalized) or normalized in {"nein", "no", "ja", "yes", "ok", "okay"}:
        return MAX_IN_FLIGHT - 4
    if VERB.match(normalized) or FOLLOW.fullmatch(normalized) or _JOB_HINT.match(normalized):
        return _COMMAND_LIMIT
    if (
        len(normalized) <= 160
        and _ADDRESSED_HINT.fullmatch(normalized)
        and not BLOCK.search(normalized)
        and not MULTI.search(normalized)
    ):
        return _COMMAND_LIMIT
    if _READ_HINT.match(normalized):
        return MAX_IN_FLIGHT - 12
    return MAX_IN_FLIGHT - 16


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
        self.catalog.prepare = lambda items: policy.prepare_catalog(self, items)
        self.provider = Provider(lambda: async_get_clientsession(hass))
        self.stop_handle = None
        self.stop_task = None
        self.power_epoch = 0
        self.maintenance = Maintenance(self)
        self.provider.management = self.maintenance
        self.provider.on_idle = self.schedule_server_stop
        self.provider.before_slot = self.wait_server_stop
        self.provider.wake = self.wake_local
        self.provider.cold_notice = self.cold_notice
        self.paid = Provider(lambda: async_get_clientsession(hass))
        self.web_active = set()
        self.tasks = set()
        self.requests = {}
        self.stopped_at = {}
        self.identifying = {}
        self.traces = deque(maxlen=min(128, max(16, self.settings["trace_count"])))
        self.automatic = {}
        self.trace_until = 0.0
        self.trace_test_completed = False
        self.trace_dropped = 0
        self.trace_sequence = 0
        self.trace_sizes = deque(maxlen=self.traces.maxlen)
        self.trace_bytes = 0
        self.trace_salt = uuid4().bytes
        self._close_lock = asyncio.Lock()
        self._cleanup_done = False
        self.resources = HostResources(self)
        for provider in (self.provider, self.paid):
            provider.before_generate = self.resources.before_generate
            provider.on_call = self.mark_model_call
            provider.reserve = self.reserve_model
        self.provider.on_status = self.provider_changed
        self.listeners = {}
        self.closed = False
        self.pruner = None
        self.tables = {}
        self.counts = Counter()
        self.pressure = Counter()
        self.last_ms = 0
        self.last_error = ""
        self.plans = {}
        self.rights_revision = 0
        self.settings_epoch = uuid4().hex  # A browser may survive an integration reload.
        self.settings_revision = 0
        self.consent = None

    async def start(self):
        self.tables = await self.hass.async_add_executor_job(load_catalogs)
        await self.db.load()
        await self.journal.load()
        await self.planner.restore()
        await self.catalog.start()
        await self.presence.start()
        await self.maintenance.start()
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

    def catalog_changed(self, prepared=None):
        if prepared is None:
            policy.rebuild(self, self.catalog.delta)
        else:
            self.automatic = prepared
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
        turn.wake_requested = True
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
            and self.maintenance.enabled
            and self.maintenance.cfg["stop"]
            and self.maintenance.start_path()
        ):
            self.stop_handle = self.hass.loop.call_later(
                delay * 60, self.start_server_stop, context=TaskContext()
            )

    def start_server_stop(self):
        self.stop_handle = None
        if not self.closed and not (self.provider.running or self.provider.waiting):
            self.stop_task = self.spawn(self.stop_server(self.power_epoch), "server_stop")

    async def stop_server(self, epoch=None):
        if (
            (epoch is None or epoch == self.power_epoch)
            and self.maintenance.enabled
            and self.maintenance.cfg["stop"]
        ):
            await self.maintenance.run("stop")

    async def run_stop_script(self, owner):
        script = bound(self, self.settings["stop_script"], "script")
        if not script or not owner.permissions.check_entity(script.entity_id, POLICY_CONTROL):
            raise Rejected("revoked")
        async with asyncio.timeout(10):
            await self.hass.services.async_call(
                "script",
                script.entity_id.split(".", 1)[1],
                {},
                blocking=True,
                context=Context(user_id=owner.id),
            )

    def tracing(self):
        return (
            monotonic() < self.trace_until
            if self.trace_test_completed
            else self.settings["diagnostic_trace"]
        )

    def note(self, intent, role="", scope="", count=0):
        if (turn := _CURRENT_TURN.get()) and self.tracing():
            if not turn.decision:
                trace_data.record(original_intent=intent)
            trace_data.record(resolved_intent=intent)
            turn.decision = (intent, role, scope, count)

    def reserve_model(self, prompt, output, attempt):
        turn = _CURRENT_TURN.get()
        if turn is None:
            return output
        self.check_request()
        # A retry is only reachable when the provider rejected the previous
        # request as not accepted (loading). Count the HTTP call, not its tokens.
        if turn.model_calls >= 2:
            raise Rejected("model_budget")
        if not attempt:
            turn.input_reserved += prompt
            output = min(output, 512 - turn.output_reserved)
            if turn.input_reserved > 4096 or output < 64:
                raise Rejected("model_budget")
            turn.output_reserved += output
        trace_data.record(input_reserved=turn.input_reserved, output_reserved=turn.output_reserved)
        return output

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
        if turn.confirmation and turn.confirmation.invalidated:
            raise Rejected("cancelled")
        if turn.reason or turn.finished:
            raise Rejected("cancelled")
        if monotonic() >= turn.deadline:
            raise Rejected("timeout")
        if turn.task and turn.task.cancelling():
            raise asyncio.CancelledError

    def spawn(self, coro, name, *, eager_start=True):
        if self.closed:
            coro.close()
            raise Rejected("offline")
        # Give maintenance tasks an independent execution lifetime.
        marker = _CURRENT_TURN.set(None) if name != "request" else None
        try:
            task = self.entry.async_create_background_task(
                self.hass, coro, f"friday_local {name}", eager_start=eager_start
            )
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
                key: when for key, when in self.stopped_at.items() if monotonic() - when <= 120
            }
            if self.dialogs.sessions or self.stopped_at or self.dialogs.seen or self.dialogs.filters:
                self.pruner = self.hass.loop.call_later(30, self.prune)

    def _stop(self, scope, session, started):
        # A stop for an unknown session must never evict a protected session.
        # Keep a time barrier for requests still awaiting identification.
        if scope not in self.stopped_at and len(self.stopped_at) >= MAX_IN_FLIGHT:
            oldest = min(self.stopped_at, key=self.stopped_at.get)
            del self.stopped_at[oldest]
        self.stopped_at[scope] = max(started, self.stopped_at.get(scope, 0))
        for turn in self.requests.get(scope, ()):
            if turn.received > started:
                continue
            turn.reason = "stop"
            if turn.task and not turn.task.done():
                turn.task.cancel()
        if session is not None and session.last_request <= started:
            if session.pending:
                trace_data.record(slot_event="cancelled")
            session.clear_dialog()

    async def _process(self, turn, actor, msg, sess, text):
        marker = _CURRENT_TURN.set(turn)
        turn.task = asyncio.current_task()
        turn.actor, turn.language = actor, msg.lang
        previous = None
        try:
            try:
                async with asyncio.timeout(2):
                    await sess.lock.acquire()
            except TimeoutError as err:
                trace_data.record(stage="conversation_queue", timeout_kind="queue", phase_limit_s=2)
                raise Rejected("busy", capacity="conversation_queue") from err
            try:
                self.check_request()
                sess.last_request = max(sess.last_request, turn.received)
                before_context = monotonic()
                previous = sess.start_turn(
                    actor, msg.lang, self.rights_revision, self.settings["context_ttl"], turn.received
                )
                if previous and turn.received < previous.get("issued", 0):
                    # An input queued before a model's preview cannot confirm or edit it.
                    raise Rejected("no_pending")
                if previous:
                    trace_data.record(previous_slot=previous.get("type", "none"))
                turn.had_pending = bool(previous)
                turn.confirmation = sess if previous else None
                chat = CURRENT.get()
                if chat:
                    chat.history_limit = min(6, sess.turns)
                trace_data.record(context_ms=round((monotonic() - before_context) * 1000, 3))
                sess.active = turn.task
                try:
                    with trace_data.measure("route_ms"):
                        result = await route(self, actor, msg, sess, text)
                    if sess.kind:
                        sess.remember(
                            sess.kind, (sess.ids, sess.action, sess.role, sess.measurement, sess.creative)
                        )
                    sess.complete(previous, chat.position if chat else None, self.rights_revision)
                    sess.question_until = monotonic() + sess.ttl if result.ask and not sess.pending else 0
                    trace_data.record(
                        references=len(sess.refs),
                        topic=sess.kind or "none",
                    )
                except Rejected as err:
                    if err.key != "duration_format":
                        raise
                    sess.reset()
                    result = msg.reply("duration_format", ask=True)
                trace_data.record(
                    response_question=bool(result.ask),
                    pending_slot=sess.pending.get("type", "open_question" if result.ask else "none"),
                    slot_bound=bool(sess.pending),
                )
                self.check_request()
                return result
            except Rejected as err:
                if err.key == "capacity" and sess.active is None:
                    raise
                if sess.pending or previous:
                    trace_data.record(slot_event="rejected")
                sess.expired = ""
                sess.reset(keep=True)
                sess.refs.pop("control", None)
                sess.refs.pop("already", None)
                # Rejections bypass Session.complete. A failed weather or
                # equipment lookup must also end the previous personal topic.
                sess.refs.pop("personal_device", None)
                sess.refs.pop("mobile", None)
                sess.remember("error", err.key)
                raise
            except BaseException:
                # A partially completed turn cannot authorize a follow-up.
                sess.reset()
                raise
            finally:
                sess.active = None
                sess.completed = True
                sess.updated = monotonic()
                sess.lock.release()
        finally:
            turn.finished = True
            turn.task = None
            turn.confirmation = None
            _CURRENT_TURN.reset(marker)

    async def handle(self, inp, cid, *, rejection_only=False, received=None):
        """Authenticate all requests, including those received during overload.

        A rejection-only probe cannot allocate a session, claim a replay key
        or route anything. None means HA must open its normal chat first.
        """
        msg = self.messages(inp.language)
        started = monotonic() if received is None else received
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
                "adoption_pending": bool(self.settings["everyday"] and not self.settings["adopt_existing"]),
                "recorder_called": False,
                "maintenance_phase": self.maintenance.phase,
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
                "stored_read": self.db.granted_count,
            }
            if self.tracing()
            else None
        )
        trace_token = trace_data.current.set(details)
        deadline_token = trace_data.deadline.set(turn.deadline)
        was_open = not self.closed
        scope = None
        reserved = None
        outcome = "failed"
        try:
            if self.closed:
                raise Rejected("offline")
            if len(inp.text) > MAX_REQUEST_BYTES:
                raise Rejected("too_long")
            encoded = inp.text.encode()
            if len(encoded) > MAX_REQUEST_BYTES:
                raise Rejected("too_long")
            normalized = clean(inp.text)
            stopping = normalized in STOP
            if rejection_only and stopping:
                outcome = None
                return None
            # Keep capacity for Stop even when all regular requests await authorization.
            ceiling = task_limit(normalized)
            if sum(not task.done() for task in self.tasks) >= ceiling:
                raise Rejected("busy", capacity="tasks")
            async with asyncio.timeout_at(turn.deadline):
                origin = (cid, inp.context.user_id, inp.device_id, inp.satellite_id)
                self.identifying[turn] = origin
                try:
                    # A cached HA account and a local answer can both complete
                    # synchronously. Hand control back to HA before authentication
                    # so a caller cannot chain an entire burst in one callback.
                    # Use the existing tracked task, with the original deadline.
                    # Stop may interrupt pending identification immediately.
                    actor = await self.spawn(
                        identify(self, inp.context, inp.device_id, inp.satellite_id),
                        "identify",
                        eager_start=stopping,
                    )
                    # A queued task can finish just before an account change.
                    # Revalidate before creating a session or claiming a replay ID.
                    if not stopping and not self.closed and actor.users:
                        await check_actor(self, actor)
                finally:
                    self.identifying.pop(turn, None)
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
                        auth_ms=round((monotonic() - started) * 1000, 3),
                        profile_ref=hashlib.blake2s(
                            actor.key.encode(), key=self.trace_salt, digest_size=6
                        ).hexdigest(),
                        **(
                            job_rights(self, actor)
                            if any(
                                w in inp.text.casefold()
                                for w in ("timer", "erinner", "remind", "alarm", "wecker")
                            )
                            else {}
                        ),
                    )
                msg = Messages(
                    msg.lang,
                    msg.table,
                    memory.preferences(self, actor, preferences(self.settings, actor)),
                    owner=actor.owner or actor.personal,
                )
                scope = (actor.key, actor.channel, cid or uuid4().hex)
                # A principal change invalidates old approvals even on overload.
                self.dialogs.bind_scope(scope)
                if turn.stop_scope == scope or started < self.stopped_at.get(scope, 0):
                    outcome = "stop"
                    return "", False
                # No await between the replay check, session allocation and commit.
                # A refused turn must not claim a slot or move another channel's reference.
                if not stopping:
                    replay = (
                        actor.key,
                        actor.channel,
                        inp.context.id,
                        hashlib.sha256(encoded).digest(),
                    )
                    # Hints can only trade a completed read's exact slot for
                    # compact duplicate protection. The new key is always exact.
                    priority = ceiling >= _COMMAND_LIMIT
                    if rejection_only:
                        self.dialogs.check_replay(replay, priority=priority)
                        outcome = None
                        return None
                    if sum(not task.done() for task in self.tasks) >= ceiling:
                        raise Rejected("busy", capacity="tasks")
                    sess, stamp = self.dialogs.reserve(
                        replay, scope, self.settings["context_ttl"], priority=priority
                    )
                    reserved = sess
                if self.pruner is None:
                    self.pruner = self.hass.loop.call_later(30, self.prune)
                if stopping:
                    for waiting, source in self.identifying.items():
                        if waiting.received <= started and source == origin:
                            waiting.stop_scope = scope
                    self._stop(scope, self.dialogs.sessions.get(scope), started)
                    outcome = "stop"
                    return msg.say("stop"), False
                self.resources.on_local_request()
                if (
                    self.settings["handoff"]
                    and cid
                    and actor.owner
                    and (
                        general_followup(inp.text)
                        or is_job_followup(normalized)
                        or FOLLOW.fullmatch(normalized)
                        or normalized in {"und in ppm", "in ppm", "wie ist er jetzt", "what about there"}
                    )
                ):
                    self.dialogs.transfer(scope, sess, msg.lang, self.settings["context_ttl"])
                self.requests.setdefault(scope, set()).add(turn)
                result = await self.spawn(self._process(turn, actor, msg, sess, inp.text), "request")
                if turn.reason or self.closed:
                    outcome = turn.reason or "unload"
                    return "", False
                # Every admitted operation starts protected. Only a terminal
                # positive read result can make its reservation reclaimable.
                if (
                    result.completed_read
                    and not result.ask
                    and not turn.wake_requested
                    and not turn.had_pending
                    and not sess.pending
                    and (
                        (result.completed_read == "read" and not turn.model_calls)
                        or (result.completed_read == "local_model" and turn.model_calls == 1)
                    )
                ):
                    self.dialogs.completed_read(replay, stamp, result.completed_read)
                outcome = "model_answer" if turn.model_calls else "local_answer"
                self.counts["answered"] += 1
                now = monotonic()
                voice = actor.shared and self.settings["voice_followup"]
                keep = bool(
                    (result.ask or voice and result.follow)
                    and (not actor.shared or sess.voice_turns < 10 and now - sess.started < 120)
                )
                if voice:
                    sess.voice_until = (
                        min(now + self.settings["followup_seconds"], sess.started + 120) if keep else 0
                    )
                if actor.shared and not keep and (sess.voice_turns >= 10 or now - sess.started >= 120):
                    sess.clear_dialog()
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
            if isinstance(err, Rejected) and err.capacity:
                self.pressure[err.capacity] += 1
                trace_data.record(capacity_reason=err.capacity)
                # Refusal at the local provider gate before any model request.
                if (
                    reserved is not None
                    and err.capacity in {"model_queue", "model_backoff", "host_resources"}
                    and not turn.model_calls
                    and not turn.wake_requested
                    and not turn.had_pending
                ):
                    self.dialogs.completed_read(replay, stamp, "local_model")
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
                trace_data.record(provider_error=code, response_question=bool(answer.ask))
                outcome = "local_answer"
                self.counts["answered"] += 1
                return answer.text, answer.ask
            if code == "timeout" and turn.model_calls and complex_question(inp.text):
                return msg.say("timeout") + " " + msg.say("model_time_budget"), False
            return msg.say(code), False
        finally:
            if details is not None and outcome is not None:
                trace_data.finish(details, outcome)
            if outcome in {"caller_cancelled", "stop", "unload"}:
                trace_data.record(error=outcome)
            trace_data.started_at.reset(clock_token)
            trace_data.current.reset(trace_token)
            trace_data.deadline.reset(deadline_token)
            if reserved is not None:
                reserved.participants -= 1
            if scope in self.requests:
                self.requests[scope].discard(turn)
                if not self.requests[scope]:
                    del self.requests[scope]
            if outcome is not None:
                self.counts[outcome] += 1
                self.last_ms = round((monotonic() - started) * 1000, 1)
            if outcome is not None and details is not None and not self.closed and self.tracing():
                chat = CURRENT.get()
                details.update(
                    progress_events=int(bool(chat and chat.progress_sent)),
                    final_events=int(outcome not in {"unload", "caller_cancelled"}),
                    hardware_ms=details.get("dispatch_ms", 0),
                    deadline_s=details["budget_s"],
                )
                self.trace_sequence += 1
                if len(self.traces) == self.traces.maxlen:
                    self.drop_trace()
                self.traces.append(
                    (
                        monotonic(),
                        {
                            "sequence": self.trace_sequence,
                            **(details or {}),
                            "local_ms": trace_data.local_ms(self.last_ms, details),
                            **dict(zip(("intent", "metric", "scope", "candidates"), turn.decision)),
                            "metric": (turn.decision[1] if turn.decision else "")
                            or details.get("measurement_role", ""),
                            "path": "model" if turn.model_calls else "local",
                            "result": outcome,
                            "model_calls": turn.model_calls,
                            "duration_ms": self.last_ms,
                        },
                    )
                )

                size = len(json.dumps(self.traces[-1][1], indent=2).encode()) + 512
                self.trace_sizes.append(size)
                self.trace_bytes += size
                while self.traces and self.trace_bytes > 510000:
                    self.drop_trace()

    def drop_trace(self, *, expired=False):
        self.traces.popleft()
        if self.trace_sizes:
            self.trace_bytes -= self.trace_sizes.popleft()
        if not expired:
            self.trace_dropped += 1

    def clear_traces(self):
        self.traces.clear()
        self.trace_sizes.clear()
        self.trace_bytes = 0

    def report(self):
        while not self.trace_test_completed and self.traces and monotonic() - self.traces[0][0] > 7 * 86400:
            self.drop_trace(expired=True)
        rows = [data for _, data in self.traces]
        return {
            "version": VERSION,
            "indexed": len(self.catalog.items),
            "index_over_limit": self.catalog.over_limit,
            "granted": self.db.granted_count,
            "watched_sources": len(self.presence.ids),
            "sessions": len(self.dialogs.sessions),
            "dedup_records": len(self.dialogs.seen),
            "capacity_rejections": dict(self.pressure),
            "session_evictions": self.dialogs.evictions,
            "recent_reads": {k: len(v) for k, v in self.dialogs.recent.items()},
            "retired_read_bytes": sum(len(b) for b in self.dialogs.filters.values()),
            "tasks": sum(not t.done() for t in self.tasks),
            "stored_bytes": self.db.bytes + self.journal.bytes,
            "plans": len(self.planner.tasks),
            "jobs": len(self.db.jobs),
            "delivery_results": dict(Counter(j["status"] for j in self.db.jobs.values() if "ended" in j)),
            "delivery_routes": dict(
                Counter(j.get("delivery_via", "unknown") for j in self.db.jobs.values() if "ended" in j)
            ),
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
            "diagnostic_trace": rows,
            "timing_summary": trace_data.latency_summary(rows) if rows else None,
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
        self.maintenance.close()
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
        self.dialogs.clear()
        self.stopped_at.clear()
        self.clear_traces()
        await self.presence.flush()
