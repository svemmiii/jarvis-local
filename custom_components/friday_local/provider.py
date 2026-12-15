"""Bounded OpenAI-compatible inference. The adapter has no HA action interface."""

import asyncio
import errno
import json
from ipaddress import ip_address, ip_network
from math import isfinite
from time import monotonic
from urllib.parse import urlsplit

import aiohttp

from . import trace_data
from .const import MAX_RESPONSE_BYTES
from .history import CURRENT
from .model import Rejected

NETWORKS = tuple(
    ip_network(n)
    for n in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "127.0.0.0/8", "fc00::/7", "::1/128")
)


def local_base(value: str) -> str:
    """Accept only a literal approved LAN/loopback address and the standard API prefix."""
    try:
        text = value.strip()
        if any(c.isspace() or ord(c) < 32 for c in text) or "\\" in text:
            raise ValueError
        parsed = urlsplit(text)
        host = ip_address(parsed.hostname or "")
        port = parsed.port
        if parsed.scheme not in {"http", "https"} or not any(host in n for n in NETWORKS):
            raise ValueError
        if (
            port == 0
            or parsed.username is not None
            or parsed.password is not None
            or parsed.query
            or parsed.fragment
        ):
            raise ValueError
        if parsed.path.rstrip("/") not in {"", "/v1"} or "%" in parsed.netloc:
            raise ValueError
        return f"{parsed.scheme}://{parsed.netloc}/v1"
    except (ValueError, AttributeError) as err:
        raise Rejected("url") from err


