"""One-shot jobs. A persisted claim precedes every device call, including the first one."""

import re
from datetime import datetime, timedelta
from time import monotonic, time
from uuid import uuid4

from homeassistant.const import EVENT_CALL_SERVICE, EVENT_STATE_CHANGED
from homeassistant.core import Context, callback
from homeassistant.util.dt import get_default_time_zone

from . import trace_data
from .access import candidates, check_actor, identify, require
from .actions import switch
from .durations import UNITS, seconds
from .intents import BLOCK, QUESTION, VERB, clean, parse_command, target_matches
from .model import Rejected, words
from .policy import all_grants, effective

CLOCK = re.compile(
    r"\b(?:(heute|morgen|today|tomorrow) )?(?:um|at)\s+([0-9]{1,2})(?::([0-9]{2})|\s+(?:uhr|o.clock))\b(?:\s+Uhr)?",
    re.I,
)
TEMPORAL = re.compile(
    r"\b(?:irgendwann|spaeter|bald|morgen|abends?|nachts?|morgens|mittags?|heute|taeglich|jeden|immer|wiederholt|delay|later|tomorrow|today|tonight|sometime|every|until|bis|uhr|nachher|demnaechst|sonnen\w+|(?:mon|diens|mittwoch|donners|frei|sams|sonn)tag|[a-z]+day|sek|min|std|secs|mins|hrs)\b|\b(?:um|in|nach|at|after|for|fuer) \d|\d+\s*:\s*\d+"
)
DOMAINS = {"switch", "fan", "light"}


def civil(day, hour, minute):
    zone = get_default_time_zone()
    try:
        local = datetime(day.year, day.month, day.day, hour, minute, tzinfo=zone)
    except ValueError as exc:
        raise Rejected("plan_time") from exc
    if (
        local.utcoffset() != local.replace(fold=1).utcoffset()
        or datetime.fromtimestamp(local.timestamp(), zone) != local
    ):
        raise Rejected("plan_time")
    return local.timestamp()


def parse_time(raw, lang, now):
    if end := re.search(
        r"\b(?:bis(?: heute| morgen)?(?: um)?|until(?: today| tomorrow)?(?: at)?)\s+(\d{1,2}):(\d{2})(?:\s*Uhr)?\b",
        raw,
        re.I,
    ):
        day = datetime.fromtimestamp(now, get_default_time_zone()).date()
        if re.search(r"morgen|tomorrow", end[0], re.I):
            day += timedelta(days=1)
        when = civil(day, int(end[1]), int(end[2]))
        if not 1 <= when - now <= 86400:
            raise Rejected("plan_time")
        return "until", when, raw[: end.start()] + " " + raw[end.end() :]
    if match := CLOCK.search(raw):
        day = datetime.fromtimestamp(now, get_default_time_zone()).date()
        if (match[1] or "").lower() in {"morgen", "tomorrow"}:
            day += timedelta(days=1)
        when = civil(day, int(match[2]), int(match[3] or 0))
        if when <= now:
            raise Rejected("plan_time")
        return "clock", when, raw[: match.start()] + " " + raw[match.end() :]
    if UNITS.search(raw):
        amount, span = seconds(raw, lang)
        left, right = raw[: span.start()], raw[span.end() :]
        prefix = re.search(r"\b(für|fuer|for|in|nach|after)\s*$", left, re.I)
        if prefix:
            mode = "duration" if words(prefix[1]) in {"fuer", "for"} else "delay"
            return mode, amount, left[: prefix.start()] + " " + right
        if re.fullmatch(r"lass(?:e)? .+", clean(left)) and clean(right) == "laufen":
            return "duration", amount, re.sub(r"^lass(?:e)? ", "schalte ", clean(left)) + " ein"
        raise Rejected("plan_time")
    return (
        "",
        0,
        re.sub(
            r"\b(?:(?:heute |today )?(?:nacht|abend|night)|irgendwann|sometime|tonight|later|später|morgen|tomorrow)\b",
            " ",
            raw,
            flags=re.I,
        ),
    )


def date_text(due):
    return datetime.fromtimestamp(due, get_default_time_zone()).strftime("%d.%m. %H:%M:%S")


def stamp(state):
    if not state or state.state not in ("on", "off") or "entity_id" in state.attributes:
        raise Rejected("unavailable")
    return state.state + "|" + state.last_updated.isoformat() + "|" + state.context.id


