"""One-shot jobs. A persisted claim precedes every device call, including the first one."""

import re
from datetime import datetime, timedelta
from time import monotonic, time
from uuid import uuid4

from homeassistant.const import EVENT_CALL_SERVICE, EVENT_STATE_CHANGED
from homeassistant.core import Context, callback
from homeassistant.util.dt import get_default_time_zone

from . import equipment, light_phrases, spoken, trace_data
from .access import candidates, check_actor, identify, require
from .actions import switch
from .durations import UNITS, seconds
from .intents import BLOCK, POLITE_COMMAND, QUESTION, STOP, VERB, clean, parse_command, target_matches
from .language import frame_word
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
        prefix = re.search(r"\b(für|fuer|for|in|nach|after)(?:\s+(?:genau|exakt|exactly))?\s*$", left, re.I)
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

    async def cancel(
        self, key, status, actor=None, *, expected=None, exclusive=False, expires=None, guard=None
    ):
        async with self.store.lock:
            row = self.tasks.get(key)
            if actor:
                await check_actor(self.rt, actor)
                if not row or actor.key != row["owner"]:
                    raise Rejected("no_job")
                if row["status"] != "waiting" or row["due"] <= time() or key in self.invalid:
                    raise Rejected("plan_elapsed")
                if expires is not None and monotonic() >= expires:
                    raise Rejected("no_pending")
                if (
                    expected
                    and expected != plan_stamp(key, row)
                    or exclusive
                    and len(self.owned(actor)) != 1
                ):
                    raise Rejected("targets_changed")
                item = self.rt.catalog.live(row["entity"])
                if not item or item.identity != row["identity"]:
                    raise Rejected("targets_changed")
                require(self.rt, actor, item, 1)
                self.rt.check_request()
                if guard:
                    guard()
            if row:
                jobs = dict(self.tasks)
                jobs.pop(key)
                await self.store.save(tasks=jobs, receipts=self.store.receipts(key, row, status))
            self.invalid.discard(key)
            self.watch()
            self.rt.scheduler.arm()

    def owned(self, actor):
        return [
            (key, row)
            for key, row in self.tasks.items()
            if row["owner"] == actor.key and row["status"] == "waiting"
        ]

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

    async def add(self, actor, item, action, mode, value, msg, sess, *, guard=None):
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
        disabled = rt.settings.get("disabled_actions", {}).get(item.entity_id, ())
        if action in blocked or action in disabled or duration and ("off" in blocked or "off" in disabled):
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
            if guard:
                guard()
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

                def guard_start():
                    if guard:
                        guard()
                    self.validate(actor, item, key, row)

                ok, _, _ = await switch(rt, actor, [item], "on", None, guard=guard_start)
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
        if not duration:
            sess.remember("reviewed_plan", (sess.sequence + 1, plan_stamp(key, row)))
        trace_data.record(stage="scheduled", plan_mode=mode, operation="create_plan", persisted=True)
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


CANCEL_NAMED = re.compile(
    r"(?:(?:brich|breche) (?:die |den |meine[n]? )?(?:geplante[n]? schaltung|zeitauftrag|plan|schaltauftrag) ab"
    r"|(?:stornier[e]?|loesch[e]?) (?:die |den |meine[n]? )?(?:geplante[n]? schaltung|zeitauftrag|plan|schaltauftrag)"
    r"|cancel (?:the |my )?(?:scheduled (?:action|switch|command)|plan))"
)
CANCEL_CONTEXT = re.compile(
    r"(?:(?:brich|breche) (?:das|es|den auftrag) (?:doch )?ab|(?:mach[e]?|tu) (?:das|es) (?:doch |lieber )?(?:doch )?nicht"
    r"|lass[e]? (?:es|das)(?: doch)?|stornier[e]?(?: (?:das|es))?|cancel (?:it|that)|never mind|don t do (?:it|that))"
)
UNDO_ON = re.compile(
    r"(?:(?:und )?(?:schalte?|mache?) (?:es|die|das|sie|ihn) (?:doch )?(?:wieder )?aus"
    r"|(?:und )?wieder aus|(?:turn|switch) it (?:back )?off(?: again)?)"
)


