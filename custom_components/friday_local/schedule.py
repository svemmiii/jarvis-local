"""Private persistent timer and reminder service, using one deadline per entry."""

import contextvars
import re
from datetime import datetime, timedelta
from time import monotonic, time
from uuid import uuid4

from homeassistant.exceptions import HomeAssistantError
from homeassistant.util.dt import get_default_time_zone

from .access import check_actor
from .bindings import satellites
from .const import MAX_JOBS
from .delivery import _speaker, _subject_ok, authorized_scope, deliver, destinations, room_group
from .durations import TIME_CAP, seconds
from .intents import BLOCK, clean, strip_address
from .model import Rejected, original_label, words

ACTIVE = {"active", "arrival", "paused"}
OP = {
    "delete": r"(?:loesche?|cancel|brich|entferne?|stoppe?|beende?|delete)",
    "pause": r"(?:pausiere?|pause)",
    "resume": r"(?:setze|resume|fortsetzen)",
    "extend": r"(?:verlaengere?|extend)",
    "shorten": r"(?:verkuerze?|kuerze?|shorten)",
    "status": r"(?:restzeit|wie lange|remaining|how long|status)",
}


def duration_parts(raw, language="de"):
    value, match = seconds(raw, language)
    return value, words(raw[: match.start()]), words(raw[match.end() :]), match


def tomorrow(raw, zone, now):
    match = re.search(
        r"\b(?:morgen|tomorrow)\s+(?:(?:um|at)\s+)?(\d{1,2})(?::(\d{2}))?(?:\s*(?:uhr|o.clock))?\b",
        raw,
        re.I,
    )
    if not match:
        raise Rejected("duration")
    day = datetime.fromtimestamp(now, zone).date() + timedelta(days=1)
    try:
        naive = datetime(day.year, day.month, day.day, int(match[1]), int(match[2] or 0))
    except ValueError as err:
        raise Rejected("duration") from err
    candidates = {naive.replace(tzinfo=zone, fold=fold).timestamp() for fold in (0, 1)}
    valid = [ts for ts in candidates if datetime.fromtimestamp(ts, zone).replace(tzinfo=None) == naive]
    if len(valid) != 1:
        raise Rejected("dst")
    return valid[0], match


def addressed_request(raw):
    body = strip_address(raw)
    # A trailing vocative can carry the only question mark ("…, FRIDAY?").
    return body + "?" if "?" in raw and "?" not in body else body


def timer_request(raw):
    """Remove only command framing. Duration digits, signs and names stay in the original text."""
    body = re.sub(
        r"^(?:(?:(?:(?:hey|hallo|hello)\s+)?friday|okay|ok|bitte|please)\b[\s,!]+)+",
        "",
        raw.strip(),
        flags=re.I,
    )
    body = body.rstrip(".! ").strip()
    if "?" in body[:-1]:
        raise Rejected("unsupported")
    statement = body.removesuffix("?").rstrip()
    # Drop a closing courtesy after the duration. An explicit timer name may itself end in Bitte.
    closing = re.search(r"(?:,\s*|\s+)(?:bitte|please)$", statement, re.I)
    closing_request = closing is not None and (
        closing[0].startswith(",")
        or not re.search(r"\b(?:namens|named|called|nenne ihn|nenn ihn|call it)\b", statement, re.I)
    )
    if closing_request:
        statement = statement[: closing.start()]
    german = re.fullmatch(
        r"(?:kannst du|k(?:ö|oe)nntest du|k(?:ö|oe)nn(?:en|ten) sie)\s+"
        r"(?:(?:mir|bitte)\s+)*(?P<timer>(?:einen?|den)\s+.+?)\s+(?:stellen|setzen|starten|erstellen)",
        statement,
        re.I,
    )
    if german:
        return "Stelle " + german["timer"]
    english = re.fullmatch(
        r"(?:can|could|would) you\s+(?:please\s+)?(?P<timer>(?:set|start|create)\s+(?:a|an|the)\s+.+)",
        statement,
        re.I,
    )
    if english:
        return english["timer"]
    if body.endswith("?") and not (
        closing_request and re.match(r"^timer\s+(?:für|fuer|for)\s", statement, re.I)
    ):
        raise Rejected("unsupported")
    return statement