class Planner:
    def __init__(self, rt):
        self.rt, self.store = rt, rt.journal
        self.invalid = set()
        self.listeners = []
        self.running = set()
        self.pending = {}

    @property
    def tasks(self):
        return self.store.data["tasks"]

    def watch(self):
        if not (self.pending or self.tasks):
            self.close()
        elif not self.listeners and not self.rt.closed:
            self.listeners = [
                self.rt.hass.bus.async_listen(event, self.event)
                for event in (EVENT_CALL_SERVICE, EVENT_STATE_CHANGED)
            ]

    def close(self):
        while self.listeners:
            self.listeners.pop()()

    @callback
    def event(self, event):
        if self.rt.closed:
            return
        service = event.event_type == EVENT_CALL_SERVICE
        data = event.data.get("service_data", {}) if service else event.data
        ids = data.get("entity_id") or []
        if isinstance(ids, str):
            ids = [ids]
        for key, row in {**self.tasks, **self.pending}.items():
            if key in self.invalid or event.context.id == row["context"]:
                continue
            if row["entity"] not in ids and not (
                service
                and (
                    "all" in ids
                    or row.get("device")
                    and row["device"] in (data.get("device_id") or [])
                    or ("area_id" in data or "floor_id" in data or "label_id" in data)
                    and event.data.get("domain") in DOMAINS | {"homeassistant"}
                )
            ):
                continue
            if not service and row["status"] == "starting":
                state = data.get("new_state")
                if state and state.state == "on" and not event.context.user_id:
                    continue
            self.invalid.add(key)
            self.rt.spawn(self.cancel(key, "overridden"), "external control")

    async def cancel(self, key, status, actor=None):
        async with self.store.lock:
            row = self.tasks.get(key)
            if actor:
                await check_actor(self.rt, actor)
                if not row or actor.key != row["owner"] or row["status"] != "waiting":
                    raise Rejected("no_job")
            if row:
                jobs = dict(self.tasks)
                jobs.pop(key)
                await self.store.save(tasks=jobs, receipts=self.store.receipts(key, row, status))
            self.invalid.discard(key)
            self.watch()
            self.rt.scheduler.arm()

    def validate(self, actor, item, key, row):
        require(self.rt, actor, item, 2)
        if (
            key in self.invalid
            or self.tasks.get(key) != row
            or item.identity != row["identity"]
            or item.domain not in DOMAINS
            or item.device_id != row["device"]
            or effective(self.rt, item).purpose != row["purpose"]
            or stamp(self.rt.hass.states.get(item.entity_id)) != row["stamp"]
        ):
            raise Rejected("targets_changed")

    async def review(self):
        for key, row in list(self.tasks.items()):
            if row["status"] != "waiting":
                continue
            try:
                actor = await identify(self.rt, Context(user_id=row["owner"]), None, None)
                item = self.rt.catalog.live(row["entity"])
                if not item:
                    raise Rejected("denied")
                self.validate(actor, item, key, row)
            except Rejected:
                if self.tasks.get(key) == row:
                    await self.cancel(key, "blocked")

    async def restore(self):
        self.watch()
        for key, row in list(self.tasks.items()):
            if row["status"] != "waiting" or row["due"] <= time():
                await self.cancel(key, "missed" if row["status"] == "waiting" else "uncertain")

    def due(self):
        return [
            v["due"] for k, v in self.tasks.items() if v["status"] == "waiting" and k not in self.running
        ]

    def fire(self):
        for key, row in self.tasks.items():
            if row["status"] == "waiting" and row["due"] <= time() and key not in self.running:
                self.running.add(key)
                self.rt.spawn(self.execute(key), "one shot")

    async def execute(self, key):
        status = "uncertain"
        try:
            async with self.store.lock:
                row = self.tasks.get(key)
                if not row or row["status"] != "waiting" or row["due"] > time():
                    return
                if time() - row["due"] > 2:
                    status = "missed"
                else:
                    context = Context(user_id=row["owner"])
                    row = dict(row, status="claimed", context=context.id)
                    await self.store.save(tasks={**self.tasks, key: row})
            if status != "missed":
                actor = await identify(self.rt, context, None, None)
                item = self.rt.catalog.live(row["entity"])
                if not item or not (actor.owner or actor.personal):
                    raise Rejected("denied")
                ok, _, _ = await switch(
                    self.rt,
                    actor,
                    [item],
                    row["action"],
                    None,
                    guard=lambda: self.validate(actor, item, key, row),
                )
                status = "confirmed" if ok else "uncertain"
        except Rejected, OSError:
            status = "blocked"
        finally:
            try:
                if (
                    not self.rt.closed
                    and key in self.tasks
                    and (self.tasks[key]["status"] == "claimed" or self.tasks[key]["due"] <= time())
                ):
                    await self.cancel(key, status)
            finally:
                self.running.discard(key)
                self.rt.scheduler.arm()

    async def add(self, actor, item, action, mode, value, msg, sess):
        rt = self.rt
        key = uuid4().hex
        until = value if mode == "until" else None
        if until:
            value, mode = until - time(), "duration"
        duration = mode == "duration"
        now = time()
        due = value if mode == "clock" else now + value
        if (
            action not in ("on", "off")
            or duration
            and (action != "on" or not 1 <= value <= 86400)
            or not now < due <= now + 604800
            or item.domain not in DOMAINS
        ):
            raise Rejected("plan_time")
        require(rt, actor, item, 2)
        blocked = rt.settings.get("blocked_functions", ())
        if action in blocked or duration and "off" in blocked:
            raise Rejected("feature")
        row = {
            "version": 1,
            "owner": actor.key,
            "identity": item.identity,
            "entity": item.entity_id,
            "device": item.device_id,
            "mode": mode,
            "action": "off" if duration else action,
            "due": due,
            "status": "starting" if duration else "waiting",
            "created": now,
            "stamp": stamp(rt.hass.states.get(item.entity_id)),
            "context": actor.context.id,
            "purpose": effective(rt, item).purpose,
        }
        async with self.store.lock:
            await check_actor(rt, actor)
            require(rt, actor, item, 2)
            if any(j["entity"] == item.entity_id for j in self.tasks.values()):
                raise Rejected("plan_conflict")
            if len(self.tasks) >= 32 or sum(j["owner"] == actor.key for j in self.tasks.values()) >= 8:
                raise Rejected("capacity")
            self.pending[key] = row
            self.watch()
            try:
                await self.store.save(tasks={**self.tasks, key: row})
            finally:
                self.pending.pop(key, None)
                self.watch()
        if duration:
            try:
                ok, _, _ = await switch(
                    rt, actor, [item], "on", None, guard=lambda: self.validate(actor, item, key, row)
                )
                async with self.store.lock:
                    if not ok or key in self.invalid or self.tasks.get(key) != row:
                        raise Rejected("plan_start")
                    current = rt.hass.states.get(item.entity_id)
                    if not current or current.state != "on":
                        raise Rejected("plan_start")
                    due = until or time() + value
                    if due <= time():
                        raise Rejected("plan_time")
                    row = dict(row, due=due, stamp=stamp(current), status="waiting", started=due - value)
                    await self.store.save(tasks={**self.tasks, key: row})
            except (OSError, Rejected) as exc:
                await self.cancel(key, "uncertain")
                raise Rejected("plan_start") from exc
        rt.scheduler.arm()
        await check_actor(rt, actor)
        self.validate(actor, item, key, row)
        sess.kind, sess.ids = "plan", (key,)
        sess.remember("plan_target", ((item.entity_id, item.identity),))
        trace_data.record(stage="scheduled", plan_mode=mode)
        return msg.reply(
            "plan_duration" if duration else "plan_" + action,
            name=item.name,
            when=date_text(due),
            seconds=msg.number(value),
        )

    async def change(self, actor, key, delta):
        async with self.store.lock:
            row = self.tasks.get(key)
            if (
                not row
                or row["owner"] != actor.key
                or row["status"] != "waiting"
                or row["mode"] != "duration"
                or row["due"] <= time()
                or row["due"] + delta > row["started"] + 86400
                or row["due"] + delta <= time()
            ):
                raise Rejected("plan_time")
            await check_actor(self.rt, actor)
            item = self.rt.catalog.live(row["entity"])
            if not item:
                raise Rejected("denied")
            self.validate(actor, item, key, row)
            new = dict(row, due=row["due"] + delta)
            await self.store.save(tasks={**self.tasks, key: new})
            self.rt.scheduler.arm()
            return date_text(new["due"])