PLAN_NOUN = r"(?:(?:meine[n]?|die|den|das) )?(?:(?:geplante[n]?|vorgemerkte[n]?|letzte[n]?|ausstehende[n]?) )?(?:schaltung|zeitauftrag|schaltauftrag|plan|planung|aktion)"
CANCEL_VARIANT = re.compile(
    r"(?:(?:stornier[e]?|loesch[e]?|streich[e]?) "
    + PLAN_NOUN
    + r"|(?:ich (?:moechte|will) )?"
    + PLAN_NOUN
    + r" (?:doch )?(?:abbrechen|zuruecknehmen|loeschen|stornieren)"
    r"|cancel that scheduled (?:switch|action|command))"
)
PLAN_QUERY = re.compile(
    r"(?:(?:welche|was fuer eine) (?:aktion|schaltung) ist (?:derzeit |jetzt |noch )?(?:geplant|vorgemerkt)"
    r"|was (?:hast|hattest) du (?:jetzt )?(?:gerade )?(?:fuer mich )?geplant"
    r"|(?:kannst du |koenntest du )?(?:die |meine )?(?:aktuelle )?planung (?:nochmal )?(?:vorlesen|zeigen|auflisten)"
    r"|(?:zeige?|liste) (?:mir )?(?:meine )?(?:ausstehenden |geplanten )?(?:schaltauftraege|schaltungen|zeitauftraege)"
    r"|which (?:of my |of the )?scheduled (?:actions|switches) (?:is|are) pending)"
)


# Only complete cancellation/list grammars may consume a spelling alternative.
# Trigger, switch direction, device names, units and durations are not slots here.
PLAN_WORDS = frozenset(
    "stornieren storniere stornier abbrechen loeschen streichen zuruecknehmen "
    "zeitauftrag zeitauftraege schaltauftrag schaltauftraege schaltungen schaltung planung".split()
)
KEEP_OFF = re.compile(
    r"lass[e]? (?:die |das )?(licht|lampe|beleuchtung|es|sie) (?:doch |lieber )?aus und (?:brich|breche) "
    + PLAN_NOUN
    + r" ab"
)
FUTURE = re.compile(r"(.+?) soll (?:(an|aus)gehen|(an|ein|aus|ab)geschaltet werden)")


def plan_form(text, known):
    if (
        len(text) > 130
        or len(text.split()) > 14
        or BLOCK.search(text)
        or not re.search(r"\b(?:storn|brich|breche|zeig|list|jetzt|schalt|zeit|plan|abbrec|loesch)", text)
    ):
        return text
    parts = spoken.split_words(text.split(), PLAN_WORDS)
    fixed = []
    for part in parts:
        maybe = spoken.repair(part, PLAN_WORDS) if len(part) >= 7 else part
        fixed.append(maybe if part[:2] == maybe[:2] else part)
    candidate = " ".join(fixed)
    simple = re.sub(r"^(?:(?:okay )?dann |jetzt )", "", candidate)
    if (
        CANCEL_VARIANT.fullmatch(simple) or CANCEL_NAMED.fullmatch(simple) or PLAN_QUERY.fullmatch(simple)
    ) and spoken.preserved(text, candidate, known):
        return simple
    return text


def delay_intro(text, known):
    """Repair only a polite opening followed by the expected subject."""
    head, _, rest = text.partition(" ")
    if rest.startswith(("du ", "dass ")):
        word = frame_word(head, frozenset({"kannst", "koenntest", "wuerdest"}))
        if word != head and spoken.preserved(text, word + " " + rest, known):
            return word + " " + rest
    return text