def new_timer(raw, s, now, language="de"):
    if BLOCK.search(s) or re.search(
        r"\b(?:oder|or|dann|danach|anschliessend|and then|(?:und|and) (?:schalte?|stelle?|starte?|"
        r"loesche?|beende?|switch|turn|set|start|cancel|delete))\b",
        s,
    ):
        raise Rejected("unsupported")
    raw = timer_request(addressed_request(raw))
    delta, before, after, _ = duration_parts(raw, language)
    before = re.sub(r"^(?:(?:hey )?friday |bitte |please )+", "", before).strip()
    if re.match(r"^(?:wie|warum|was|ist|welch\w*|what|is|how|why)\b", before):
        raise Rejected("unsupported")
    bare = re.sub(
        r"^(?:(?:stell(?:e|en)?|start(?:e|en)?|setz(?:e|en)?|set|create|erstell(?:e|en)?) (?:(?:mir|bitte|please|sie) )*(?:(?:einen|den|a|the|an) )?)",
        "",
        before + " ",
    ).strip()
    # The entire prefix and suffix must describe one named timer.
    if (
        bare == before
        and not bare.startswith("timer ")
        and not (
            language == "en"
            and re.fullmatch(
                r"(?!cancel |delete |stop |pause |extend |shorten |resume )[a-z]+ timer for", bare
            )
        )
        and not re.match(r"^(?:(?:hey )?friday[, ]+|bitte |please )*[\w]+[-‐‑]timer\b", raw.strip(), re.I)
    ):
        raise Rejected("unsupported")
    ordinary = re.fullmatch(
        r"(?:(?P<name>[\w]+(?: [\w]+){0,2}) )?timer(?: (?:namens|named|called) (?P<explicit>[\w ]{1,60}))? (?:fuer|for|auf|von)",
        bare,
    )
    for_item = re.fullmatch(
        r"timer (?:fuer|for) (?:(?:mein(?:e[nms]?)?|das|die|den|my|the) )?([\w]+(?: [\w]+){0,5}) (?:fuer|for|auf|von)",
        bare,
    )
    if for_item and not after:
        name = for_item[1]
    elif ordinary:
        name = ordinary["explicit"] or ordinary["name"]
        if not name and after:
            named = re.fullmatch(
                r"(?:(?:und )?(?:nenne ihn|nenn ihn|nenne den timer)|namens|named|called|and call it) ([\w ]{1,60})",
                after,
            )
            if not named:
                raise Rejected("duration")
            name = named[1]
        elif after:
            raise Rejected("duration")
    elif bare == "" and (ending := re.fullmatch(r"(?:(?P<name>[\w ]{1,60}) )?timer", after)):
        name = ending["name"]
    else:
        raise Rejected("duration")
    return name or "Timer", now + delta, "active"


def new_reminder(raw, s, zone, now, language="de"):
    if "?" in raw or not re.match(r"^(?:erinnere? mich|erinnerung|remind me|reminder)\b", s):
        raise Rejected("unsupported")
    arrival = re.search(
        r"\b(?:wenn ich nach hause komme|when i get home|bei (?:der |meiner )?n(?:ä|ae)chsten heimkehr)\b",
        raw,
        re.I,
    )
    if arrival:
        after = raw[arrival.end() :].strip(" ,.:")
        before = re.sub(
            r"^(?:erinnere? mich|erinnerung|remind me|reminder)\s*",
            "",
            raw[: arrival.start()],
            flags=re.I,
        ).strip(" ,.:")
        name = after or before
        due, status = None, "arrival"
    elif re.search(r"\b(morgen|tomorrow)\b", s):
        due, match = tomorrow(raw, zone, now)
        name, status = raw[match.end() :], "active"
    else:
        delta, before, after, original = duration_parts(raw, language)
        if not re.search(r"\bin$", before):
            raise Rejected("duration")
        name, status = raw[original.end() :], "active"
        due = now + delta
    name = re.sub(r"^(?:(?:daran|an|to)\b[\s,:]+)+", "", name.strip(" ,.:"), flags=re.I)
    return name, due, status


