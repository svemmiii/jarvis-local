"""Private persistent timer and reminder service, using one deadline per entry."""

import contextvars
import hashlib
import json
import re
from datetime import datetime, timedelta
from time import monotonic, time
from uuid import uuid4

from homeassistant.exceptions import HomeAssistantError
from homeassistant.util.dt import get_default_time_zone

from . import equipment, trace_data
from .access import check_actor
from .bindings import satellites
from .const import MAX_JOBS
from .delivery import (
    _speaker,
    _subject_ok,
    authorized_scope,
    destinations,
    dispatch,
    phone_route,
    room_group,
)
from .durations import DE, TIME_CAP, countdown_seconds, integer, seconds
from .intents import BLOCK, MULTI, POLITE_COMMAND, STOP, clean, strip_address
from .language import distance, frame_word
from .meaning import Intent, Request
from .model import Rejected, original_label, words
from .timer_questions import TimerQuestion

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
    if not match or re.match(r"\s*(?:[:.,]\s*\d|[ap]\.?\s*m\.?\b)", raw[match.end() :], re.I):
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
    # Only a final creation verb can be repaired here. Its beginning and
    # ending are fixed. The untouched request still passes the timer grammar.
    if match := re.fullmatch(
        r"(.+\s(?:einen|den)\s+timer\s+(?:für|fuer|über|ueber|auf)\s+.+)\s+(ers[a-z]{2,7}en)",
        statement,
        re.I,
    ):
        from .language import distance

        if distance(match[2].lower(), "erstellen") == 1:
            statement = match[1] + " erstellen"
    german = re.fullmatch(
        r"(?:kannst du|w(?:ü|ue)rdest du|k(?:ö|oe)nntest du|k(?:ö|oe)nn(?:en|ten) sie)\s+"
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


# Match only the words around the original, fully parsed interval. No number,
# sign, unit or named timer is reconstructed from normalized text.
TIMER_FRAME = re.compile(
    r"(?:(?:stell[e]?|start[e]?|setz[e]?|mach[e]?|erstelle?|lass[e]?|ich (?:brauche?|moechte|will)) "
    r"(?:(?:mir|mal|bitte|jetzt|fuer mich) ){0,3})?"
    r"(?:(?:(?:einen|den) )?(?:neuen )?timer (?:fuer|auf|ueber|mit|mit einer dauer von) "
    r"(?:(?:genau|die naechsten) )?@(?: laufzeit| starten| einrichten| setzen| stellen| laufen)?|"
    r"(?:einen|den) @ timer(?: starten| stellen)?)"
)
EN_TIMER_FRAME = re.compile(
    r"(?:i need|i want|start|set|create) (?:a|an) (?:timer for @|@ timer)(?: for me)?"
)


def plain_timer(before, after):
    frame = " ".join((before, "@", after)).strip()
    if not (TIMER_FRAME.fullmatch(frame) or EN_TIMER_FRAME.fullmatch(frame)):
        return False
    # Statements without an imperative must still be a request to create.
    return not frame.startswith(("den ", "einen ", "timer ")) or after in {
        "starten",
        "einrichten",
        "setzen",
        "stellen",
    }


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
    if plain_timer(clean(before), after):
        return "Timer", now + delta, "active"
    bare = re.sub(
        r"^(?:(?:stell(?:e|en)?|start(?:e|en)?|setz(?:e|en)?|set|create|erstell(?:e|en)?) (?:(?:mir|bitte|please|sie) )*(?:(?:einen|den|a|the|an) )?)",
        "",
        before + " ",
    ).strip()
    if re.fullmatch(
        r"(?:ich (?:brauche?|moechte|will) (?:einen |den )?|ein )timer (?:fuer|auf|ueber)", before
    ):
        bare = "timer fuer"
    elif re.fullmatch(
        r"(?:mache?|erstell[e]?|setz[e]?|stell[e]?|start[e]?) (?:mir )?(?:bitte )?(?:einen |den )?timer (?:mal )?(?:auf|fuer|ueber)",
        before,
    ):
        bare = "timer fuer"
    elif re.fullmatch(r"(?:stell[e]?|start[e]?|setz[e]?) (?:mir )?fuer", before) and after in {
        "einen timer",
        "den timer",
        "timer",
    }:
        bare, after = "timer fuer", ""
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
    # The purpose can precede the timer noun. Reuse the same fully
    # parsed duration. A complete imperative and one literal noun are required.
    purpose_first = re.fullmatch(
        r"(?:stelle?|starte?|setze?) (?:mir )?fuer (?:die|den|das) ([a-z]{3,30}) "
        r"(?:bitte )?(?:einen|den) timer (?:auf|fuer)",
        before,
    )
    if purpose_first and not after and language == "de":
        name = purpose_first[1]
        if (
            name in {"timer", "erinnerung", "erinnerungen", "sekunde", "sekunden", "minuten", "stunden"}
            or MULTI.search(before)
            or not re.fullmatch(r"[a-zäöüß0-9 ,]+[.!]?", raw.strip(), re.I)
        ):
            raise Rejected("duration")
    elif for_item and not after:
        name = for_item[1]
    elif ordinary:
        name = ordinary["explicit"] or ordinary["name"]
        if not name and after:
            named = re.fullmatch(
                r"(?:(?:und )?(?:nenne ihn|nenn ihn|nenne den timer)|namens|named|called|and call it) ([\w ]{1,60})",
                after,
            )
            # A trailing purpose is a name, never a second duration or instruction.
            purpose = re.fullmatch(
                r"fuer (?:(?:mein(?:e[nms]?)?|das|die|den) )?([a-z]+(?: [a-z]+){0,4})", after
            )
            if named:
                name = named[1]
            elif purpose and not re.search(
                r"\b(?:und|oder|um|nach|in|fuer|timer|morgen|heute|sekunden?|minuten?|stunden?|tage?|schalte?|stoppe?|starte?|erinnere?|loesche?|brich|mache?|stelle?|setze?|beende?)\b",
                purpose[1],
            ):
                name = purpose[1]
            else:
                raise Rejected("duration")
        elif after:
            raise Rejected("duration")
    elif bare == "" and (ending := re.fullmatch(r"(?:(?P<name>[\w ]{1,60}) )?timer", after)):
        name = ending["name"]
    else:
        raise Rejected("duration")
    return name or "Timer", now + delta, "active"


ARRIVAL_EVENT = re.compile(
    r"\b(?:wenn ich nach hause komme|when i get home|bei (?:der |meiner )?n(?:ä|ae)chsten heimkehr)\b",
    re.I,
)
REMINDER_HEADER = re.compile(r"(?:erinnere? mich|erinnerung|remind me|reminder)")


def reminder_guard(raw):
    """A supported event may consume exactly one conditional, never a negation."""
    ordinary = clean(ARRIVAL_EVENT.sub(" ", raw, count=1))
    if BLOCK.search(ordinary) or re.search(r"\b(?:oder|or|dann|danach|but|aber)\b", ordinary):
        raise Rejected("unsupported")
    if ARRIVAL_EVENT.search(raw):
        if ARRIVAL_EVENT.search(ordinary) or re.search(
            r"\b(?:in|nach|after|morgen|tomorrow|um|at|heute|today)\s+(?:\d|\w+ (?:sekund|second|minut|stund|hour|tag|day))",
            ordinary,
        ):
            raise Rejected("duration")


def new_reminder(raw, s, zone, now, language="de"):
    if "?" in raw or not re.match(r"^(?:erinnere? mich|erinnerung|remind me|reminder)\b", s):
        raise Rejected("unsupported")
    reminder_guard(raw)
    arrival = ARRIVAL_EVENT.search(raw)
    if arrival:
        after = raw[arrival.end() :].strip(" ,.:")
        before = re.sub(
            r"^(?:erinnere? mich|erinnerung|remind me|reminder)\s*",
            "",
            raw[: arrival.start()],
            flags=re.I,
        ).strip(" ,.:")
        if REMINDER_HEADER.fullmatch(clean(raw[: arrival.start()])):
            before = ""
        if before and after:
            raise Rejected("duration")
        name = after or before
        due, status = None, "arrival"
    elif re.search(r"\b(morgen|tomorrow)\b", s):
        due, match = tomorrow(raw, zone, now)
        if not REMINDER_HEADER.fullmatch(clean(raw[: match.start()])):
            raise Rejected("duration")
        name, status = raw[match.end() :], "active"
    else:
        delta, before, after, original = duration_parts(raw, language)
        if not re.fullmatch(REMINDER_HEADER.pattern + " in", clean(raw[: original.start()])):
            raise Rejected("duration")
        name, status = raw[original.end() :], "active"
        due = now + delta
    # Do not silently schedule the first half of a malformed compound duration.
    # A legitimate second duration component would already be part of the span.
    tail = clean(name)
    if (
        re.match(r"^(?:(?:und|and|in|nach|after|um|at|morgen|tomorrow)\b|\d+\b)", tail)
        or re.search(
            r"\b(?:in|nach|after) (?:\d+|[a-z]+(?: [a-z]+){0,3}) (?:sekunden?|seconds?|minuten?|minutes?|stunden?|hours?|tage?|days?)\b",
            tail,
        )
        or re.search(r"\b(?:um|at) [0-9]{1,2}(?: [0-9]{1,2}| uhr)?\b", tail)
    ):
        raise Rejected("duration")
    name = re.sub(r"^(?:(?:daran|an|to)\b[\s,:]+)+", "", name.strip(" ,.:"), flags=re.I)
    if words(name) in {"an", "daran", "to"}:
        raise Rejected("job_name")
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
    # No name was given in these whole timer frames. Keep all eligible
    # choices, including possible timers named "Wieder" or "Jetzt".
    if kind == "timer" and (
        op == "resume"
        and re.fullmatch(r"setze (?:jetzt |nun )?(?:den|meinen) timer wieder fort", s)
        or op == "delete"
        and re.fullmatch(r"brich (?:jetzt|nun) (?:den|meinen) timer ab", s)
    ):
        return list(jobs.items())
    # A purpose preposition may also belong to a literal label. Keep
    # every compatible reading, never choose between conflicting names.
    names = {selector}
    if (
        kind == "timer"
        and op == "delete"
        and (
            purpose := re.fullmatch(
                r"brich (?:den|meinen) timer fuer ((?:die |den |das )?([a-z]{3,30})) ab", s
            )
        )
    ):
        if purpose[2] not in {"timer", "alle", "beide", "anderen", "letzten", "ersten", "laufenden"}:
            names.update(purpose.groups())
    return [(k, j) for k, j in jobs.items() if words(j["name"]) in names]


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


def _remember(session, key, job=None):
    if session is not None:
        session.kind = "job"
        session.ids = (key,)
        if job and job["kind"] == "timer" and job.get("scope") != "satellite":
            session.remember("reviewed_timer", (session.sequence + 1, key, binding(job)))


def choice_key(s, choices):
    answer = re.sub(r"^(?:(?:der|die|das|den|the|nummer|number|option|nr\.?) )+", "", s.strip(" ."))
    if answer in STOP | {
        "ja",
        "nein",
        "yes",
        "no",
        "cancel",
        "ok",
        "okay",
        "timer",
        "erinnerung",
        "reminder",
    } or BLOCK.search(answer):
        return None
    index = equipment.choice_number(s)
    if index is not None:
        if index > len(choices):
            return None
        candidate = choices[index - 1][0]
        labels = equipment.choice_labels(s)
        if any(key != candidate and words(name) in labels for key, name in choices):
            return None
        return candidate
    matches = [key for key, name in choices if words(name) == answer]
    return matches[0] if len(matches) == 1 else None


def timer_summary(msg, j, seconds, changed):
    total = countdown_seconds(seconds)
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
    if changed:
        return msg.reply("timer_edited", name=j["name"], state=status, span=span)
    return msg.read_reply("timer_left", name=j["name"], state=status, span=span)


def job_output(rt, actor, scope, kind):
    """Apply the same delivery policy to direct requests and incomplete requests."""
    phone = phone_route(rt, actor.key if scope == "personal" else None, shared=scope == "satellite")
    try:
        output = destinations(rt, actor, scope, kind, phone=phone)
    except Rejected as e:
        trace_data.record(
            delivery_allowed=False,
            delivery_result="not_scheduled",
            delivery_reason=phone.reason or e.key,
        )
        if (
            e.key not in ("no_notify", "job_no_destination")
            or not rt.settings.get("everyday")
            or scope == "satellite"
            or kind != "timer"
        ):
            if e.key in {"no_notify", "job_no_destination"} and phone.reason not in {
                "",
                "no_destination",
            }:
                raise Rejected("route_" + phone.reason) from e
            raise
        output = {"scope": scope, "local_only": True, "service_user": actor.key, "destination": ""}
    return phone, output


def binding(output):
    """Retain a digest, never a service address or the phone registration."""
    return hashlib.sha256(json.dumps(output, sort_keys=True).encode()).digest()


def job_binding(rt, actor, kind):
    scope = authorized_scope(rt, actor, kind)
    return binding(job_output(rt, actor, scope, kind)[1])


def due_text(due, lang):
    local = datetime.fromtimestamp(due, get_default_time_zone())
    return local.strftime("%d.%m.%Y um %H:%M:%S" if lang == "de" else "%Y-%m-%d at %H:%M:%S")


def creation_label(msg, job):
    name = job["name"]
    kind = job["kind"]
    if kind == "timer" and name == "Timer":
        name = msg.say("job_plain_timer")
    else:
        name = msg.say("job_label_" + kind, name=name)
    if job["status"] == "arrival":
        return msg.say("job_at_arrival", name=name)
    return msg.say("job_due", name=name, when=due_text(job["due"], msg.lang))


END_REQUEST = re.compile(
    r"(?:(?:beende|stoppe?|loesche?) (?:den timer|ihn)|brich (?:den timer|ihn) ab"
    r"|(?:cancel|stop|delete) (?:(?:the )?timer|it))"
)


_WITHDRAWAL_PARTS = re.compile(
    r"(?P<desire>[a-zäöü ]{1,100}? +(?:nicht|ned|net)(?P<more> +mehr)?)"
    r"(?P<boundary> *[,.] *| +)(?P<request>[a-zäöü ]{1,100})(?P<end>[?!.]?)",
    re.I,
)
_DESIRE_VERBS = frozenset({"moechte", "will", "brauche", "brauch"})


def _withdrawal_command(part, target, *, plan, allow_polite):
    """Match the full second clause. No correction of target, negation or verb."""
    tokens = words(part["request"]).split()
    if tokens.count("jetzt") > 1 or tokens.count("bitte") > 2:
        return False
    command = " ".join(w for w in tokens if w not in {"jetzt", "bitte"})
    polite = POLITE_COMMAND.fullmatch(command)
    if polite:
        # A question about capability by itself never authorizes cancellation.
        # Require a separate, negative statement of need and a direct request.
        if not allow_polite or not command.startswith(("kannst du ", "koenntest du ", "wuerdest du ")):
            return False
        verbs = r"abbrechen|loeschen|stornieren" if plan else r"abbrechen|loeschen|stoppen|beenden"
        return bool(re.fullmatch(rf"{target} (?:{verbs})", polite[1]))
    if part["end"] == "?":
        return False
    verbs = r"storniere?|loesche?" if plan else r"stoppe?|beende|loesche?"
    return bool(re.fullmatch(rf"(?:brich {target} ab|(?:{verbs}) {target})", command))


def withdrawal_request(raw, s, *, plan=False) -> str:
    """Parse both clauses from the original transcript, including unpunctuated STT.

    'mehr' establishes the end of the negated wish. Without it only the
    legacy comma-delimited timer imperative is admissible. A correction can
    affect the desire verb, never a target, a polarity or the requested action.
    """
    if not s.startswith(("den ", "ich ", "die ", "brauch")) or len(raw) > 220:
        return ""
    part = _WITHDRAWAL_PARTS.fullmatch(raw.strip())
    if not part:
        return ""
    more = bool(part["more"])
    if not more and (plan or part["boundary"].strip() != ","):
        return ""
    desire = words(part["desire"])
    # Without a grammatical target keep the original narrow syntax. The
    # planner must additionally exclude any competing timer or reminder.
    if plan and re.fullmatch(r"brauch(?:e)? (?:ich )?(?:doch )?nicht mehr", desire):
        command = " ".join(w for w in words(part["request"]).split() if w != "bitte")
        if (
            part["end"] != "?"
            and part["boundary"].strip() == ","
            and command in {"loesch", "loesche", "stornier", "storniere"}
        ):
            return "elliptical"
        return ""
    targets = (
        (
            (r"den(?: (?:plan|schaltauftrag|zeitauftrag))?", "ihn"),
            (r"die(?: (?:geplante )?schaltung)?", "sie"),
        )
        if plan
        else ((r"den(?: timer)?", "ihn"),)
    )
    for noun, pronoun in targets:
        target = rf"(?:{noun}|{pronoun})"
        match = re.fullmatch(
            rf"(?:{noun} ([a-z]+) ich|ich ([a-z]+) {target}) (?:doch )?(?:nicht|ned|net)(?: mehr)?",
            desire,
        )
        if not match:
            continue
        verb = match[1] or match[2]
        if frame_word(verb, _DESIRE_VERBS) not in _DESIRE_VERBS:
            return ""
        # A generic "Auftrag" is a back-reference only when the first
        # clause explicitly identified the scheduled order.
        if plan and re.search(r"\b(?:schalt|zeit)auftrag\b", desire):
            target = rf"(?:{target}|den auftrag)"
        if _withdrawal_command(part, target, plan=plan, allow_polite=more and verb in _DESIRE_VERBS):
            return "bound"
    return ""


def timer_transition(raw, text):
    """Only pause/resume have a polite interrogative form. Never infer cancellation."""
    if "ihn" not in text or not re.fullmatch(r"[a-zäöüß ]+[.?!]?", raw.strip(), re.I):
        return None
    if not text.startswith(("can ", "could ", "would ")) and (polite := POLITE_COMMAND.fullmatch(text)):
        action = re.fullmatch(
            r"ihn (?:jetzt )?(?:(?:kurz )?(pausieren|anhalten)|(?:wieder )?(fortsetzen|weiterlaufen lassen))",
            polite[1],
        )
        if not action:
            return None
        operation = "pause" if action[1] else "resume"
    elif "?" not in raw and re.fullmatch(r"setze? ihn (?:wieder )?fort", text):
        operation = "resume"
    else:
        return None
    return Request(Intent.TIMER, operation, scope="self", reference_type="previous")


KEEP_NAMED_TIMER = re.compile(
    r"den timer fuer (?:die|den|das) ([a-z]{3,30}) (?:doch )?(?:nicht|auf (?:gar )?keinen fall) "
    r"(?:stoppen|abbrechen|loeschen|beenden)"
)
KEEP_TIMER = re.compile(
    r"(?:brich (?:den|meinen|diesen) timer (?:doch )?(?:nicht|auf (?:gar )?keinen fall) ab|"
    r"(?:loesche?|beende?|stoppe?) (?:den|meinen|diesen) timer (?:doch )?(?:nicht|auf (?:gar )?keinen fall)|"
    r"(?:(?:nee|nein|ne) )?(?:den|meinen|diesen) (?:laufenden |aktiven )?timer (?:doch )?"
    r"(?:nicht|auf (?:gar )?keinen fall) (?:stoppen|abbrechen|loeschen|beenden))"
)
CHECK_TIMERS = re.compile(
    r"(?:(?:ist (?:gerade |aktuell |noch )?kein timer (?:mehr )?aktiv|"
    r"laeuft (?:gerade |aktuell )?kein timer(?: mehr)?)(?: oder wie)?|"
    r"laeuft (?:gerade |aktuell |momentan )?(?:noch )?ein timer|"
    r"habe? ich (?:gerade |aktuell |momentan )?(?:noch )?einen timer (?:laufen|aktiv))"
)
ALL_TIMERS = re.compile(
    r"(?:brich (?:alle|saemtliche) (?:meine )?timer ab|(?:stoppe?|beende?|loesche?) (?:alle|saemtliche) (?:meine )?timer|(?:alle|saemtliche) (?:meine )?timer (?:abbrechen|beenden|stoppen|loeschen))"
)
RUNNING_TIMERS = re.compile(r"(bri[a-z]{2,3}) (?:alle|saemtliche) (?:meine )?timer ab die (?:noch )?laufen")
BATCH_REPLY = re.compile(r"(?:(?:brich )?(alle|beide)(?: timer)?(?: ab)?)")
TIMER_POSITION = re.compile(r"(?:(?:den|der) )?timer (?:nummer |nr\.? )?([1-9])", re.I)
UNCLEAR_CHANGE = re.compile(
    r"mache? (?:ihn|den timer) ([a-z]{3,15}) (sekunden?|minuten?|stunden?) (laenger|kuerzer)"
)


def job_slot(session, matches, op, kind, delta=None, *, end=False, expires=None):
    """Hold only the displayed IDs, labels and immutable versions until the answer."""
    session.refs.pop("job", None)
    session.pending = {
        "type": "timer_end" if end else "job_choice",
        "choices": tuple((key, j["name"]) for key, j in matches),
        "versions": tuple(binding(j) for key, j in matches),
        "op": op,
        "delta": delta,
        "kind": kind,
        "expires": expires if expires is not None else monotonic() + 30,
    }
    return session.pending


def ask_job(msg, session, slot, jobs):
    session.pending = slot
    trace_data.record(slot_reason="need_cancellation" if slot["type"] == "timer_end" else "need_job")
    if slot["type"] == "job_duration":
        return msg.reply(
            "timer_more" if slot["op"] == "extend" else "timer_less",
            name=slot["choices"][0][1],
            unit=slot["unit"].capitalize(),
            ask=True,
        )
    if slot["type"] == "timer_end":
        return msg.reply(
            "timer_end_clarify" if slot.get("conflict") else "short_timer",
            name=slot["choices"][0][1],
            ask=True,
        )
    labels = []
    for n, (key, name) in enumerate(slot["choices"], 1):
        row = jobs[key]
        area = " · " + row["area"] if row.get("area") else ""
        if row["status"] == "arrival":
            when = msg.say("job_arrival")
        elif row["status"] == "paused":
            when = msg.say("job_paused_left", seconds=countdown_seconds(row["left"]))
        else:
            when = due_text(row["due"], msg.lang)
        labels.append(f"{n}. {name} ({when}{area})")
    return msg.reply(
        "timer_cancel_choices" if slot.get("confirm_cancel") else "job_choices",
        names=", ".join(labels),
        ask=True,
    )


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
            self.clocks[key] = (j["due"], monotonic() + (j["due"] - time()))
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
                receipt = await dispatch(rt, key, job)
                async with rt.db.lock:
                    if rt.db.jobs.get(key) == job:
                        result = dict(
                            job,
                            status=receipt.status,
                            delivery_via=receipt.via,
                            delivery_reason=receipt.reason,
                        )
                        await rt.db.commit(jobs={**rt.db.jobs, key: result})
                        rt.changed("personal")
        except OSError, Rejected, HomeAssistantError:
            self.retry_after = time() + 60
        finally:
            self.arm()

    @staticmethod
    def is_choice(s, pending):
        return choice_key(s, pending["choices"]) is not None

    async def resume(self, actor, msg, raw, s, session, pending):
        """A fragment can only operate on jobs from this particular question."""
        if session.expired == "timer_end" and END_REQUEST.fullmatch(s):
            return msg.reply("no_pending")
        if pending.get("type") not in {"job_choice", "timer_end", "job_duration"}:
            return None
        trace_data.record(slot_reason="topic_change")
        if s in STOP or re.fullmatch(
            r"(?:lass(?:e)? (?:das|es)|never mind|doch nicht|mach das doch nicht)", s
        ):
            trace_data.record(slot_reason="cancelled")
            return msg.reply("cancelled")
        if BLOCK.search(s) or MULTI.search(s) or "?" in raw and pending["op"] != "status":
            return None
        if pending["type"] == "job_duration":
            text = equipment.choice_body(raw).rstrip("!. ")
            if re.fullmatch(r"(?:[a-zäöüß]+|[0-9]+) " + re.escape(pending["unit"]), text, re.I):
                delta, before, after, _ = duration_parts(text, msg.lang)
                if before or after:
                    raise Rejected("duration")
                return await self.resolve_choice(actor, msg, raw, s, session, {**pending, "delta": delta})
            if s in {"ja", "ok", "okay", "yes"} or equipment.fragment(s) and "timer" not in s.split():
                return await self.resolve_choice(actor, msg, raw, s, session, pending, retry=True)
            return None
        if pending["type"] == "job_choice" and pending["kind"] == "timer":
            if number := TIMER_POSITION.fullmatch(equipment.choice_body(raw).rstrip("!. ")):
                # Preserve conflicts with a timer literally named "Timer 2" or "2".
                index = number[1]
                conflict = any(
                    words(name) in equipment.choice_labels(s) and n != int(index)
                    for n, (_, name) in enumerate(pending["choices"], 1)
                )
                return await self.resolve_choice(
                    actor,
                    msg,
                    raw,
                    index,
                    session,
                    pending,
                    retry=conflict or not self.is_choice(index, pending),
                )
            if batch := BATCH_REPLY.fullmatch(s):
                cancel = s.startswith("brich ") and s.endswith(" ab")
                if not (cancel or s in {"beide", "alle", "beide timer", "alle timer"}):
                    raise Rejected("unsupported")
                if (
                    cancel
                    and pending["op"] != "delete"
                    or batch[1] == "beide"
                    and len(pending["choices"]) != 2
                ):
                    return await self.resolve_choice(actor, msg, raw, s, session, pending, retry=True)
                return await self.resolve_choice(actor, msg, raw, s, session, pending, batch=True)
        end = pending["type"] == "timer_end"
        retry = s in {"ja", "yes", "ok", "okay"}
        if not retry and not (end and END_REQUEST.fullmatch(s)):
            if end:
                return None
            if (
                not equipment.fragment(s)
                or re.search(
                    r"\b(?:plus|minus|geteilt|mal|times|erinnerung|reminder|timer|geplant|scheduled)\b", s
                )
            ) and not (s == "timer" or s.endswith(" timer") and self.is_choice(s, pending)):
                return None
            retry = not self.is_choice(s, pending)
        return await self.resolve_choice(actor, msg, raw, s, session, pending, retry=retry)

    def _sole_timer(self, actor, scope, key):
        own = self._visible_jobs(self.rt.db.jobs, actor, scope, "timer")
        opened = [k for k, job in own.items() if job["status"] in ACTIVE]
        if opened != [key]:
            raise Rejected("name_job")
        job = own[key]
        if job["status"] == "active" and self.remaining(key, job) <= 0:
            raise Rejected("no_job")
        return job

    async def transition(self, actor, msg, session, key, request, *, keep_name=None):
        """Revalidate a reference after waiting. A veto can never mint a fresh reference."""
        rt = self.rt
        async with rt.db.lock:
            await check_actor(rt, actor)
            rt.check_request()
            scope = authorized_scope(rt, actor, "timer")
            job = self._visible_jobs({key: rt.db.jobs.get(key)}, actor, scope, "timer").get(key)
            if not job or session.invalidated or job["status"] not in {"active", "paused"}:
                raise Rejected("no_job")
            current = (session.sequence, key, binding(job))
            rt.note("job")
            if request is None:
                if keep_name is not None and (
                    words(job["name"]) != keep_name or self._sole_timer(actor, scope, key) is not job
                ):
                    return msg.reply("timer_keep")
                # Carry only a prior inspection across the explicit veto. No
                # extension of the deadline or promotion of a creation token.
                if session.recall("reviewed_timer", 30) == current:
                    stamp, _ = session.refs["reviewed_timer"]
                    session.refs["reviewed_timer"] = (stamp, (session.sequence + 1, key, current[2]))
                session.kind, session.ids = "job", (key,)
                return msg.reply("timer_keep")
            if request.intent != Intent.TIMER or request.operation not in {"pause", "resume"}:
                raise Rejected("unsupported")
            for slot in ("reviewed_timer", "new_timer"):
                if session.recall(slot, 30) == current:
                    expiry = session.refs[slot][0] + min(30, session.ttl)
                    return await self._operation(
                        key, job, request.operation, None, msg, session, actor=actor, expires=expiry
                    )
            raise Rejected("name_job")

    async def withdrawal_end(self, actor, msg, session, key):
        rt = self.rt
        async with rt.db.lock:
            await check_actor(rt, actor)
            rt.check_request()
            job = self._sole_timer(actor, authorized_scope(rt, actor, "timer"), key)
            rt.note("job")
            # A direct retraction is bound to the preceding creation in this
            # session only. Check the version and expiry *after* taking the lock.
            recent = session.recall("new_timer", 30)
            current = (session.sequence, key, binding(job))
            reviewed = session.recall("reviewed_timer", 30)
            if not session.invalidated and (
                (recent == current and job["name"] == "Timer" and job["status"] == "active")
                or (reviewed == current and job["status"] in {"active", "paused"})
            ):
                slot = "reviewed_timer" if reviewed == current else "new_timer"
                issued = session.refs[slot][0]
                if session.last_request < issued:
                    raise Rejected("no_pending")
                expires = issued + min(30, session.ttl)
                session.refs.pop("new_timer", None)
                session.refs.pop("reviewed_timer", None)
                return await self._operation(
                    key, job, "delete", None, msg, session, actor=actor, expires=expires, withdrawal=current
                )
            slot = job_slot(session, [(key, job)], "delete", "timer", end=True)
            slot["conflict"] = True
            return ask_job(msg, session, slot, rt.db.jobs)

    async def resolve_choice(self, actor, msg, raw, s, session, pending, *, retry=False, batch=False):
        if BLOCK.search(s) or MULTI.search(s) or "?" in raw and pending["op"] != "status":
            raise Rejected("unsupported")
        if pending["type"] == "job_duration":
            key = pending["choices"][0][0]
        elif pending["type"] == "timer_end":
            key = pending["choices"][0][0] if END_REQUEST.fullmatch(s) else None
        else:
            key = choice_key(s, pending["choices"])
        if not key and not retry and not batch:
            raise Rejected("no_job")
        if not retry and pending["op"] != "status" and not equipment.plain_choice(raw):
            raise Rejected("unsupported")
        rt = self.rt
        # The expiry and permissions must still hold after waiting for a competing write.
        async with rt.db.lock:
            await check_actor(rt, actor)
            rt.check_request()
            if monotonic() >= pending["expires"]:
                raise Rejected("no_pending")
            scope = authorized_scope(rt, actor, pending["kind"])
            if pending.get("conflict"):
                self._sole_timer(actor, scope, pending["choices"][0][0])
            candidates = {k: rt.db.jobs.get(k) for k, _ in pending["choices"]}
            visible = self._visible_jobs(candidates, actor, scope, pending["kind"])
            for (candidate, _), version in zip(pending["choices"], pending["versions"], strict=True):
                job = visible.get(candidate)
                if (
                    not job
                    or job["status"] not in ACTIVE
                    or binding(job) != version
                    or job["status"] == "active"
                    and self.remaining(candidate, job) <= 0
                ):
                    raise Rejected("no_job")
            rt.note("job")
            if retry:
                return ask_job(msg, session, pending, visible)
            trace_data.record(slot_reason="answered", selection="resumed")
            session.pending = {}
            if batch:
                if any(words(j["name"]) in {"beide", "alle", s} for j in visible.values()):
                    raise Rejected("name_job")
                return await self._batch(
                    actor, scope, visible, pending["op"], msg, expires=pending["expires"]
                )
            return await self._operation(
                key,
                visible[key],
                pending["op"],
                pending.get("delta"),
                msg,
                session,
                actor=actor,
                expires=pending["expires"],
            )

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

    async def _batch(self, actor, scope, rows, op, msg, *, expires=None):
        """One locked jobs snapshot, one receipt set. Never expand a displayed list."""
        rt = self.rt
        if not rows or len(rows) > MAX_JOBS["timer"] or op not in {"delete", "pause", "resume"}:
            raise Rejected("name_job")
        if scope not in {"owner", "personal"}:
            raise Rejected("job_revoked")
        request = Request(
            Intent.TIMER, "cancel" if op == "delete" else op, target_refs=tuple(rows), scope=scope
        )

        def guard():
            rt.check_request()
            if expires is not None and monotonic() >= expires:
                raise Rejected("no_pending")
            if authorized_scope(rt, actor, "timer") != scope:
                raise Rejected("job_revoked")
            for key in request.target_refs:
                j = rows[key]
                if (
                    rt.db.jobs.get(key) != j
                    or j["owner"] != actor.key
                    or j["kind"] != "timer"
                    or j.get("scope", "owner") != scope
                    or j["status"] not in {"paused", "active"}
                    or self.remaining(key, j) <= 0
                ):
                    raise Rejected("no_job")

        guard()
        jobs = dict(rt.db.jobs)
        for key, j in rows.items():
            if request.operation == "cancel":
                del jobs[key]
            elif request.operation == "pause" and j["status"] == "active":
                jobs[key] = dict(j, status="paused", due=None, left=self.remaining(key, j))
            elif request.operation == "resume" and j["status"] == "paused":
                jobs[key] = dict(j, status="active", due=time() + j["left"], left=0)
            else:
                raise Rejected("job_state")
        await rt.db.commit(jobs=jobs, guard=guard)
        trace_data.record(persisted=True, operation=op + "_timer", target_count=len(rows))
        self.arm()
        rt.changed("personal")
        if op == "delete":
            async with rt.journal.lock:
                await rt.journal.save(receipts=rt.journal.receipt_batch(rows, "cancelled"))
        return msg.reply("timers_" + op, count=len(rows))

    async def _operation(self, key, j, op, delta, msg, session, *, actor, expires=None, withdrawal=None):
        rt = self.rt
        if j["kind"] == "reminder" and op not in {"status", "delete"}:
            raise Rejected("job_state")
        remain = self.remaining(key, j)
        if j["status"] == "active" and remain <= 0:
            raise Rejected("no_job")
        if op == "status":
            _remember(session, key, j)
            if j["status"] == "arrival":
                return msg.read_reply("job_list", count=1, names=msg.say("job_arrival"))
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
                if session is None:
                    return msg.reply("short_timer", name=j["name"])
                slot = job_slot(session, [(key, j)], "delete", "timer", end=True, expires=expires)
                return ask_job(msg, session, slot, rt.db.jobs)
            if n > TIME_CAP:
                raise Rejected("duration")
            jobs[key] = dict(j, left=n) if j["status"] == "paused" else dict(j, due=time() + n)
        else:
            raise Rejected("job_state")

        def guard():
            rt.check_request()
            if expires is not None and monotonic() >= expires:
                raise Rejected("no_pending")
            scope = authorized_scope(rt, actor, j["kind"])
            if self._visible_jobs({key: rt.db.jobs.get(key)}, actor, scope, j["kind"]).get(key) != j:
                raise Rejected("job_revoked")
            # The encoder yields before the durable write. A prior reference
            # cannot outlive invalidation or a changed timer during that gap.
            if withdrawal is not None and (
                session.invalidated or (session.sequence, key, binding(j)) != withdrawal
            ):
                raise Rejected("targets_changed")
            if j["status"] == "active" and self.remaining(key, j) <= 0:
                raise Rejected("no_job")

        guard()
        await rt.db.commit(jobs=jobs, guard=guard)
        trace_data.record(persisted=True, operation=op + "_" + j["kind"])
        if op != "delete":
            _remember(session, key, jobs[key])
        self.arm()
        if op != "delete":
            return timer_summary(msg, jobs[key], self.remaining(key, jobs[key]), True)
        if hasattr(rt, "journal") and j.get("scope") != "satellite":
            async with rt.journal.lock:
                await rt.journal.save(receipts=rt.journal.receipts(key, j, "cancelled"))
        return msg.reply("timer_cancelled", name=j["name"])

    async def running_timers(self, actor, msg, session, request, text):
        """Count live timers or resolve one explicit state-qualified cancellation."""
        rt = self.rt
        if (
            request.intent != Intent.TIMER
            or request.metric != "active"
            or request.scope != "self"
            or request.operation not in {"list", "cancel"}
            or actor.shared
            or not (actor.owner or actor.personal)
        ):
            raise Rejected("job_revoked")

        def visible():
            scope = authorized_scope(rt, actor, "timer")
            if scope not in {"owner", "personal"}:
                raise Rejected("job_revoked")
            return self._visible_jobs(rt.db.jobs, actor, scope, "timer")

        def current(own):
            return [(k, j) for k, j in own.items() if j["status"] == "active" and self.remaining(k, j) > 0]

        cancel = request.operation == "cancel"
        revision = rt.rights_revision
        # A timer can end, change or be replaced while waiting for the lock.
        snapshot = [(k, binding(j)) for k, j in current(visible())] if cancel else []
        async with rt.db.lock:
            await check_actor(rt, actor)
            rt.check_request()
            own = visible()
            matches = current(own)
            if not cancel:
                if not matches:
                    return msg.read_reply("running_none")
                if len(matches) == 1:
                    return msg.read_reply("running_one")
                return msg.read_reply("running_many", count=len(matches))
            if (
                session.invalidated
                or revision != rt.rights_revision
                or snapshot != [(k, binding(j)) for k, j in matches]
            ):
                raise Rejected("targets_changed")
            if not matches:
                raise Rejected("no_job")
            # A paused timer can literally be called "Jetzt" or "Laufenden".
            # Never reinterpret such a name as permission to delete another one.
            if (
                any(
                    j["status"] in ACTIVE
                    and (label := words(j["name"])) != "timer"
                    and label
                    and f" {label} " in f" {text} "
                    for j in own.values()
                )
                or len(matches) > 8
            ):
                raise Rejected("name_job")
            if len(matches) > 1:
                return ask_job(msg, session, job_slot(session, matches, "delete", "timer"), own)
            key, job = matches[0]
            return await self._operation(
                key,
                job,
                "delete",
                None,
                msg,
                session,
                actor=actor,
                withdrawal=(session.sequence, key, snapshot[0][1]),
            )

    async def timer_status(self, actor, msg, session, question: TimerQuestion):
        """Read only live personal timers under the jobs lock, with no creation fallback."""
        rt = self.rt
        async with rt.db.lock:
            await check_actor(rt, actor)
            rt.check_request()
            scope = authorized_scope(rt, actor, "timer")
            if scope not in {"owner", "personal"}:
                raise Rejected("job_revoked")
            own = self._visible_jobs(rt.db.jobs, actor, scope, "timer")
            live = {
                k: j
                for k, j in own.items()
                if j["status"] in {"active", "paused"} and self.remaining(k, j) > 0
            }
            if question.names:
                matches = [(k, j) for k, j in live.items() if words(j["name"]) in question.names]
            else:
                # The reference can expire while waiting. Never replace a lost or
                # completed job with the next timer in the house.
                prior = session.recall("job")
                if not prior or len(prior[0]) != 1 or prior[0][0] not in live:
                    session.refs.pop("job", None)
                    return msg.read_reply("timer_reference_missing")
                key = prior[0][0]
                matches = [(key, live[key])]
                if question.last and len(live) > 1:
                    # "Letzter" might mean last created or last discussed.
                    # Rows without a reliable order also require a choice.
                    latest = live[key].get("created", 0)
                    if not latest or any(
                        not j.get("created") or j["created"] >= latest for k, j in live.items() if k != key
                    ):
                        matches = list(live.items())
            if not matches:
                session.refs.pop("job", None)
                raise Rejected("no_job")
            if len(matches) > 8:
                session.refs.pop("job", None)
                raise Rejected("name_job")
            if len(matches) > 1:
                return ask_job(msg, session, job_slot(session, matches, "status", "timer"), live)
            key, job = matches[0]
            return await self._operation(key, job, "status", None, msg, session, actor=actor)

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
        elif (
            reference
            and session is not None
            and (unclear := UNCLEAR_CHANGE.fullmatch(s))
            and re.fullmatch(r"[a-zäöüß ]+[.!]?", raw.strip(), re.I)
            and integer(unclear[1]) is None
            and any(distance(unclear[1], number) == 1 for number in DE[1:])
        ):
            # Never silently change a numeral. Keep the direction, the unit and the
            # bound version. Ask for the complete amount, not a yes/no answer.
            async with rt.db.lock:
                await check_actor(rt, actor)
                rt.check_request()
                scope = authorized_scope(rt, actor, "timer")
                job = self._visible_jobs(rt.db.jobs, actor, scope, "timer").get(reference)
                if (
                    not job
                    or job["status"] not in {"paused", "active"}
                    or self.remaining(reference, job) <= 0
                ):
                    raise Rejected("no_job")
                slot = job_slot(
                    session, [(reference, job)], "extend" if unclear[3] == "laenger" else "shorten", "timer"
                )
                slot.update(type="job_duration", unit=unclear[2])
                return ask_job(msg, session, slot, rt.db.jobs)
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
                raise Rejected("no_job")
            if kind == "timer" and not reference and (running := RUNNING_TIMERS.fullmatch(s)):
                if not re.fullmatch(r"[a-zäöüß ]+,? *[a-zäöüß ]+[.!]?", raw.strip(), re.I):
                    raise Rejected("unsupported")
                current = {
                    k: j
                    for k, j in open_jobs.items()
                    if j["status"] == "active" and self.remaining(k, j) > 0
                }
                if not current:
                    raise Rejected("no_job")
                if running[1] == "brich":
                    return await self._batch(actor, scope, current, "delete", msg)
                if session is None or len(current) > 8 or distance(running[1], "brich") != 1:
                    raise Rejected("unsupported")
                slot = job_slot(session, list(current.items()), "delete", "timer")
                slot["confirm_cancel"] = True
                return ask_job(msg, session, slot, current)
            if kind == "timer" and not reference and ALL_TIMERS.fullmatch(s):
                if not re.fullmatch(r"[a-zäöüß ]+[.!]?", raw.strip(), re.I):
                    raise Rejected("unsupported")
                if not open_jobs:
                    return msg.read_reply("timers_empty")
                if any(
                    words(j["name"]) in {"alle", "saemtliche", "alle timer", "saemtliche timer"}
                    for j in open_jobs.values()
                ):
                    raise Rejected("name_job")
                return await self._batch(actor, scope, open_jobs, "delete", msg)
            if reference and reference not in open_jobs:
                if (
                    kind == "timer"
                    and reference in own
                    and "ended" in own[reference]
                    and re.match("restzeit|status|wie lange|how long", s)
                ):
                    return msg.read_reply(
                        "job_list", count=1, names=msg.say("job_" + own[reference]["status"])
                    )
                raise Rejected("no_job")
            if re.match(
                r"^(?:(?:zeige?|liste|list|show)\b|(?:welche|meine|my) (?:timer|reminder|erinnerung)|(?:timer|erinnerung) (?:quittungen|receipts))",
                s,
            ):
                receipts = "quittungen" in s or "receipts" in s
                if kind == "timer" and not receipts:
                    open_jobs = {k: j for k, j in open_jobs.items() if self.remaining(k, j) > 0}
                rows = [j for j in own.values() if "ended" in j] if receipts else list(open_jobs.values())
                text = ", ".join(j["name"] + " (" + msg.say("job_" + j["status"]) + ")" for j in rows[-12:])
                if not rows:
                    return msg.read_reply(
                        "jobs_empty"
                        if receipts
                        else "timers_empty"
                        if kind == "timer"
                        else "reminders_empty"
                    )
                if len(rows) == 1:
                    if kind == "timer" and not receipts:
                        _remember(session, next(iter(open_jobs)), rows[0])
                        return timer_summary(
                            msg, rows[0], self.remaining(next(iter(open_jobs)), rows[0]), False
                        )
                    return msg.read_reply("job_one", text=text)
                return msg.read_reply("job_list", count=len(rows), names=text)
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
                # A session may point to an older timer that was just inspected.
                # A relative creation time is not proof of identity.
                if (
                    reference
                    and len(open_jobs) > 1
                    and re.search(
                        r"\b(?:(?:eben|gerade|soeben|zuletzt) (?:erstellten|gestarteten|gesetzten) timer|"
                        r"timer den ich (?:gerade|eben|soeben|zuletzt) \w+ habe|"
                        r"most recent timer|timer i just (?:started|set|created))\b",
                        clean(raw),
                    )
                ):
                    reference = None
                matches = [(reference, ref_job)] if reference else matching_jobs(open_jobs, s, op, kind)
                if not matches:
                    raise Rejected("no_job")
                if len(matches) > 1:
                    if session is None or len(matches) > 8:
                        raise Rejected("name_job")
                    slot = job_slot(session, matches, op, kind, delta)
                    return ask_job(msg, session, slot, open_jobs)
                key, j = matches[0]
                return await self._operation(key, j, op, delta, msg, session, actor=actor)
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
            return await self._create(actor, msg, session, kind, name, due, status, scope)

    async def create_after_unit(self, actor, msg, session, slot, total, guard):
        """Complete a typed duration without turning private text back into a command."""
        rt = self.rt
        kind = slot["op"]
        if kind not in {"timer", "reminder"} or not 1 <= total <= TIME_CAP:
            raise Rejected("duration")
        if not (actor.owner or actor.personal):
            raise Rejected("denied")
        async with rt.db.lock:
            await check_actor(rt, actor)
            guard()
            scope = authorized_scope(rt, actor, kind)
            own = self._visible_jobs(rt.db.jobs, actor, scope, kind)
            if (
                sum(j["status"] in ACTIVE for j in own.values()) >= MAX_JOBS[kind]
                or len(rt.db.jobs) >= 1300
            ):
                raise Rejected("capacity")
            name = slot["body"] if kind == "reminder" else "Timer"
            return await self._create(
                actor,
                msg,
                session,
                kind,
                name,
                time() + total,
                "active",
                scope,
                guard=guard,
                expected=slot["delivery"],
            )

    async def _create(
        self, actor, msg, session, kind, name, due, status, scope, *, guard=None, expected=None
    ):
        """The caller holds the jobs lock and has checked scope, quota and time."""
        rt = self.rt
        if not name or len(name.encode()) > 256:
            raise Rejected("job_name")
        phone, output = job_output(rt, actor, scope, kind)
        if expected is not None and binding(output) != expected:
            raise Rejected("job_route_changed")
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
        if guard:
            guard()
        if session is not None and kind == "timer" and scope != "satellite":
            # Reserve bounded context before persisting. A failed commit leaves
            # no matching key and cannot authorise cancellation of another job.
            session.remember("new_timer", (session.sequence + 1, key, binding(job)))
        await rt.db.commit(jobs={**rt.db.jobs, key: job})
        _remember(session, key)
        self.arm()
        local = bool(output.get("local_only"))
        trace_data.record(
            operation="create_" + kind,
            persisted=True,
            delivery_allowed=not local,
            delivery_result="local_only" if local else "pending",
            delivery_reason=phone.reason if local else "ready" if phone.service else "voice_only",
        )
        rt.changed("personal")
        name = creation_label(msg, job)
        if local:
            return msg.reply("timer_local", name=name, reason=msg.say("route_" + phone.reason))
        if not phone.service:
            return msg.reply("job_voice_only", name=name)
        return msg.reply("job_voice_fallback" if output.get("voice") else "job_created", name=name)

    def close(self):
        if self.handle:
            self.handle.cancel()
            self.handle = None


# References must resolve to the current session's own open timer under the
# scheduler lock. Never guess which of several jobs was created most recently.
RECENT_TIMER = (
    r"(?:(?:den|meinen) (?:eben|gerade|soeben|zuletzt) (?:erstellten|gestarteten|gesetzten) timer|"
    r"(?:den|meinen) timer den ich (?:gerade|eben|soeben|zuletzt) (?:gestartet|erstellt|gesetzt) habe|"
    r"diesen timer|ihn)"
)
REFERENCED_OPS = (
    (
        "pausiere timer",
        re.compile(
            rf"(?:(?:pausiere?|unterbrich|halte?) {RECENT_TIMER}(?: mal)?(?: kurz)?(?: fuer mich)?(?: an)?|"
            rf"{RECENT_TIMER} (?:pausieren|anhalten|auf pause stellen))"
        ),
    ),
    (
        "beende timer",
        re.compile(
            rf"(?:(?:loesche?|entferne?|beende?|storniere?|stoppe?) (?:mir )?{RECENT_TIMER}(?: wieder| endgueltig)?|"
            rf"(?:ich (?:will|moechte) )?{RECENT_TIMER} (?:(?:will|moechte) ich )?(?:doch |wieder )?(?:loeschen|abbrechen|beenden)|"
            rf"brich {RECENT_TIMER}(?: vollstaendig)? ab|"
            r"(?:cancel|remove|delete|get rid of) (?:the|my) (?:most recent timer|timer i just (?:started|set|created))|(?:cancel|remove|delete) that timer(?: entirely)?)"
        ),
    ),
)


TIMER_WORDS = frozenset(
    "stelle stell starte setze einen neuen pausiere pause bitte vollstaendig endgueltig".split()
)


def timer_frame(raw, text, known):
    """Only alter framing words of an unnamed timer or a complete operation."""
    from .spoken import preserved

    if not re.fullmatch(r"[\w\s,‐‑-]+[.!]?", raw):
        return text
    parts = (frame_word(w, TIMER_WORDS) for w in text.split())
    candidate = " ".join(w for w in parts if w != "bitte")
    return candidate if preserved(text, candidate, known) else text


def timer_variant(raw, s, has_reference, known):
    """Only whole, affirmative requests, with no free-form name or command."""
    if re.search(r'[?„“”"«»;:/@]|[.!]\s+\S', raw) or len(raw) > 180:
        return None
    candidate = timer_frame(raw, s, known)
    if compound := re.fullmatch(
        r"((?:stell[e]?|start[e]?|setz[e]?) (?:(?:mir|fuer mich) )?einen) ([0-9]{1,5}) (sekunden?|minuten?|stunden?) timer",
        candidate,
    ):
        # Hyphenated German compounds must have both separators, never
        # a sign, range, incomplete quantity or another unit.
        match = re.fullmatch(
            r"[\w\s]+?\s+([0-9]{1,5})[-‐‑](sekunden?|minuten?|stunden?)[-‐‑]timer[.!]?", raw.strip(), re.I
        )
        if match and match[1] == compound[2]:
            return "timer", f"{compound[1]} Timer für {match[1]} {match[2]}", False
    if candidate != s and re.fullmatch(
        r"(?:stell[e]?|start[e]?|setz[e]?) (?:(?:mir|fuer mich) )?einen (?:neuen )?"
        r"(?:timer (?:fuer|auf|ueber) \d+ (?:sekunden?|minuten?|stunden?)|"
        r"\d+ (?:sekunden?|minuten?|stunden?) timer)",
        candidate,
    ):
        # Replace grammatical tokens in place, keeping all original numeric
        # tokens and separators for the strict duration parser.
        changed = re.sub(r"\b[a-zA-Z]+\b", lambda m: frame_word(m[0].lower(), TIMER_WORDS), raw)
        return "timer", changed, False
    if re.fullmatch(r"mache? (?:eine )?(?:kurze )?pause (?:bei dem|beim|mit dem) timer", candidate):
        return "pausiere timer", raw, False
    if re.fullmatch(
        r"(?:(?:beende?|stoppe?|loesche?) (?:den|meinen) (?:laufenden )?timer endgueltig|"
        r"(?:schmeiss[e]?|wirf) (?:den|meinen) timer weg)",
        candidate,
    ):
        return "beende timer", raw, False
    if has_reference:
        for command, pattern in REFERENCED_OPS:
            if pattern.fullmatch(candidate):
                return command, raw, True
    if re.fullmatch(
        r"(?:unterbrich (?:den|meinen) (?:laufenden )?timer|halte? (?:den|meinen) timer voruebergehend an)",
        s,
    ):
        return "pausiere timer", raw, False
    # Only an unambiguous creation request may use this synonym. A device
    # called Countdown has priority and cannot become a timer.
    if "countdown" not in known and re.fullmatch(
        r"(?:(?:setze?|stelle?|starte?) (?:jetzt )?einen countdown (?:fuer|auf)|"
        r"(?:set|start|create) a countdown for) [0-9]{1,5} (?:sekunden?|minuten?|stunden?|seconds?|minutes?|hours?)",
        s,
    ):
        changed = re.sub(r"\bcountdown\b", "Timer", raw, count=1, flags=re.I)
        return clean(changed), changed, False
    if re.fullmatch(
        r"(?:ich (?:brauche|will|moechte) (?:einen|den) timer (?:fuer|auf) (?:genau )?.+|"
        r"i (?:need|want) a timer for .+|(?:mach[e]?|lass[e]?|den|einen) .*\btimer\b.*)",
        s,
    ) and re.search(r"\b(?:minuten?|sekunden?|stunden?|seconds?|minutes?|hours?)\b", s):
        # The original raw text is still parsed and validated by new_timer.
        return "timer", raw, False
    return None


# A status question can only bind a timer. No open name, number, recipient,
# duration or arbitrary trailing words are accepted by this projection.
TIMER_SUBJECT = r"(?:er|der|es|(?:der |mein |dieser )?timer)"
TIME_LEFT = re.compile(
    rf"(?:wie (?:lang(?:e)?|viel zeit) (?:laeuft|geht|dauert|braucht|hat) {TIMER_SUBJECT} noch(?: uebrig)?"
    r"|wie (?:lang(?:e)?|viel zeit) ist (?:da |davon )?noch uebrig"
    r"|wie viel zeit (?:bleibt|verbleibt)(?: mir| uns)? noch(?: uebrig)?"
    r"|wie viel zeit (?:habe? ich|haben wir) noch(?: uebrig)?"
    r"|(?:was|wie) ist die restzeit"
    r"|wie viel (?:zeit )?ist (?:da )?noch auf der uhr"
    rf"|wann (?:klingelt {TIMER_SUBJECT}|ist {TIMER_SUBJECT} (?:soweit|fertig)|laeuft {TIMER_SUBJECT} ab)"
    r"|(?:sag|nenn|zeig)e?(?: mir)?(?: mal)? (?:die )?restzeit (?:vom|von dem|des) timers?)"
)


def remaining_question(raw, text, bound, known):
    """Keep the original prompt intact. Only discard particles in a closed read."""
    if not text.startswith(("und ", "wie", "was ", "wann ", "sag", "zeig", "nenn")) or not re.fullmatch(
        r"[a-zäöüß ,’']+[?!.]?", raw.strip(), re.I
    ):
        return False
    from .spoken import preserved

    phrase = text.removeprefix("und ").replace("wieviel ", "wie viel ", 1)
    phrase = phrase.replace("dauert s ", "dauert es ", 1)
    phrase = " ".join(w for w in phrase.split() if w not in {"eigentlich", "denn", "jetzt", "gerade"})
    if not TIME_LEFT.fullmatch(phrase) or not preserved(text, phrase, known):
        return False
    return bound or "timer" in phrase.split() or phrase.endswith(" timers")


def conversational_job(raw, s, has_reference, known=()):
    """Recognize a bounded timer operation without dropping a name or changing a duration."""
    if (
        len(raw) > 250
        or BLOCK.search(s)
        or re.search(r"\b(?:oder|or|dann|danach|aber|then|but|sollte|vielleicht|spaeter)\b", s)
    ):
        return None
    if (
        has_reference
        and re.fullmatch(
            r"mache? ihn (?:[a-z]+|[0-9]+) (?:sekunden?|minuten?|stunden?) (?:laenger|kuerzer)", s
        )
        and re.fullmatch(r"[a-zäöüß0-9 ]+[.!]?", raw.strip(), re.I)
    ):
        return s, raw, True
    if re.fullmatch(
        r"(?:den|meinen) timer (?:loesche?|beende?|stoppe?) (?:ihn|den)(?: wieder)?", s
    ) and re.fullmatch(r"[a-zäöüß ]+, *[a-zäöüß ]+[.!]?", raw.strip(), re.I):
        return "beende timer", raw, False
    if "countdown" in s.split():
        return timer_variant(raw, s, has_reference, known)
    if remaining_question(raw, s, has_reference, known):
        return "restzeit timer", raw, has_reference
    if not (
        re.search(
            r"\bt(?:imer|iemr|im\w{1,4}|m\w{2,4}|i? ?mer|i ?me?r| ?imer)\b|\berin\w*|\b(?:er|der|ihn) (?:jetzt )?noch\b",
            s,
        )
        or has_reference
        or (s.startswith("in ") and s.endswith(" erinnern"))
    ):
        return None
    # Spacing and transpositions in the timer noun are accepted only in the
    # job grammar. They are never substituted inside reminder messages.
    timer = re.search(r"(?<!\w)(t ?imer|ti ?mer|tim ?er|time ?r|t[a-z]{4,5})(?!\w)", raw, re.I)
    if (
        timer
        and "timer" not in s.split()
        and not re.search(r"\b(?:erin\w*|remind\w*|named|namens|called)\b", s)
    ):
        name = timer[0].lower()
        # Only spacing, a transposed pair or a repeated letter. Never turn a
        # different noun into a cancellation when a timer happens to be active.
        collapsed = re.sub(r"(.)\1", r"\1", name)
        if (
            name.replace(" ", "") == "timer"
            or collapsed == "timer"
            or sorted(name) == sorted("timer")
            and distance(name, "timer") == 1
        ):
            from .spoken import preserved

            proposal = raw[: timer.start()] + "Timer" + raw[timer.end() :]
            if preserved(s, clean(proposal), known):
                raw = proposal
                s = clean(raw)
    if variant := timer_variant(raw, s, has_reference, known):
        return variant
    if "timer" in s.split():
        # A question about remaining time never establishes a duration.
        # Return the exact minutes and seconds for either unit.
        remaining = re.fullmatch(r"wie ?viele ([a-z]{6,9}) hat (?:der |mein )?timer noch", s)
        if remaining and any(
            remaining[1].startswith(unit[:3]) and distance(remaining[1], unit) <= 1
            for unit in ("minuten", "sekunden")
        ):
            return "restzeit timer", raw, False
        if re.fullmatch(
            r"(?:(?:wie ?viel|welche) restzeit (?:hat|bleibt) (?:dem |der |mein )?timer|wie lang(?:e)? (?:ist|laeuft|geht) (?:der |mein )?timer (?:jetzt )?noch(?: aktiv)?|wie ?viel zeit bleibt (?:mir |uns )?(?:noch )?(?:auf|bei) (?:dem |meinem )?timer|(?:what time|how much time|how long) is (?:left|remaining) on (?:the |my )?timer)",
            s,
        ):
            return "restzeit timer", raw, False
        if "?" not in raw:
            if phrase := re.fullmatch(r"(?:(?:meinen|den|diesen) )?timer (?:jetzt )?([a-z]{7,11})", s):
                operation = phrase[1]
                for word, command in (
                    ("pausieren", "pausiere timer"),
                    ("anhalten", "pausiere timer"),
                    ("fortsetzen", "setze den timer fort"),
                ):
                    if (
                        operation[:3] == word[:3]
                        and operation.endswith("n")
                        and distance(operation, word) <= 1
                        and operation not in known
                    ):
                        return command, raw, s.startswith("diesen ")
            if re.fullmatch(
                r"(?:(?:pausiere?|halte?) (?:meinen |den |diesen )?(?:laufenden )?timer(?: mal)?(?: fuer mich)?(?: kurz)?(?: an)?|(?:ich (?:will|moechte) )?(?:(?:den|meinen) )?timer (?:jetzt )?(?:pausieren|anhalten)|pause (?:the |my )?(?:current )?timer(?: i just set)?)",
                s,
            ):
                return "pausiere timer", raw, "i just set" in s
            if re.fullmatch(
                r"(?:(?:brich|loesche?|stoppe?|beende?) (?:meinen |den |diesen )?(?:laufenden )?timer(?: von eben)?(?: ab)?|cancel (?:my |the )?current timer)",
                s,
            ):
                return "beende timer", raw, "von eben" in s or "diesen" in s
            if re.fullmatch(
                r"(?:der |mein )?timer (?:kann weg|ist erledigt) (?:beende|loesche|stoppe) ihn", s
            ):
                return "beende timer", raw, True
        # A misspelt starter is accepted only with the full creation header.
        head = re.match(r"^([a-zA-Z]+) (?=(?:mir )?(?:einen|den) timer (?:für|fuer|auf) )", raw, re.I)
        if head and head[1].lower().startswith("st") and distance(head[1].lower(), "starte") == 1:
            raw = "Starte " + raw[head.end() :]
        if re.search(r"\b(?:stelle|setze|starte|mach|erstelle|ich|timer)\b", s):
            return clean(raw), raw, False
    if has_reference and re.fullmatch(
        r"(?:wie lang(?:e)? (?:laeuft|geht|braucht) (?:er|der|es) (?:jetzt )?noch|wie ?viel zeit bleibt (?:mir|uns)(?: noch)?|wie ?viel zeit bleibt noch|(?:wie lang(?:e)?|wie ?viel zeit) (?:habe? ich|haben wir) noch|what time is (?:left|remaining)|how much time do (?:i|we) have left)",
        s,
    ):
        return "restzeit timer", raw, True
    if re.match(r"^erin[a-z]{2,6} mich (?:bitte )?in ", s) and "?" not in raw:
        first = raw.split(maxsplit=1)
        if len(first) == 2 and distance(first[0].lower(), "erinnere") == 1:
            raw = "Erinnere " + first[1]
            return clean(raw), raw, False
    if m := re.fullmatch(
        r"(?:kannst du|k(?:ö|oe)nntest du) mich (in .+? an .+?) erinnern[?!.]?", raw, re.I
    ):
        raw = "Erinnere mich " + m[1]
        return clean(raw), raw, False
    if "?" not in raw and (m := re.fullmatch(r"(in .+? an .+?) erinnern[!.]?", raw, re.I)):
        raw = "Erinnere mich " + m[1]
        return clean(raw), raw, False
    return None