def delayed_light(rest, known, catalog):
    """Require one unambiguous exact target in a delayed, declarative light request."""
    if not re.fullmatch(r"[\w\s,]+[.!]?", rest.strip()):
        return None
    text = clean(rest)
    m = re.fullmatch(r"(?:lasse? (.+) (angehen|ausgehen)|ich (\w+) dass (.+) (angeht|ausgeht))", text)
    if not m or (m[3] and frame_word(m[3], frozenset({"moechte"})) != "moechte"):
        return None
    target = re.sub(r"^(?:die|das|der) ", "", m[1] or m[4])
    if len(known.get(target, ())) != 1 or BLOCK.search(target) or not spoken.preserved(text, target, known):
        return None
    item = catalog.items.get(next(iter(known[target]))) if catalog is not None else None
    if not item or item.domain != "light":
        return None
    return parse_command("schalte " + target + (" ein" if (m[2] or m[5]).startswith("an") else " aus"))


def planned_command(rest, mode, known, question, *, catalog=None):
    """Parse just the action left after one validated, unmodified time span."""
    form = spoken.manual(rest, known)
    if mode == "delay":
        form = delay_intro(form, known)
        if not question and (future_light := delayed_light(rest, known, catalog)):
            return future_light
    if catalog is not None and mode in {"clock", "delay"} and not question:
        # Keep the original deadline and reuse the exact same target rules
        # only after the time parser consumed the full, valid interval.
        form = light_phrases.light_form(rest, clean(rest), catalog) or form
    if question and not POLITE_COMMAND.fullmatch(form):
        return None
    if mode in {"clock", "delay"} and not question and (future := FUTURE.fullmatch(form)):
        target = future[1]
        if (
            BLOCK.search(target)
            or QUESTION.match(target)
            or re.search(
                r"\b(?:ich|wir|er|jemand|dass|ob|sagt|sagte|will|soll|sollen|wissen|frage|zitat|warum|moechte)\b",
                target,
            )
        ):
            return None
        direction = future[2] or future[3]
        return parse_command("schalte " + target + (" ein" if direction in {"an", "ein"} else " aus"))
    command = parse_command(rest, form=form)
    if not command and not question and not QUESTION.match(form):
        command = parse_command("schalte " + rest)
    return command


# A withdrawal is scoped to an existing plan in this conversation. The
# subject has no free-text slot for names, extra instructions or time spans.
WITHDRAW_WORDS = frozenset(
    "bitte geplante geplanten angelegte angelegten erstellte erstellten vorgemerkte "
    "vorgemerkten schaltauftrag schaltplan lichtplan schaltung zeitauftrag".split()
)
WITHDRAW_SUBJECT = (
    r"(?:(?:meine[nr]?|diese[nrs]?|die|den|das) )?"
    r"(?:(?:gerade|soeben|eben) )?"
    r"(?:(?:angelegte|erstellte|geplante|vorgemerkte|letzte|neue|ausstehende)n? )?"
    r"(?:zeitauftrag|schaltauftrag|schaltplan|lichtplan|schaltung|plan|aktion|einschalten|ausschalten)"
)
WITHDRAW = re.compile(
    rf"(?:"
    rf"(?:storniere?|loesche?|streiche?) {WITHDRAW_SUBJECT}"
    rf"|(?:brich|breche) {WITHDRAW_SUBJECT} (?:komplett |wieder )?ab"
    rf"|(?:nimm|nehme) {WITHDRAW_SUBJECT} (?:wieder )?(?:zurueck|raus)"
    rf"|mache? {WITHDRAW_SUBJECT} (?:wieder )?rueckgaengig"
    rf"|{WITHDRAW_SUBJECT} (?:wieder |doch )?(?:abbrechen|zuruecknehmen|loeschen|stornieren)"
    r"|(?:cancel|remove|revoke) (?:that|my|the) (?:scheduled|planned|pending) (?:command|switch|action|switching)"
    r")"
)


def withdrawal(raw, text, known):
    """Recognize a complete cancellation, never an immediate on/off action."""
    if len(raw) > 150 or BLOCK.search(text) or not equipment.plain_choice(raw):
        return None
    if not re.search(r"plan|schalt|auftrag|aktion|scheduled|pending", text):
        return None
    parts = text.split()
    if len(parts) > 12:
        return None
    fixed = [frame_word(token, WITHDRAW_WORDS) for token in parts]
    candidate = " ".join(token for token in fixed if token != "bitte")
    if not WITHDRAW.fullmatch(candidate) or not spoken.preserved(text, candidate, known):
        return None
    if "einschalten" in fixed:
        return "on"
    if "ausschalten" in fixed:
        return "off"
    return "light" if "lichtplan" in fixed else "plan"