def _selector(s, op, kind):
    noun = "timer" if kind == "timer" else "erinnerung|reminder"
    rest = re.sub("^" + OP[op] + r"\b", "", s, count=1).strip()
    if op in {"extend", "shorten"}:
        rest = re.sub(r"\s+(?:um|by) (?:durationmark|.+)$", "", rest)
    rest = re.sub(
        r"^(?:(?:den|meinen|dem|des|the|my|left|on|of|hat|der|die|meine|ist|mein|is|fuer|beim) )+", "", rest
    )
    rest = re.sub(r" (?:noch uebrig|noch|uebrig|ab|fort|remaining|left)$", "", rest)
    if re.fullmatch(noun, rest):
        return ""
    match = re.fullmatch(r"(.+?) (?:" + noun + r")|(?:" + noun + r") (?:namens |named |called )?(.+)", rest)
    if match:
        return (match[1] or match[2]).strip()
    return rest


def matching_jobs(jobs, s, op, kind):
    selector = _selector(s, op, kind)
    if not selector:
        return list(jobs.items())
    return [(k, j) for k, j in jobs.items() if words(j["name"]) == selector]


def choose_job(jobs, s, op, kind):
    matches = matching_jobs(jobs, s, op, kind)
    if not matches:
        raise Rejected("no_job")
    if len(matches) > 1:
        raise Rejected("name_job")
    return matches[0]


def named_time_left(s):
    """Recognize a remaining-time question and extract the user's object name."""
    match = re.fullmatch(
        r"(?:wie (?:lange|lang|viel zeit) (?:braucht|hat|laeuft)|wie (?:lange|lang) dauert) (?:mein(?:e[snmr]?)?|der|die|das) (.+?) noch(?: uebrig)?",
        s,
    )
    if not match:
        match = re.fullmatch(
            r"how (?:much time|long) (?:is )?(?:left|remaining) (?:for|on) (?:my |the )?(.+)", s
        )
    return match[1] if match else None


def is_job_followup(s):
    return bool(
        re.fullmatch(
            r"(?:mach(?:e)? den timer aus|turn (?:the timer off|off the timer)|wie lange (?:braucht er|braucht es|hat er) noch|how much longer|wie lange noch|wieviel restzeit|wie viel restzeit|how much time is left|how long left|"
            r"(?:pausiere?|loesche?|stoppe?|beende?|entferne?|cancel|pause|resume|delete) (?:ihn|sie|den|it|that)|"
            r"setze (?:ihn|sie|den) fort|brich (?:ihn|sie|den) ab|"
            r"(?:verlaengere?|verkuerze?|kuerze?|extend|shorten) (?:ihn|sie|it|that) (?:um|by) .+)",
            s,
        )
    )


def _remember(session, key):
    if session is not None:
        session.kind = "job"
        session.ids = (key,)


ORDINALS = {
    "erste": 1,
    "erster": 1,
    "erstes": 1,
    "ersten": 1,
    "first": 1,
    "zweite": 2,
    "zweiter": 2,
    "zweiten": 2,
    "second": 2,
    "dritte": 3,
    "dritten": 3,
    "third": 3,
    "vierte": 4,
    "vierter": 4,
    "fourth": 4,
}


def choice_key(s, choices):
    answer = re.sub(r"^(?:(?:der|die|das|den|the|nummer|number|option) )+", "", s.strip(" ."))
    index = int(answer) if re.fullmatch(r"[1-8]", answer) else ORDINALS.get(answer)
    if index is not None and 1 <= index <= len(choices):
        return choices[index - 1][0]
    matches = [key for key, name in choices if words(name) == answer]
    return matches[0] if len(matches) == 1 else None