async def timed(rt, actor, msg, sess, raw, s, old, ids, pending):
    planner = rt.planner
    if re.match(
        r"^(?:(?:for|since) )?(?:how long|how many (?:minutes|hours)|wie lange)\b", s
    ) and re.search(r"\b(?:gestern|heute|yesterday|today|war|waren|was|were|has been)\b", s):
        return None
    if old != "plan" and re.fullmatch(r"(?:mache? ihn|make it) .+ (?:laenger|kuerzer|longer|shorter)", s):
        return None
    if re.fullmatch(r".+ (?:modus|preset|effekt|effect|source|quelle) (?:nacht|night|abend)", s):
        return None
    listing = re.fullmatch(
        r"(?:ist (?:noch )?(?:etwas|was) geplant|was ist (?:noch )?geplant|(?:zeige?|liste|list|show) (?:meine |my )?(?:zeitauftraege|plaene|plans|scheduled actions)|anything scheduled)",
        s,
    )
    amend = old == "plan" and re.fullmatch(
        r"(?:brich das ab|abbrechen|cancel (?:it|that)|(?:mach(?:e)?|extend|verlaengere?) (?:es |das |it by )?.+)",
        s,
    )
    incomplete = pending.get("type") == "timed" and monotonic() < pending.get("expires", 0)
    hint = TEMPORAL.search(s) or UNITS.search(raw) or CLOCK.search(raw)
    device = VERB.match(s) or re.search(
        r"\b(?:ein|an|aus|on|off|einschalten|ausschalten|anschalten|laufen|anschalten|abschalten|schalte\w*|switch|turn)\b",
        s,
    )
    if not (
        listing
        or incomplete
        or amend
        and ("ab" in s or "cancel" in s or hint)
        or hint
        and device
        and not QUESTION.match(s)
        and not re.search(r"timer\b|\berinner\w*|\bremind\w*", s)
    ):
        return None
    rt.note("plan")
    if not (actor.owner or actor.personal) or BLOCK.search(s):
        raise Rejected("denied")
    await check_actor(rt, actor)
    if listing:
        lines = []
        for k, r in planner.tasks.items():
            if r["owner"] != actor.key or r["status"] != "waiting":
                continue
            i = rt.catalog.live(r["entity"])
            if i and i.identity == r["identity"]:
                require(rt, actor, i, 1)
                lines.append((k, msg.say("plan_" + r["action"], name=i.name, when=date_text(r["due"]))))
        if len(lines) == 1:
            sess.kind, sess.ids = "plan", (lines[0][0],)
        if len(lines) == 1:
            return msg.reply("one_plan", name=lines[0][1])
        if not lines:
            return msg.reply("plans_empty")
        return msg.reply("job_list", count=len(lines), names=" ".join(line for _, line in lines))
    if "?" in raw or s in {"nein", "no"}:
        raise Rejected("plan_time")
    if amend and ids:
        if s in {"brich das ab", "cancel it", "cancel that"}:
            await planner.cancel(ids[0], "cancelled", actor)
            return msg.reply("cancelled")
        if UNITS.search(raw) and (s.endswith("laenger") or s.startswith("extend it by ")):
            delta, span = seconds(raw, msg.lang)
            if clean(raw[: span.start()]) not in {
                "mach",
                "mache",
                "mach es",
                "mach das",
                "extend it by",
            } or clean(raw[span.end() :]) not in {"laenger", ""}:
                raise Rejected("plan_time")
            when = await planner.change(actor, ids[0], delta)
            sess.kind, sess.ids = "plan", ids
            return msg.reply("plan_changed", when=when)
    mode, value, rest = parse_time(raw, msg.lang, time())
    if incomplete and not clean(rest) and mode:
        if pending.get("bound"):
            return await planner.add(actor, pending["bound"], pending["action"], mode, value, msg, sess)
        if "command" not in pending:
            raise Rejected("plan_time")
        rest = pending["command"]
    if incomplete and pending.get("options") and not hint:
        hit = [i for i in pending["options"] if s in {words(i.name), words(i.area)}]
        if len(hit) != 1:
            raise Rejected("no_target")
        return await planner.add(
            actor, hit[0], pending["action"], pending["mode"], pending["value"], msg, sess
        )
    if TEMPORAL.search(clean(rest)) or UNITS.search(rest):
        raise Rejected("plan_time")
    cmd = parse_command(rest) or parse_command("schalte " + rest)
    if not cmd or cmd.action not in {"on", "off"}:
        raise Rejected("plan_time")
    if not mode:
        if cmd.target in {"es", "ihn", "sie", "it"} and old == "control" and len(ids) == 1:
            remembered = rt.catalog.live(ids[0][0])
            if not remembered or remembered.identity != ids[0][1]:
                raise Rejected("denied")
            require(rt, actor, remembered, 2)
            sess.pending = {
                "type": "timed",
                "bound": remembered,
                "action": cmd.action,
                "expires": monotonic() + 30,
            }
            return msg.reply("plan_time", ask=True)
        sess.pending = {"type": "timed", "command": rest, "expires": monotonic() + 30}
        return msg.reply("plan_time", ask=True)
    pool = await candidates(rt, actor, 2)
    if cmd.target in {"es", "ihn", "sie", "it"} and old == "control" and len(ids) == 1:
        hits = [i for i in pool if (i.entity_id, i.identity) == ids[0]]
        group = False
    else:
        from .intents import guard_exact
        from .memory import matching

        guard_exact(rt, actor, cmd.target)
        hits, group = await target_matches(cmd.target, pool, all_grants(rt))
        hits = list(dict.fromkeys(hits + matching(rt, actor, cmd.target, pool)))
    if group or not hits:
        raise Rejected("no_target")
    if len(hits) > 1:
        sess.pending = {
            "type": "timed",
            "options": hits[:8],
            "action": cmd.action,
            "mode": mode,
            "value": value,
            "expires": monotonic() + 30,
        }
        return msg.reply("which_plan", names=", ".join(i.name for i in hits[:8]), ask=True)
    return await planner.add(actor, hits[0], cmd.action, mode, value, msg, sess)