def plan_stamp(key, row):
    return key, row["identity"], row["due"], row["action"]


async def retract_reviewed(rt, actor, msg, sess, key, *, elliptical):
    """Bind the two-clause request to exactly the plan just displayed."""
    await check_actor(rt, actor)
    planner = rt.planner
    row = planner.tasks.get(key)
    if not row or actor.key != row["owner"] or actor.shared or sess.invalidated:
        raise Rejected("targets_changed")
    expected = plan_stamp(key, row)

    def unchanged():
        return (
            not sess.invalidated
            and planner.tasks.get(key) is row
            and row["mode"] != "duration"
            and sess.recall("reviewed_plan", 30) == (sess.sequence, expected)
            and len(planner.owned(actor)) == 1
            and not (
                elliptical
                and any(
                    job["owner"] == actor.key and job["status"] in {"active", "arrival", "paused"}
                    for job in rt.db.jobs.values()
                )
            )
        )

    def guard():
        if not unchanged():
            raise Rejected("targets_changed")

    if not unchanged():
        return msg.reply("plan_cancel_help")
    stamp, _ = sess.refs["reviewed_plan"]
    if sess.last_request < stamp:
        raise Rejected("no_pending")
    item = rt.catalog.live(row["entity"])
    if not item or item.identity != row["identity"]:
        raise Rejected("targets_changed")
    require(rt, actor, item, 1)
    rt.note("cancel_plan")
    await planner.cancel(
        key,
        "cancelled",
        actor,
        expected=expected,
        exclusive=True,
        expires=stamp + min(30, sess.ttl),
        guard=guard,
    )
    trace_data.record(plan_result="cancelled")
    return msg.reply("plan_cancelled", name=item.name, when=date_text(row["due"]))