def timer_summary(msg, j, seconds, changed):
    total = round(seconds)
    mins, secs = divmod(total, 60)
    status = msg.say("job_" + j["status"])
    if mins:
        span = msg.say(
            "timer_span",
            minutes=mins,
            seconds=secs,
            minute=msg.say("minute" if mins == 1 else "minutes"),
            second=msg.say("second" if secs == 1 else "seconds"),
        )
    else:
        span = msg.say("timer_secs", seconds=secs, second=msg.say("second" if secs == 1 else "seconds"))
    return msg.reply("timer_edited" if changed else "timer_left", name=j["name"], state=status, span=span)


class Scheduler:
    def __init__(self, rt):
        self.rt = rt
        self.handle = self.worker = self.arrival_task = None
        self.retry_after = 0
        self.clocks = {}

    def remaining(self, key, j):
        if j["status"] == "paused":
            return j["left"]
        if not j.get("due"):
            return 0
        if j["kind"] != "timer":
            return max(0, j["due"] - time())
        if key not in self.clocks or self.clocks[key][0] != j["due"]:
            self.clocks[key] = (j["due"], monotonic() + j["due"] - time())
        return max(0, self.clocks[key][1] - monotonic())

    def arm(self, *, devices_only=False):
        if self.handle:
            self.handle.cancel()
            self.handle = None
        if self.rt.closed:
            return
        jobs = self.rt.db.jobs.values()
        self.clocks = {
            k: c
            for k, c in self.clocks.items()
            if k in self.rt.db.jobs and self.rt.db.jobs[k]["status"] == "active"
        }
        due = [
            time() + self.remaining(k, j)
            for k, j in self.rt.db.jobs.items()
            if j["status"] == "active" and j.get("due") is not None
        ]
        due.extend(j["ended"] + 7 * 86400 for j in jobs if "ended" in j)
        if devices_only:
            due = []
        elif due:
            due = [max(self.retry_after, min(due))]
        if hasattr(self.rt, "planner"):
            due.extend(self.rt.planner.due())
        if due:
            self.handle = self.rt.hass.loop.call_later(
                max(0.03, min(due) - time()),
                self.fire,
                context=contextvars.Context(),
            )

    def arrive(self):
        if self.rt.closed or self.arrival_task and not self.arrival_task.done():
            return
        if any(j["status"] == "arrival" for j in self.rt.db.jobs.values()):
            self.arrival_task = self.rt.spawn(self._arrived(), "arrival")

    async def _arrived(self):
        rt = self.rt
        async with rt.db.lock:
            if rt.closed or rt.presence.state != "present":
                return
            jobs = {
                k: (dict(j, status="active", due=time()) if j["status"] == "arrival" else j)
                for k, j in rt.db.jobs.items()
            }
            await rt.db.commit(jobs=jobs)
        self.arm()

    def fire(self):
        self.handle = None
        if not self.rt.closed and hasattr(self.rt, "planner"):
            self.rt.planner.fire()
            self.arm(devices_only=True)
        if not self.rt.closed and not (self.worker and not self.worker.done()):
            self.worker = self.rt.spawn(self.drain(), "due")

    async def drain(self):
        rt = self.rt
        try:
            async with rt.db.lock:
                keep = {k: j for k, j in rt.db.jobs.items() if j.get("ended", time()) > time() - 7 * 86400}
                if len(keep) != len(rt.db.jobs):
                    await rt.db.commit(jobs=keep)
            for key in list(rt.db.jobs):
                async with rt.db.lock:
                    j = rt.db.jobs.get(key)
                    if rt.closed or not j or j["status"] != "active" or self.remaining(key, j) > 0:
                        continue
                    job = dict(j, status="uncertain", ended=time())
                    # Claim durably first. After a crash an ambiguous send is never retried.
                    await rt.db.commit(jobs={**rt.db.jobs, key: job})
                status = await deliver(rt, key, job)
                async with rt.db.lock:
                    if key in rt.db.jobs:
                        await rt.db.commit(jobs={**rt.db.jobs, key: dict(job, status=status)})
        except OSError, Rejected, HomeAssistantError:
            self.retry_after = time() + 60
        finally:
            self.arm()

    @staticmethod
    def is_choice(s, pending):
        return choice_key(s, pending["choices"]) is not None

    async def resolve_choice(self, actor, msg, raw, s, session, pending):
        if "?" in raw and pending["op"] != "status":
            raise Rejected("unsupported")
        key = choice_key(s, pending["choices"])
        if not key:
            raise Rejected("no_job")
        # Only the stored, scoped UUID may be acted on. Never substitute a new namesake.
        async with self.rt.db.lock:
            self.rt.check_request()
            if actor.personal:
                await check_actor(self.rt, actor)
            scope = authorized_scope(self.rt, actor, pending["kind"])
            j = self.rt.db.jobs.get(key)
            if (
                key not in self._visible_jobs({key: j}, actor, scope, pending["kind"])
                or j["status"] not in ACTIVE
            ):
                raise Rejected("no_job")
            return await self._operation(key, j, pending["op"], pending.get("delta"), msg, session)

    def _visible_jobs(self, jobs, actor, scope, kind):
        if scope in {"owner", "personal"}:
            return {
                k: j
                for k, j in jobs.items()
                if j and j["owner"] == actor.key and j["kind"] == kind and j.get("scope", "owner") == scope
            }
        # Resolve each of at most eight currently bound outputs once per request.
        allowed = {
            eid: item.identity
            for eid in satellites(self.rt.settings)
            if (item := _speaker(self.rt, eid)) and all(_subject_ok(u, eid) for u in actor.users)
        }
        group = room_group(self.rt)
        return {
            k: j
            for k, j in jobs.items()
            if j
            and j["kind"] == kind
            and j.get("scope") == "satellite"
            and j.get("service_user") == actor.users[0].id
            and j.get("speaker") in allowed
            and allowed[j["speaker"]] == j.get("speaker_identity")
            and (j["owner"] == actor.key or group and group == j.get("room_group"))
        }

    async def _operation(self, key, j, op, delta, msg, session):
        rt = self.rt
        if j["kind"] == "reminder" and op not in {"status", "delete"}:
            raise Rejected("job_state")
        remain = self.remaining(key, j)
        if op == "status":
            _remember(session, key)
            if j["status"] == "arrival":
                return msg.reply("job_list", count=1, names=msg.say("job_arrival"))
            return timer_summary(msg, j, remain, False)
        jobs = dict(rt.db.jobs)
        if op == "delete":
            del jobs[key]
        elif op == "pause" and j["status"] == "active":
            jobs[key] = dict(j, status="paused", due=None, left=remain)
        elif op == "resume" and j["status"] == "paused":
            jobs[key] = dict(j, status="active", due=time() + remain, left=0)
        elif op in {"extend", "shorten"} and j["status"] in {"paused", "active"} and delta:
            n = max(0, remain + delta * (1 if op == "extend" else -1))
            if not n:
                return msg.reply("short_timer", ask=True)
            if n > TIME_CAP:
                raise Rejected("duration")
            jobs[key] = dict(j, left=n) if j["status"] == "paused" else dict(j, due=time() + n)
        else:
            raise Rejected("job_state")
        rt.check_request()
        await rt.db.commit(jobs=jobs)
        if op != "delete":
            _remember(session, key)
        self.arm()
        if op != "delete":
            return timer_summary(msg, jobs[key], self.remaining(key, jobs[key]), True)
        if hasattr(rt, "journal") and j.get("scope") != "satellite":
            async with rt.journal.lock:
                await rt.journal.save(receipts=rt.journal.receipts(key, j, "cancelled"))
        return msg.reply("timer_cancelled", name=j["name"])

    async def handle_request(self, actor, msg, raw, s, *, session=None, reference=None):
        rt = self.rt
        raw = addressed_request(raw)
        if re.fullmatch(
            r"(?:ist (?:aktuell|gerade|noch) (?:ein|mein) timer aktiv|habe ich (?:noch )?(?:einen|einen aktiven) timer|ist (?:ein|mein|noch ein) timer (?:aktuell |noch )?aktiv|gibt es (?:noch )?.*timer|welche timer (?:laufen|sind aktiv)|is (?:a|any|my) timer (?:currently )?active|are any timers running|list timers)",
            s,
        ):
            s = "liste timer"
        elif re.fullmatch(
            r"(?:wie lange (?:laeuft|geht|braucht) (?:er|der timer|mein timer) noch|wie lange noch|how long (?:does it have left|is left|left)|how much time is left)",
            s,
        ):
            s = "restzeit timer"
        elif re.fullmatch(
            r"(?:lass(?:e)? (?:den timer|ihn)(?: von vorhin)? (?:weiterlaufen|weiter laufen)|(?:den )?timer (?:fortsetzen|weiterlaufen lassen)|resume (?:the )?(?:earlier )?timer)",
            s,
        ):
            s = "setze den timer fort"
        elif re.fullmatch(
            r"(?:mache? (?:ihn|den timer) .+ (?:laenger|kuerzer)|make it .+ (?:longer|shorter))", s
        ):
            _, span = seconds(raw, msg.lang)
            if clean(raw[: span.start()]) not in {
                "mach ihn",
                "mache ihn",
                "mach den timer",
                "mache den timer",
                "make it",
            } or clean(raw[span.end() :]) not in {"laenger", "kuerzer", "longer", "shorter"}:
                raise Rejected("duration")
            raw = (
                "verlängere timer um " if s.endswith(("laenger", "longer")) else "verkürze timer um "
            ) + raw[span.start() : span.end()]
            s = clean(raw)
        name = named_time_left(s)
        if name:
            s = "restzeit " + name
        cancel = re.fullmatch(
            r"(?:mach(?:e)?|schalte?) (.*?timer(?: (?:im|in der) [\w ]+)?) aus|turn (?:off (.*?timer(?: in the [\w ]+)?)|(.*?timer(?: in the [\w ]+)?) off)",
            s,
        )
        if cancel:
            s = "beende " + next(g for g in cancel.groups() if g)
        async with rt.db.lock:
            rt.check_request()
            ref_job = rt.db.jobs.get(reference) if reference else None
            if reference and (not ref_job or (ref_job["owner"] != actor.key and not actor.shared)):
                raise Rejected("no_job")
            kind = (
                ref_job["kind"] if ref_job else "reminder" if re.search(r"erinner|remind", s) else "timer"
            )
            if actor.personal or actor.owner:
                await check_actor(rt, actor)
            scope = authorized_scope(rt, actor, kind)
            own = self._visible_jobs(rt.db.jobs, actor, scope, kind)
            open_jobs = {k: j for k, j in own.items() if j["status"] in ACTIVE}
            if reference and reference not in open_jobs:
                if (
                    kind == "timer"
                    and reference in own
                    and "ended" in own[reference]
                    and re.match("restzeit|status|wie lange|how long", s)
                ):
                    return msg.reply("job_list", count=1, names=msg.say("job_" + own[reference]["status"]))
                raise Rejected("no_job")
            if re.match(
                r"^(?:(?:zeige?|liste|list|show)\b|(?:welche|meine|my) (?:timer|reminder|erinnerung)|(?:timer|erinnerung) (?:quittungen|receipts))",
                s,
            ):
                receipts = "quittungen" in s or "receipts" in s
                rows = [j for j in own.values() if "ended" in j] if receipts else list(open_jobs.values())
                text = ", ".join(j["name"] + " (" + msg.say("job_" + j["status"]) + ")" for j in rows[-12:])
                if not rows:
                    return msg.reply(
                        "jobs_empty"
                        if receipts
                        else "timers_empty"
                        if kind == "timer"
                        else "reminders_empty"
                    )
                if len(rows) == 1:
                    if kind == "timer" and not receipts:
                        return timer_summary(
                            msg, rows[0], self.remaining(next(iter(open_jobs)), rows[0]), False
                        )
                    return msg.reply("job_one", text=text)
                return msg.reply("job_list", count=len(rows), names=text)
            op = next((key for key, pattern in OP.items() if re.match("^" + pattern + r"\b", s)), None)
            if reference and s in {
                "wie viel restzeit",
                "wieviel restzeit",
                "how much time is left",
                "how much longer",
            }:
                op = "status"
            if op == "resume" and s.startswith("setze") and not s.endswith("fort"):
                op = None
            if op:
                if area_match := re.search(r" (?:im|in der|in the|in) ([\w ]+?)(?: (aus|ab|fort))?$", s):
                    area_name = area_match[1]
                    open_jobs = {
                        k: j for k, j in open_jobs.items() if words(j.get("area", "")) == area_name
                    }
                    reference = None
                    s = s[: area_match.start()] + (" " + area_match[2] if area_match[2] else "")
                if ("?" in raw and op != "status") or re.search(r"\b(oder|or|nicht|not)\b", s):
                    raise Rejected("unsupported")
                delta = None
                if op in {"extend", "shorten"}:
                    delta, before, after, _ = duration_parts(raw, msg.lang)
                    if re.match(r"(?:und|and)\b", after):
                        raise Rejected("unsupported")
                    if after or not re.search(r"\b(um|by)$", before):
                        raise Rejected("duration")
                    s = before + " durationmark"
                if re.search(r"\b(und|and)\b", s):
                    raise Rejected("unsupported")
                matches = [(reference, ref_job)] if reference else matching_jobs(open_jobs, s, op, kind)
                if not matches:
                    raise Rejected("no_job")
                if len(matches) > 1:
                    if session is None or len(matches) > 8:
                        raise Rejected("name_job")
                    choices = [(key, j["name"]) for key, j in matches]
                    session.pending = {
                        "type": "job_choice",
                        "choices": choices,
                        "op": op,
                        "delta": delta,
                        "kind": kind,
                    }
                    names = ", ".join(
                        f"{n}. {name}" + (f" ({open_jobs[k]['area']})" if open_jobs[k].get("area") else "")
                        for n, (k, name) in enumerate(choices, 1)
                    )
                    return msg.reply("job_choices", names=names, ask=True)
                key, j = matches[0]
                return await self._operation(key, j, op, delta, msg, session)
            if reference:
                raise Rejected("unsupported")
            if len(open_jobs) >= MAX_JOBS[kind] or len(rt.db.jobs) >= 1300:
                raise Rejected("capacity")
            if kind == "timer":
                name, due, status = new_timer(raw, s, time(), msg.lang)
                name = original_label(raw, name)
            else:
                name, due, status = new_reminder(raw, s, get_default_time_zone(), time(), msg.lang)
                if status == "arrival" and (not actor.owner or not rt.settings.get("presence_enabled")):
                    raise Rejected("no_sensor")
            if not name or len(name.encode()) > 256:
                raise Rejected("job_name")
            try:
                output = destinations(rt, actor, scope, kind)
            except Rejected as e:
                if (
                    e.key not in ("no_notify", "job_no_destination")
                    or not rt.settings.get("everyday")
                    or scope == "satellite"
                    or kind != "timer"
                ):
                    raise
                output = {"scope": scope, "local_only": True, "service_user": actor.key, "destination": ""}
            key = uuid4().hex
            job = {
                "kind": kind,
                "owner": actor.key,
                "name": name,
                "due": due,
                "status": status,
                "language": msg.lang,
                "origin": actor.channel,
                "created": time(),
                **output,
            }
            rt.check_request()
            await rt.db.commit(jobs={**rt.db.jobs, key: job})
            _remember(session, key)
            self.arm()
            return msg.reply("timer_local" if output.get("local_only") else "job_created", name=name)

    def close(self):
        if self.handle:
            self.handle.cancel()
            self.handle = None