def structured_message(payload):
    """Treat ambiguous JSON, tool calls and unbounded free text as schema failures."""

    def unique(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError
        return obj

    try:
        choices = payload["choices"]
        if type(choices) is not list or len(choices) != 1:
            raise ValueError
        m = choices[0]["message"]
        if m.get("tool_calls") or m.get("function_call"):
            raise ValueError
        content = m["content"]
        if type(content) is not str or len(content.encode()) > 4096:
            raise ValueError
        result = json.loads(content, object_pairs_hook=unique)
        if type(result) is not dict:
            raise ValueError
        return result
    except (TypeError, IndexError, KeyError, ValueError, AttributeError, RecursionError) as err:
        raise Rejected("schema") from err


def decode_answer(payload) -> tuple[str, bool]:
    """Accept spoken responses only. No proposed actions are executed."""
    try:
        doc = structured_message(payload)
        if (
            not isinstance(doc, dict)
            or set(doc) != {"intent", "text"}
            or doc["intent"] not in {"answer", "clarify"}
        ):
            raise ValueError
        answer = doc["text"]
        if not isinstance(answer, str) or not answer.strip() or len(answer.encode()) > 3000:
            raise ValueError
        return answer.strip(), doc["intent"] == "clarify"
    except (TypeError, IndexError, KeyError, ValueError, AttributeError, RecursionError) as err:
        raise Rejected("schema") from err


def estimated_tokens(messages):
    """Conservative upper estimate with UTF-8 bytes, chat framing and 25% reserve."""
    return ((len(json.dumps(messages, ensure_ascii=False).encode()) + 64) * 5 + 3) // 4


def input_budget(settings, complexity, paid=False):
    output = (512 if complexity is True else int(complexity) if complexity else 128) if not paid else 128
    limit = min(
        4096 if complexity and not paid else 2048,
        int(settings.get("local_context_limit", 8192)) - output - 64 if not paid else 2048,
    )
    return limit, output


def prompt(
    question: str, lang: str, settings: dict, *, history=(), complexity=False, paid=False
) -> list[dict[str, str]]:
    """Prioritize the current turn; add only complete newest authorized pairs that fit."""
    style = {k: settings[k] for k in ("humor", "length", "formality", "initiative", "formal")}
    if not paid and settings.get("honorific"):
        style["honorific"] = str(settings["honorific"])[:30]
    system = (
        "You are FRIDAY, a local Home Assistant conversation assistant. Answer in "
        + lang
        + ". No live readings, device access or tools. "
        'Respond with one JSON object. Use "intent":"answer" or "intent":"clarify" '
        'and "text" for the spoken reply. Never report performing household actions. '
        "Mention uncertainty when relevant. Never invent readings or actions. Follow local permissions. "
        "No Markdown. Style: " + json.dumps(style, separators=(",", ":"))
    )
    if not paid:
        system += " Answer clear questions directly and briefly. Use prior turns for pronouns and rankings. Do not add unsolicited follow-up questions."
        if date_value := settings.get("calendar_date"):
            system += f" The local calendar date is {date_value}. Distinguish dated facts from estimates. Do not guess ages or birth dates."
        if settings.get("clarify_topic"):
            system += " Your last reply was a question, not a fact. Resolve the unanswered reference before comparing. If unknown, say so."
        if settings.get("creative_task"):
            system += " Treat fictional actions as prose. Never repeat an earlier joke."
            if settings.get("continuation"):
                system += " Apply the requested change to the most recent story, preserving unaffected details. Return the revised passage or the requested continuation."
    messages = [{"role": "system", "content": system}, {"role": "user", "content": question}]
    budget, _ = input_budget(settings, complexity, paid)
    if estimated_tokens(messages) > budget:
        raise Rejected("model_budget")
    if not paid:
        history_bytes = 0
        for q, a in reversed(history[-6:]):
            history_bytes += len(q.encode()) + len(a.encode())
            if history_bytes > 12288:
                break
            additions = [{"role": "user", "content": q}, {"role": "assistant", "content": a}]
            candidate = [messages[0], *additions, *messages[1:]]
            if estimated_tokens(candidate) > budget:
                break
            messages = candidate
    if settings.get("continuation") and len(messages) == 2:
        raise Rejected("model_budget")
    trace_data.record(history_pairs=(len(messages) - 2) // 2, input_estimate=estimated_tokens(messages))
    return messages


class Provider:
    """One inference slot, four waiting requests, transient error breaker."""

    def __init__(self, http):
        self.http = http
        self.slot = asyncio.Semaphore(1)
        self.waiting = self.running = self.calls = self.failures = 0
        self.blocked_until = 0.0
        self.status = "untested"
        self.last_observed_status = "untested"
        self.last_activity = None
        self.last_model = ""
        self.health_supported = None
        self.observed_idle = False
        self.observed_model = ""
        self.before_generate = None
        self.wake = self.cold_notice = None
        self.next_wake = 0.0
        self.management = None
        self.on_idle = self.before_slot = None
        self.on_status = None
        self.on_call = None
        self.reserve = None
        self.usage = {
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "reported_calls": 0,
            "missing_calls": 0,
            "estimated_usd": 0.0,
        }

    def set_status(self, value):
        if self.status != value:
            self.status = value
            if self.on_status:
                self.on_status()

    def record_usage(self, response, settings, paid):
        stats = response.get("usage") if isinstance(response, dict) else None
        if not isinstance(stats, dict):
            return
        a, b = stats.get("prompt_tokens"), stats.get("completion_tokens")
        if type(a) is not int or type(b) is not int or not 0 <= a <= 2**31 or not 0 <= b <= 2**31:
            return
        trace_data.record(prompt_tokens=a, completion_tokens=b)
        self.usage["reported_calls"] += 1
        self.usage["missing_calls"] -= 1
        self.usage["prompt_tokens"] += a
        self.usage["completion_tokens"] += b
        if paid:
            self.usage["estimated_usd"] += (
                a * float(settings["paid_input_price"]) + b * float(settings["paid_output_price"])
            ) / 1_000_000

    async def cold_state(self, base, token):
        self.observed_idle = False
        self.observed_model = ""
        if self.health_supported is False:
            return "unknown"
        try:
            data = await self.request(base.removesuffix("/v1"), "/health?metrics=true", token, timeout=2)
        except Rejected as err:
            if err.key in {"auth", "offline"}:
                raise
            if err.key in {"model_missing", "schema"}:
                self.health_supported = False
            trace_data.record(health_result=err.key)
            return "unknown"
        status = data.get("status") if isinstance(data, dict) else None
        idle = data.get("is_idle_unloaded") if isinstance(data, dict) else None
        if status == "error":
            raise Rejected("provider_error")
        if type(idle) is not bool or status not in ("ok", "idle", "loading", "stopped"):
            self.health_supported = False
            return "unknown"
        self.health_supported = True
        self.observed_model = data.get("model", "") if isinstance(data.get("model"), str) else ""
        metrics = data.get("metrics")
        if status == "stopped":
            observed = "offline"
        elif status == "loading":
            observed = "starting"
        elif isinstance(metrics, dict) and metrics.get("is_inferring") is True:
            observed = "busy"
        elif idle or status == "idle":
            observed = "idle_unloaded"
        else:
            observed = "ready"
        self.observed_idle = observed == "idle_unloaded" or (
            observed == "ready" and isinstance(metrics, dict) and metrics.get("is_inferring") is False
        )
        self.last_observed_status = observed
        self.set_status(observed)
        return observed

    async def request(self, base, path, token, body=None, timeout=12):
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        if (
            base != "https://api.openai.com/v1"
            and (trace := trace_data.current.get())
            and "request_id" in trace
        ):
            headers["X-Request-ID"] = trace["request_id"]
        operation = "generation" if body is not None else "models" if path == "/models" else "health"
        trace_data.record(
            http_operation=operation, http_limit_s=round(timeout, 2), transport_error="", http_status=None
        )
        if trace := trace_data.current.get():
            trace.setdefault("http_phases", []).append((operation, round(timeout, 3)))
            del trace["http_phases"][:-8]
        try:
            http = self.http() if callable(self.http) else self.http
            async with http.request(
                "POST" if body is not None else "GET",
                base + path,
                headers=headers,
                json=body,
                allow_redirects=False,
                timeout=aiohttp.ClientTimeout(total=timeout, connect=2),
            ) as response:
                trace_data.record(http_status=response.status)
                if not 200 <= response.status < 300:
                    if (
                        response.status == 503
                        and body is not None
                        and self.health_supported is True
                        and base != "https://api.openai.com/v1"
                    ):
                        # Only recognise explicit pre-admission rejections. Never retry a generic
                        # gateway error, a disconnected client or malformed response.
                        try:
                            detail = json.loads(await response.content.read(4096))["error"]["message"]
                        except TypeError, KeyError, ValueError, RecursionError:
                            detail = None
                        if detail in ("Model is not loaded", "Server not ready", "Model is loading"):
                            raise Rejected("model_loading")
                    code = {
                        401: "auth",
                        403: "auth",
                        404: "model_missing",
                        429: "busy",
                        400: "model_request",
                    }.get(response.status, "provider_error")
                    raise Rejected(code)
                buffer = bytearray()
                async for part in response.content.iter_chunked(8192):
                    if len(buffer) + len(part) > MAX_RESPONSE_BYTES:
                        raise Rejected("schema")
                    buffer.extend(part)
                return json.loads(buffer)
        except aiohttp.ConnectionTimeoutError as err:
            trace_data.record(
                transport_error="connect_timeout",
                timeout_kind="connect",
                phase_limit_s=round(min(timeout, 2), 2),
            )
            raise Rejected("offline") from err
        except TimeoutError as err:
            trace_data.record(transport_error="response_timeout")
            raise Rejected("timeout") from err
        except aiohttp.ClientConnectorError as err:
            reason = {
                errno.ECONNREFUSED: "refused",
                errno.ENETUNREACH: "unreachable",
                errno.EHOSTUNREACH: "unreachable",
            }.get(err.os_error.errno, "connection")
            trace_data.record(transport_error=reason)
            raise Rejected("offline") from err
        except aiohttp.ClientError as err:
            trace_data.record(transport_error="connection")
            raise Rejected("offline") from err
        except (ValueError, RecursionError) as err:
            raise Rejected("schema") from err

    async def models(self, url, token):
        data = await self.request(local_base(url), "/models", token, timeout=3)
        if not isinstance(data, dict) or not isinstance(data.get("data"), list):
            raise Rejected("schema")
        return [
            r["id"]
            for r in data["data"][:128]
            if isinstance(r, dict) and isinstance(r.get("id"), str) and 0 < len(r["id"]) <= 160
        ]

    async def answer(self, settings, question, lang, *, paid=False, history=(), complexity=False):
        if paid:
            quote(settings)
        return await self._generate(
            settings,
            lambda: prompt(question, lang, settings, history=history, complexity=complexity, paid=paid),
            decode_answer,
            paid=paid,
            complexity=complexity,
        )

    async def interpret(self, settings, messages_now, decode):
        return await self._generate(settings, messages_now, decode, paid=False)

    async def select_read(self, settings, messages_now, valid_refs):
        return await self._select(settings, messages_now, valid_refs, "read")

    async def select_control(self, settings, messages_now, valid_refs, action):
        """Classify an already authorized manual intent. The caller handles confirmation."""
        if action not in {"on", "off"}:
            raise Rejected("schema")
        return await self._select(settings, messages_now, valid_refs, action)

    async def _select(self, settings, messages_now, valid_refs, expected):
        def decode(payload):
            try:
                doc = structured_message(payload)
                if not isinstance(doc, dict) or set(doc) != {"intent", "target_refs"}:
                    raise ValueError
                refs = doc["target_refs"]
                if doc["intent"] == "clarify" and refs == []:
                    return None
                if (
                    doc["intent"] != expected
                    or not isinstance(refs, list)
                    or len(refs) != 1
                    or not isinstance(refs[0], str)
                    or refs[0] not in valid_refs
                ):
                    raise ValueError
                return refs[0]
            except (TypeError, IndexError, KeyError, ValueError, AttributeError, RecursionError) as err:
                raise Rejected("schema") from err

        return await self._generate(settings, messages_now, decode, paid=False)

    async def on_demand_state(self, base, token, settings, deadline):
        can_wake = self.wake and settings.get("wake_script") and settings.get("wake_base") == base
        try:
            observed = await self.cold_state(base, token)
            if can_wake and observed == "unknown":
                try:
                    await self.models(base, token)
                except Rejected as err:
                    if err.key not in {"timeout", "model_missing", "schema"}:
                        raise
                    trace_data.record(models_result=err.key)
            if observed != "offline":
                return observed
        except Rejected as err:
            if err.key != "offline" and not (can_wake and err.key == "timeout"):
                raise
        if not can_wake or monotonic() < self.next_wake:
            raise Rejected("offline")
        async with asyncio.timeout_at(deadline):
            if chat := CURRENT.get():
                chat.progress_key = "cold_notice"
            trace_data.record(stage="wake_script")
            await self.wake(base)
            trace_data.record(stage="wait_server")
            self.next_wake = monotonic() + 60
            self.set_status("starting")
            if self.cold_notice:
                self.cold_notice()
            while monotonic() < deadline:
                await asyncio.sleep(2)
                try:
                    state = await self.cold_state(base, token)
                    if state == "unknown":
                        await self.models(base, token)
                    if state != "offline":
                        return state
                except Rejected as err:
                    if err.key not in {"offline", "timeout"}:
                        raise
        raise Rejected("timeout")

    async def _generate(self, settings, messages_now, decode, *, paid, complexity=False):
        gate = self.management
        if gate:
            gate.waiters += 1
        try:
            if gate:
                with trace_data.measure("model_gate_ms"):
                    await gate.wait()
            return await self._inference(settings, messages_now, decode, paid=paid, complexity=complexity)
        finally:
            if gate:
                gate.waiters -= 1

    async def _inference(self, settings, messages_now, decode, *, paid, complexity=False):
        started_wait = monotonic()
        if self.before_slot:
            trace_data.record(stage="wait_stop")
            await self.before_slot()
        if self.before_generate is not None:
            await self.before_generate()
        if self.blocked_until > monotonic():
            raise Rejected("busy", capacity="model_backoff")
        if self.waiting >= 4:
            raise Rejected("busy", capacity="model_queue")
        base = "https://api.openai.com/v1" if paid else local_base(settings["local_url"])
        prefix = "paid" if paid else "local"
        model, token = settings[prefix + "_model"], settings[prefix + "_token"]
        if not model or (paid and not token):
            raise Rejected("paid_disabled" if paid else "model_missing")
        if complexity is True and not paid and settings.get("complex_model"):
            model = settings["complex_model"]
        automatic = bool(settings.get("auto_model") and not paid)
        cold = automatic or bool(settings.get("cold") and not paid)
        if not paid and self.cold_notice:
            self.cold_notice()
        origin = trace_data.started_at.get() or monotonic()
        normal = 15 if paid else settings.get("warm_timeout", 30)
        limit = settings.get("cold_timeout", 60) if cold else normal
        if automatic:
            limit = min(120, max(normal, limit))
        trace_data.record(time_mode="automatic" if automatic else "manual", warmup="provider_only")
        absolute = min(origin + limit, trace_data.deadline.get() or origin + limit)
        trace_data.record(stage="queue", budget_s=round(absolute - origin, 2))
        self.waiting += 1
        try:
            try:
                async with asyncio.timeout(2):
                    with trace_data.measure("model_queue_ms"):
                        await self.slot.acquire()
            except TimeoutError as err:
                trace_data.record(timeout_kind="queue", phase_limit_s=2)
                raise Rejected("busy", capacity="model_queue") from err
        finally:
            self.waiting -= 1
        self.running += 1
        confirmed = False
        try:
            if self.blocked_until > monotonic():
                raise Rejected("busy", capacity="model_backoff")
            unverified = bool(self.management and self.management.probe_required)
            check_cold = (
                unverified
                or cold
                and (
                    automatic
                    or bool(settings.get("wake_script"))
                    or self.last_activity is None
                    or self.last_model != model
                    or monotonic() - self.last_activity >= settings.get("cold_idle_minutes", 5) * 60
                )
            )
            trace_data.record(
                stage="readiness",
                status_age_s=round(monotonic() - self.last_activity, 2)
                if self.last_activity is not None
                else None,
                status_source="probe"
                if check_cold
                else "assumption"
                if self.last_activity is not None
                else "unchecked",
            )
            with trace_data.measure("readiness_ms"):
                observed = (
                    await self.on_demand_state(base, token, settings, absolute)
                    if check_cold
                    else "recent"
                    if self.last_activity is not None and self.last_model == model
                    else "unknown"
                )
            trace_data.record(model_state=observed)
            if unverified:
                if observed not in {"ready", "idle_unloaded"} or self.observed_model != model:
                    raise Rejected("maintenance_wait")
                self.management.probe_required = False
            if observed in {"offline", "busy"}:
                raise Rejected(observed)
            if (
                observed == "ready"
                and self.observed_model
                and self.observed_model.casefold() != model.casefold()
            ):
                observed = "unknown"
            cold_ceiling = absolute
            # Only a positive reply identifying this exact model warrants a shorter budget.
            confirmed = observed == "ready" and bool(self.observed_model)
            if cold and confirmed:
                absolute = min(absolute, origin + normal)
                trace_data.deadline.set(absolute)
            if not paid and (chat := CURRENT.get()) and observed in {"starting", "idle_unloaded"}:
                chat.progress_key = "cold_notice"
            trace_data.record(
                model_state=observed,
                budget_s=round(absolute - origin, 2),
                load_path="cold" if cold and not confirmed else "normal",
                model_variant="complex"
                if complexity is True and settings.get("complex_model") and not paid
                else "standard",
            )
            api_ms = 0.0
            for attempt in range(2):
                if attempt:
                    absolute = cold_ceiling
                    trace_data.deadline.set(absolute)
                    trace_data.record(
                        stage="loading",
                        load_path="retry_not_accepted",
                        rejected_status=503,
                        budget_s=round(absolute - origin, 2),
                    )
                    if chat := CURRENT.get():
                        chat.progress_key = "cold_notice"
                    with trace_data.measure("readiness_ms"):
                        async with asyncio.timeout_at(absolute):
                            await asyncio.sleep(1)
                            observed = await self.cold_state(base, token)
                    if observed in {"busy", "offline", "unknown"}:
                        raise Rejected("model_loading")
                    confirmed = False
                # Recheck any permission-sensitive payload after every wait.
                messages = messages_now()
                budget, output = input_budget(settings, complexity, paid)
                if estimated_tokens(messages) > budget:
                    raise Rejected("model_budget")
                self.set_status("starting" if observed in {"idle_unloaded", "starting"} else "busy")
                timeout = absolute - monotonic()
                if paid:
                    timeout = min(12, timeout)
                elif output > 128:
                    reserve = 16 if cold and not confirmed else 3
                    output = min(output, max(128, int((timeout - reserve) * 13)))
                if timeout <= 0:
                    raise Rejected("timeout")
                if self.reserve:
                    output = self.reserve(estimated_tokens(messages), output, attempt)
                self.calls += 1
                self.usage["missing_calls"] += 1
                if self.on_call:
                    self.on_call()
                body = {"model": model, "messages": messages, "max_tokens": output, "stream": False}
                details = trace_data.current.get()
                if details is not None:
                    role = "answer" if decode is decode_answer else "interpreter"
                    details.setdefault("model_roles", []).append(role)
                trace_data.record(
                    stage="generation",
                    model_state=observed,
                    generation_budget_s=round(timeout, 3),
                    output_limit=output,
                    model_wait_ms=round(max(0, (monotonic() - started_wait) * 1000 - api_ms), 1),
                )
                started = monotonic()
                try:
                    async with asyncio.timeout(timeout):
                        data = await self.request(base, "/chat/completions", token, body, timeout)
                    break
                except Rejected as err:
                    if err.key != "model_loading" or attempt or not cold:
                        raise
                except TimeoutError as err:
                    trace_data.record(timeout_kind="generation", phase_limit_s=round(timeout, 2))
                    raise Rejected("timeout") from err
                finally:
                    api_ms += (monotonic() - started) * 1000
                    trace_data.record(api_ms=round(api_ms, 1))
            self.record_usage(data, settings, paid)
            choices = data.get("choices") if isinstance(data, dict) else None
            if isinstance(choices, list) and any(
                isinstance(c, dict) and c.get("finish_reason") == "length" for c in choices
            ):
                raise Rejected("model_truncated")
            try:
                answer = decode(data)
            except Rejected:
                trace_data.record(response_invalid=True)
                raise
            self.last_model, self.last_activity = model, monotonic()
            self.set_status("ready")
            self.failures, self.blocked_until = 0, 0.0
            return answer
        except Rejected as err:
            if err.key == "offline":
                self.last_activity = None
            self.set_status("offline" if err.key == "offline" else "error")
            if (
                self.management
                and err.key in {"offline", "timeout", "provider_error"}
                and not (err.key == "timeout" and not confirmed)
            ):
                self.management.outcome(err.key)
            if err.key in {"offline", "timeout", "busy", "provider_error"}:
                self.failures += 1
                if self.failures >= 3 and self.blocked_until <= monotonic():
                    self.blocked_until = monotonic() + 30
            else:
                self.failures = 0
            raise
        finally:
            self.running -= 1
            self.slot.release()
            if asyncio.current_task().cancelling():
                self.last_activity = None
            if self.on_idle and not self.running and not self.waiting:
                self.on_idle()
            if self.status in {"busy", "starting", "idle_unloaded"}:
                self.set_status("untested")


def quote(settings: dict) -> float:
    """Cost ceiling based on configured USD / million tokens, never a provider invoice."""
    try:
        a, b, budget = (
            float(settings[key]) for key in ("paid_input_price", "paid_output_price", "paid_budget")
        )
        cost = (2048 * a + 128 * b) / 1_000_000
        if not all(isfinite(x) and x > 0 for x in (a, b, budget, cost)) or cost > budget:
            raise ValueError
        return cost
    except (KeyError, ValueError, TypeError, OverflowError) as err:
        raise Rejected("paid_disabled") from err