async def cancellation(rt, actor, msg, sess, raw, s, old, ids, pending):
    """A cancellation refers only to the owner's unclaimed persisted job IDs."""
    choice = pending.get("type") == "cancel_plan"
    named = CANCEL_NAMED.fullmatch(s)
    keep_off = old == "plan" and KEEP_OFF.fullmatch(s)
    contextual = old == "plan" and (CANCEL_CONTEXT.fullmatch(s) or keep_off)
    if (
        old == "plan"
        and not pending
        and len(ids) == 1
        and re.fullmatch(r"[a-zäöüß, ]+[.!]?", raw.strip(), re.I)
        and re.fullmatch(r"(?:ne|nee|nein) lass(?:e)? (?:das|es)(?: doch)?", s)
    ):
        prior = rt.planner.tasks.get(ids[0])
        if not prior or prior["mode"] == "duration":
            raise Rejected("targets_changed")
        contextual = True
    if not choice and not BLOCK.search(s):
        normalized = re.sub(r"^(?:(?:okay )?dann |jetzt )", "", s)
        if old == "plan" and CANCEL_VARIANT.fullmatch(normalized):
            contextual = True
        if old == "plan" and re.fullmatch(
            r"(?:brich das einschalten (?:von eben )?ab|(?:ach komm )?vergiss das einschalten(?: wieder)?)",
            s,
        ):
            if not ids or rt.planner.tasks.get(ids[0], {}).get("action") != "on":
                raise Rejected("plan_elapsed")
            contextual = True
    restriction = None
    if old == "plan" and not (choice or named or contextual):
        restriction = withdrawal(raw, s, rt.catalog.exact_names)
        if restriction:
            contextual = True
    undo = old == "plan" and UNDO_ON.fullmatch(s)
    if not (named or contextual or undo or choice and equipment.fragment(s)):
        return None
    if "?" in raw or not (actor.owner or actor.personal) or actor.shared:
        raise Rejected("denied")
    await check_actor(rt, actor)
    planner = rt.planner
    rt.note("cancel_plan")
    owned = planner.owned(actor)
    if not named and not choice and (not ids or not any(key == ids[0] for key, _ in owned)):
        raise Rejected("plan_elapsed")
    if not owned:
        raise Rejected("no_job")
    if choice:
        current = dict(owned)
        options = pending["options"]
        if any(
            k not in current or plan_stamp(k, current[k]) != entry for entry in options for k in (entry[0],)
        ):
            raise Rejected("targets_changed")
        owned = [(entry[0], current[entry[0]]) for entry in options]
    items = []
    for _, row in owned:
        item = rt.catalog.live(row["entity"])
        if not item or item.identity != row["identity"]:
            raise Rejected("targets_changed")
        require(rt, actor, item, 1)
        items.append(item)
    if restriction:
        # Never turn "cancel the switch-on" into cancellation of a pending
        # switch-off or offer an incompatible job for a later choice.
        if any(row["mode"] == "duration" for _, row in owned):
            raise Rejected("targets_changed")
        if restriction in {"on", "off"} and any(row["action"] != restriction for _, row in owned):
            raise Rejected("targets_changed")
        if restriction == "light" and any(item.domain != "light" for item in items):
            raise Rejected("targets_changed")
    if keep_off:
        # A wish to leave a light off is a cancellation only for the one
        # pending switch-on. Never turn off a device to satisfy this clause.
        if len(owned) != 1 or owned[0][1]["action"] != "on":
            raise Rejected("targets_changed")
        item = items[0]
        if keep_off[1] not in {"es", "sie"} and (
            item.domain != "light"
            or any(key != item.entity_id for key in rt.catalog.exact_names.get(keep_off[1], ()))
        ):
            raise Rejected("targets_changed")
        require(rt, actor, item, 1)
        if not rt.hass.states.is_state(item.entity_id, "off"):
            raise Rejected("targets_changed")
    expires = pending["expires"] if choice else monotonic() + 30
    if choice and not named and not BLOCK.search(s):
        selected = equipment.choose(items, s, write=True, raw=raw)
        if selected:
            index = items.index(selected)
            items, owned = [selected], [owned[index]]
    if len(owned) > 1:
        sess.pending = (
            pending
            if choice
            else {
                "type": "cancel_plan",
                "options": tuple(plan_stamp(k, row) for k, row in owned),
                "expires": expires,
            }
        )
        labels = " ".join(
            f"{n}. " + msg.say("plan_" + row["action"], name=item.name, when=date_text(row["due"]))
            for n, (item, (_, row)) in enumerate(zip(items, owned, strict=True), 1)
        )
        return msg.reply("plan_cancel_choice", names=labels, ask=True)
    ((key, row),) = owned
    if undo and (row["action"] != "on" or row["mode"] == "duration"):
        sess.pending = {"type": "plan_intent", "target": plan_stamp(key, row), "expires": expires}
        return msg.reply("plan_distinguish", name=items[0].name, ask=True)
    await planner.cancel(
        key, "cancelled", actor, expected=plan_stamp(key, row), exclusive=not choice, expires=expires
    )
    trace_data.record(plan_result="cancelled")
    return msg.reply("plan_cancelled", name=items[0].name, when=date_text(row["due"]))


def prompt_schedule(sess, msg, slot):
    """The original deadline covers all missing fields, including repeated prompts."""
    sess.pending = slot
    trace_data.record(slot_reason="need_target" if len(slot["options"]) > 1 else "need_time")
    options = slot["options"]
    if len(options) > 1:
        return msg.reply("which_plan", names=equipment.source_labels(options), ask=True)
    name = options[0].name
    if slot["day"]:
        return msg.reply("plan_tomorrow_" + slot["action"], name=name, ask=True)
    return msg.reply("plan_when_" + slot["action"], name=name, ask=True)


async def resume_schedule(rt, actor, msg, sess, pending, raw, s):
    if pending.get("type") != "timed":
        return None
    if s in STOP or CANCEL_CONTEXT.fullmatch(s):
        trace_data.record(slot_reason="cancelled")
        return msg.reply("cancelled")
    if BLOCK.search(s) or "?" in raw or s.startswith(("nein ", "no ")):
        return None
    options = pending["options"]
    repeat = s in {"ja", "yes", "okay", "ok"}
    if len(options) == 1 and re.fullmatch(r"[0-9]{1,2}:[0-9]{2}(?: [Uu]hr)?[.!]?", raw.strip()):
        raw = "at " + raw.strip()
        s = clean(raw)
    time_reply = re.match(
        r"^(?:(?:heute|morgen|today|tomorrow) )?(?:in|fuer|for|nach|after|um|at|bis|until)\b", s
    )
    # A new command, timer or question closes the old write intent. A short
    # device name/ordinal may narrow only the set that was actually displayed.
    if not repeat and not (
        time_reply
        or len(options) > 1
        and equipment.fragment(s)
        and not re.search(
            r"\b(?:timer|reminder|erinnerung|rechnen|plus|minus|geteilt|mal|times|geplant|scheduled)\b", s
        )
    ):
        return None
    if not (actor.owner or actor.personal):
        raise Rejected("denied")

    def guard():
        if pending["expires"] <= monotonic():
            raise Rejected("no_pending")
        if pending["catalog"] != rt.catalog.selection_version:
            raise Rejected("targets_changed")
        for item in options:
            require(rt, actor, item, 2)
            if pending["stamps"][item.entity_id] != stamp(rt.hass.states.get(item.entity_id)):
                raise Rejected("targets_changed")

    await check_actor(rt, actor)
    guard()
    rt.note("plan")
    if repeat:
        return prompt_schedule(sess, msg, pending)
    action, mode, value = pending["action"], pending["mode"], pending["value"]
    if len(options) > 1:
        chosen = equipment.choose(options, s, write=True, raw=raw)
        if not chosen or not re.fullmatch(r"[\w\s.]+[.!]?", raw.strip()):
            return prompt_schedule(sess, msg, pending)
        if not mode:
            return prompt_schedule(sess, msg, dict(pending, options=(chosen,)))
    else:
        chosen = options[0]
        # Never reinterpret a requested future calendar day as an immediate
        # duration. Prefix a bare clock only when the original day still matches.
        day = pending["day"]
        clock = CLOCK.fullmatch(raw.strip().rstrip(".!"))
        if day:
            if not clock or (clock[1] or "").lower() in {"heute", "today"}:
                return prompt_schedule(sess, msg, pending)
            if not clock[1]:
                raw = "tomorrow " + raw.strip()
        if not re.fullmatch(r"[a-zA-ZäöüÄÖÜß0-9\s:.,]+[.!]?", raw.strip()):
            raise Rejected("plan_time")
        try:
            mode, value, rest = parse_time(raw, msg.lang, time())
        except Rejected as exc:
            if exc.key not in {"plan_time", "duration", "duration_format"}:
                raise
            return prompt_schedule(sess, msg, pending)
        if not mode or clean(rest) or mode in {"duration", "until"} and action != "on":
            return prompt_schedule(sess, msg, pending)
        if day and (
            mode != "clock" or datetime.fromtimestamp(value, get_default_time_zone()).date() != day
        ):
            raise Rejected("plan_time")
    trace_data.record(slot_reason="answered", selection="resumed")
    return await rt.planner.add(actor, chosen, action, mode, value, msg, sess, guard=guard)


async def timed(rt, actor, msg, sess, raw, s, old, ids, pending):
    planner = rt.planner
    s = plan_form(s, rt.catalog.exact_names)
    if result := await cancellation(rt, actor, msg, sess, raw, s, old, ids, pending):
        return result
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
    listing = listing or PLAN_QUERY.fullmatch(s)
    amend = old == "plan" and re.fullmatch(
        r"(?:mach(?:e)?|extend|verlaengere?) (?:es |das |it by )?.+",
        s,
    )
    # A relative percentage is not a clock time. Other temporal hints still take precedence.
    time_text = re.sub(
        r"\b(?:um|by) \d+ (?:prozent(?:punkte)?|percent(?:age points)?)\b",
        "",
        clean(raw.replace("%", " prozent ")),
    )
    hint = TEMPORAL.search(time_text) or UNITS.search(raw) or CLOCK.search(raw)
    device = VERB.match(s) or re.search(
        r"\b(?:ein|an|aus|on|off|einschalten|ausschalten|anschalten|laufen|anmachen|ausmachen|angehen|ausgehen|angeht|ausgeht|(?:an|ein|aus|ab)geschaltet|abschalten|schalte\w*|switch|turn)\b",
        s,
    )
    if not (
        listing
        or amend
        and hint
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
        return await list_reply(rt, actor, msg, sess)
    question = "?" in raw
    if question and hint:
        s = delay_intro(s, rt.catalog.exact_names)
    if s in {"nein", "no"} or (
        question
        and (
            raw.count("?") != 1
            or not raw.rstrip().endswith("?")
            or not POLITE_COMMAND.fullmatch(s)
            or amend
        )
    ):
        raise Rejected("plan_time")
    if amend and ids:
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
    # 'erst in' belongs to a delay only. Never remove any part of a name.
    timed_raw = re.sub(
        r"\berst\s+(?=in\s+\d+\s+(?:Sekunden?|Minuten?|Stunden?)\b)", "", raw, count=1, flags=re.I
    )
    if not spoken.preserved(clean(raw), clean(timed_raw), rt.catalog.exact_names):
        timed_raw = raw
    mode, value, rest = parse_time(timed_raw, msg.lang, time())
    if TEMPORAL.search(clean(rest)) or UNITS.search(rest):
        raise Rejected("plan_time")
    cmd = planned_command(rest, mode, rt.catalog.exact_names, question, catalog=rt.catalog)
    if not cmd or cmd.action not in {"on", "off"}:
        raise Rejected("plan_time")
    version = rt.catalog.selection_version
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
    if version != rt.catalog.selection_version:
        raise Rejected("targets_changed")
    if len(hits) > 8:
        raise Rejected("too_many")
    if not mode or len(hits) > 1:
        for item in hits:
            require(rt, actor, item, 2)
            if item.domain not in DOMAINS:
                raise Rejected("feature")
        day = None
        if not mode and re.search(r"\b(?:morgen|tomorrow)\b", s):
            if re.search(r"\b(?:heute|today|tonight)\b", s):
                raise Rejected("plan_time")
            day = datetime.fromtimestamp(time(), get_default_time_zone()).date() + timedelta(days=1)
        return prompt_schedule(
            sess,
            msg,
            {
                "type": "timed",
                "options": tuple(hits),
                "action": cmd.action,
                "mode": mode,
                "value": value,
                "day": day,
                "catalog": version,
                "stamps": {i.entity_id: stamp(rt.hass.states.get(i.entity_id)) for i in hits},
                "expires": monotonic() + 30,
            },
        )
    return await planner.add(actor, hits[0], cmd.action, mode, value, msg, sess)


async def list_reply(rt, actor, msg, sess):
    await check_actor(rt, actor)
    planner = rt.planner
    lines = []
    for k, r in planner.tasks.items():
        if r["owner"] != actor.key or r["status"] != "waiting":
            continue
        i = rt.catalog.live(r["entity"])
        if i and i.identity == r["identity"]:
            require(rt, actor, i, 1)
            lines.append((k, msg.say("plan_" + r["action"], name=i.name, when=date_text(r["due"]))))
    if len(lines) == 1:
        key, label = lines[0]
        sess.kind, sess.ids = "plan", (key,)
        row = planner.tasks[key]
        if row["mode"] != "duration":
            sess.remember("reviewed_plan", (sess.sequence + 1, plan_stamp(key, row)))
        return msg.reply("one_plan", name=label)
    if not lines:
        return msg.reply("plans_empty")
    return msg.reply("job_list", count=len(lines), names=" ".join(line for _, line in lines))
