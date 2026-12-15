"""On-demand, consent-scoped routine estimates from bounded Recorder transitions."""

import asyncio
import re
from datetime import datetime, timedelta
from time import monotonic, time

from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.recorder import get_instance
from homeassistant.util.dt import get_default_time_zone

from . import arrival, equipment, trace_data
from .access import check_actor, require
from .activity_stats import Sparse, midnight, statistic
from .metadata import contains
from .model import Rejected, words

CATEGORIES = ("arrival", "light", "duration")
ROUTINE = re.compile(
    r"\b(?:normalerweise|typische\w*|meistens|in der regel|typical|ueblicherweise|gewoehnlich|typischerweise|als ueblich|usually|normally|typically|than usual)\b"
)


def own(rt, uid):
    return rt.journal.data["prefs"].get(uid, {})


SCOPES = ("devices", "personal")


def scopes(rt, uid):
    """Both keys must be present. Legacy flags do not imply either new permission."""
    return set(own(rt, uid).get("analysis_scopes", ())) & set(rt.settings.get("analysis_scopes", ()))


def legacy(rt, uid, category):
    return (
        category in CATEGORIES
        and category in rt.settings.get("habit_categories", ())
        and bool(own(rt, uid).get("habits_opt_in"))
    )


def person_authorized(rt, actor, item):
    try:
        person, trackers = arrival.binding(
            rt, actor, companion_only="personal" not in scopes(rt, actor.key)
        )
        return item == person or item in trackers
    except Rejected:
        return False


def authority(rt, actor, item, category):
    if actor.shared or not (actor.owner or actor.personal):
        raise Rejected("habits_off")
    scope = "personal" if category == "arrival" else "devices"
    generic = scope in scopes(rt, actor.key)
    if not generic and not legacy(rt, actor.key, category):
        raise Rejected("habits_off")
    require(rt, actor, item)
    if category == "arrival":
        if not person_authorized(rt, actor, item):
            raise Rejected("denied")
    elif not generic:
        if item.domain != ("light" if category == "light" else "fan"):
            raise Rejected("denied")
    elif (
        item.domain not in {"switch", "light", "fan", "media_player", "input_boolean"}
        and not equipment.running_sensor(item)
        or item.restricted
        or item.platform == "mobile_app"
    ):
        raise Rejected("denied")


def fetch(hass, sources, end, category, zone, daytype, excluded, late, morning, window):
    """Materialize HA LazyState only on the Recorder executor. Keep no raw history."""
    from .recorder_rows import transitions

    today = datetime.fromtimestamp(end, zone).date()
    start = midnight(today - timedelta(days=window), zone)
    # Include the closing edge exactly at midnight, never a partial episode today.
    stop = end if late else midnight(today, zone) + 0.000001
    observations = []
    events = []
    count = 0
    for entity, created, platform, ttl in sources:
        rows = transitions(hass, entity, created, start, stop, 10000 // len(sources))
        count += len(rows)
        if category == "arrival":
            observations.append((arrival.fixes(rows, platform, ttl), ttl))
        else:
            domain = entity.partition(".")[0]
            events = [
                (
                    row.last_updated.timestamp(),
                    "unknown" if row.attributes.get("restored") else equipment.activity(domain, row.state),
                )
                for row in rows
            ]
    if not count:
        raise Rejected("history_empty")
    if category == "arrival":
        events = arrival.transitions(observations)
    result = statistic(events, category, zone, end, daytype, excluded, late, morning, window)
    return {**result, "row_count": count}


def resolved(rt, actor, item, category):
    authority(rt, actor, item, category)
    if category != "arrival":
        return (item,), ""
    person, trackers = arrival.binding(rt, actor, companion_only="personal" not in scopes(rt, actor.key))
    return trackers, arrival.fingerprint(rt, person, trackers)


def analysis_revision(rt):
    """Observe incoming registry edits, not a delayed rebuild for an already seen edit.

    Every result also revalidates the live source, user, consent and assignment.
    """
    _, registry_epoch = rt.catalog.selection_version
    return rt.rights_revision, registry_epoch, rt.journal.data["revision"], rt.db.revision


async def estimate(rt, actor, item, category, daytype, late, morning, window=30, *, period=None):
    await check_actor(rt, actor)
    if period is not None and (category != "arrival" or "personal" not in scopes(rt, actor.key)):
        raise Rejected("habits_off")
    trackers, proof = resolved(rt, actor, item, category)
    revision = analysis_revision(rt)
    try:
        db = get_instance(rt.hass)
    except KeyError as exc:
        raise Rejected("history_off") from exc
    if len(rt.recorder.jobs) >= 2:
        raise Rejected("busy")
    registry = er.async_get(rt.hass)
    sources = []
    for candidate in trackers:
        key = candidate.entity_id
        row = registry.async_get(key)
        if not row or db.entity_filter is not None and not db.entity_filter(key):
            raise Rejected("history_empty")
        ttl = rt.db.grants[key].fresh_minutes * 60 if category == "arrival" else 0
        sources.append((key, row.created_at.timestamp(), candidate.platform, ttl))
    end = time()
    zone = get_default_time_zone()
    exclusions = tuple(own(rt, actor.key).get("habit_exclusions", []))
    trace_data.record(
        stage="recorder",
        recorder_called=True,
        history_op="arrival" if period is not None else "routine",
        history_windows=1,
    )
    began = monotonic()
    if period is not None:
        from .homecoming import fetch as read_day

        task = db.async_add_executor_job(read_day, rt.hass, sources, *period)
    else:
        task = db.async_add_executor_job(
            fetch, rt.hass, sources, end, category, zone, daytype, exclusions, late, morning, window
        )
    rt.recorder.jobs.add(task)
    task.add_done_callback(rt.recorder.finished)
    try:
        async with asyncio.timeout(2):
            result = await asyncio.shield(task)
    except TimeoutError as exc:
        trace_data.record(timeout_kind="recorder")
        raise Rejected("history_timeout") from exc
    except Rejected:
        raise
    except Exception as exc:
        raise Rejected("history_off") from exc
    finally:
        trace_data.record(recorder_ms=round((monotonic() - began) * 1000, 1))
        await check_actor(rt, actor)
        if revision != analysis_revision(rt) or (trackers, proof) != resolved(rt, actor, item, category):
            raise Rejected("targets_changed")
    trace_data.record(history_rows=result.get("row_count", 0))
    if "missing" in result:
        trace_data.record(history_coverage=round(100 - result["missing"], 2))
    return {
        **result,
        "entity": item.entity_id,
        "identity": item.identity,
        "expires": end + 30 * 86400,
        "created": end,
        "binding": proof,
        "morning": morning,
        "window": window,
    }


def render(msg, data, name, *, details=False):
    category = data["category"]

    def value(x):
        if category == "frequency":
            return msg.say("habit_per_day", value=msg.number(x))
        if category == "duration":
            return msg.number(x) + " min" if x >= 1 or not x else msg.number(x * 60) + " s"
        return f"{(x // 60) % 24:02d}:{x % 60:02d}"

    period = msg.say("habit_" + data["daytype"])
    lines = []
    if category in {"duration", "frequency"}:
        lines.append(
            msg.say(
                "routine_" + category,
                name=name,
                period=period,
                samples=data["samples"],
                days=data["days"],
                median=value(data["median"]),
                mean=value(data["mean"]),
                daily=value(data.get("daily", 0)),
            )
        )
        if details or msg.settings.get("length", 40) >= 70:
            lines.append(
                msg.say(
                    "routine_range", **{k: value(data[k]) for k in ("low", "high", "minimum", "maximum")}
                )
            )
        lines.append(
            msg.say("routine_missing", missing=msg.number(data["missing"]), excluded=data["excluded"])
        )
        if data["entity"].startswith("switch."):
            lines.append(msg.say("routine_switch"))
        if data["entity"].startswith("binary_sensor."):
            lines.append(msg.say("routine_operation"))
    else:
        prefix = msg.say("routine_personal" if category == "arrival" else "routine_household")
        if category != "arrival":
            prefix += " · " + msg.say("routine_last" if category == "last_start" else "routine_first")
        lines.append(
            msg.say(
                "routine_line",
                subject=prefix + " · " + period,
                name=name,
                samples=data["samples"],
                days=data["days"],
                middle=value(data["median"]),
                low=value(data["low"]),
                high=value(data["high"]),
                start=data["from"],
                end=data["until"],
                excluded=data["excluded"],
            )
        )
        if "missing" in data and (data["missing"] or details):
            lines.append(msg.say("routine_gap", missing=msg.number(data["missing"])))
        if "late" in data:
            lines.append(msg.say("routine_late" if data["late"] else "routine_usual"))
    if details:
        lines.append(
            msg.say(
                "routine_detail",
                name=name,
                start=data["from"],
                end=data["until"],
                method=msg.say("routine_gps" if category == "arrival" else "routine_method"),
            )
        )
    if not data["learnable"]:
        lines.append(
            msg.say(
                "routine_scattered"
                if data["scattered"]
                else "routine_long"
                if data.get("window", 30) > 30
                else "routine_small"
            )
        )
    return " ".join(lines)


def checked_result(rt, actor, data):
    item = rt.catalog.live(data["entity"])
    if not item or item.identity != data["identity"] or data["expires"] <= time():
        raise Rejected("targets_changed")
    _, proof = resolved(rt, actor, item, data["category"])
    if proof != data.get("binding", ""):
        raise Rejected("targets_changed")
    return item


async def save(rt, actor, pending):

    async with rt.journal.lock:
        await check_actor(rt, actor)
        data = pending["result"]
        if (
            pending["revision"] != analysis_revision(rt)
            or pending["expires"] <= monotonic()
            or not data["learnable"]
        ):
            raise Rejected("targets_changed")
        item = checked_result(rt, actor, data)
        prefs = rt.journal.data["prefs"]
        p = own(rt, actor.key)
        rows = dict(p.get("habits", {}))
        key = "|".join((item.entity_id, data["category"], data["daytype"]))
        if data.get("morning"):
            key += "|morning"
        rows[key] = {k: v for k, v in data.items() if k not in {"late", "row_count"}}
        if len(rows) > 100:
            raise Rejected("capacity")
        await rt.journal.save(prefs={**prefs, actor.key: {**p, "owner": actor.key, "habits": rows}})


def visible(rt, actor):
    result = []
    for key, data in own(rt, actor.key).get("habits", {}).items():
        try:
            item = checked_result(rt, actor, data)
        except Rejected:
            continue
        result.append({"id": key, "source": item.name, **{k: v for k, v in data.items() if k != "binding"}})
    return result


def clear_pending(rt, uid=None):
    for key, session in rt.dialogs.sessions.items():
        if uid is None or key[0] == uid:
            if session.pending.get("type", "").startswith("habit_"):
                session.pending = {}
            session.refs.pop("statistic_detail", None)


async def configure(rt, actor, changes, revision):
    """Apply personal consent and optional admin limits together. Never widen a legacy consent."""
    from datetime import date

    from .console import version

    allowed = {"personal", "excluded", "keep_legacy"}
    if actor.users[0].is_admin:
        allowed.add("policy")
    if set(changes) - allowed or type(changes.get("keep_legacy")) is not bool:
        raise Rejected("denied")
    for key in ["personal", "policy"]:
        values = changes.get(key, [])
        if not isinstance(values, list) or len(values) > 2 or any(x not in SCOPES for x in values):
            raise Rejected("denied")
    excluded = changes.get("excluded")
    if not isinstance(excluded, list) or len(excluded) > 30 or "personal" not in changes:
        raise Rejected("denied")
    try:
        excluded = sorted({date.fromisoformat(x).isoformat() for x in excluded})
    except (ValueError, TypeError) as exc:
        raise Rejected("denied") from exc
    async with rt.journal.lock:
        await check_actor(rt, actor)
        if revision != version(rt):
            raise Rejected("conflict")
        prefs = rt.journal.data["prefs"]
        pref = own(rt, actor.key)
        policy = changes.get("policy", rt.settings.get("analysis_scopes", []))
        selected = sorted(set(changes["personal"]))
        if set(selected) - set(policy):
            raise Rejected("habits_off")
        if "policy" in changes and not actor.users[0].is_admin:
            raise Rejected("denied")
        update = {
            **pref,
            "owner": actor.key,
            "analysis_scopes": selected,
            "habits_opt_in": bool(pref.get("habits_opt_in") and changes["keep_legacy"]),
            "habit_exclusions": excluded,
        }
        await rt.journal.save(prefs={**prefs, actor.key: update})
        if "policy" in changes:
            await check_actor(rt, actor)
            if not actor.users[0].is_admin:
                raise Rejected("denied")
            rt.hass.config_entries.async_update_entry(
                rt.entry, options={**rt.entry.options, "analysis_scopes": policy}
            )
            rt.settings["analysis_scopes"] = policy
            rt.rights_revision += 1
        clear_pending(rt, None if "policy" in changes else actor.key)
    rt.changed()


def day_kind(text):
    weekend = bool(re.search("wochenend|weekend|samstag|sonntag|saturday|sunday", text))
    weekday = bool(
        re.search("werktag|arbeitstag|unter der woche|montag bis freitag|weekday|working days", text)
    )
    return "" if weekend == weekday else "weekend" if weekend else "weekday"


def operation(text, known=()):
    if re.search(
        r"\b(?:ich|i)\b.*(?:nach hause|zu hause|heim|home)|\b(?:meine ankunft|my arrival)\b", text
    ):
        return "arrival"
    if re.search(r"\b(?:ankunft|arrival|heimkehr)\b|\b(?:wann|when)\b.*(?:nach hause|home)", text):
        raise Rejected("denied")
    if re.search("wie lange|wie lang|how long|dauer|laufzeit|runtime", text):
        return "duration"
    if re.search("wie oft|wie haeufig|how (?:often|frequently)|how many times|haeufigkeit", text):
        return "frequency"
    if re.search("wann|um wie|uhrzeit|when|what time", text):
        if re.search(r"\b(?:aus|ausgeschaltet|abschalten|off|stop|stops)\b", text):
            raise Rejected("unsupported")
        if re.search("zuletzt|letzte mal|letzte einschaltung|last start|last time", text):
            return "last_start"
        if equipment.requested(text, known) == "lighting":
            return "light"
        return "first"
    return ""


async def candidates(rt, actor, text, items, category):
    from .intents import search_items
    from .metadata import alternate_site, known_rooms
    from .policy import effective
    from .selection import suitable

    if category == "arrival":
        person, _ = arrival.binding(rt, actor, companion_only="personal" not in scopes(rt, actor.key))
        return [person]
    known = known_rooms(rt.hass)
    function = equipment.requested(text, known)
    rooms = equipment.rooms(text, known)
    site = alternate_site(text)
    requested_ids = equipment.guard_read(rt, actor, text)
    pool = []
    exact = []
    async for item in search_items(items):
        if requested_ids and item.entity_id not in requested_ids:
            continue
        if item.domain not in {
            "light",
            "switch",
            "fan",
            "media_player",
            "input_boolean",
        } and not equipment.running_sensor(item):
            continue
        try:
            authority(rt, actor, item, category)
        except Rejected:
            trace_data.exclude("analysis_permission")
            continue
        src = equipment.source(item, effective(rt, item), known, rt.hass.states.get(item.entity_id))
        if not suitable(
            item, src.meaning, src.site, site or (src.site if contains(text, src.site) else "")
        ):
            continue
        if rooms and src.area not in rooms:
            continue
        if function and not src.matches(function):
            continue
        named = src.named(text)
        if not (named or function):
            continue
        if function == "lighting" and not named and not rooms:
            compounds = [
                w.removesuffix("licht").removesuffix("lich")
                for w in text.split()
                if len(w) > 5 and w.endswith(("licht", "lich"))
            ]
            if compounds and not any(
                contains(src.labels, c) or words(src.area) == c or words(item.name) == c + "licht"
                for c in compounds
            ):
                continue
        pool.append(item)
        if named:
            exact.append(item)
    matches = exact or pool
    if "devices" in scopes(rt, actor.key) and category in {"duration", "frequency"}:
        return equipment.operating_sources(rt, actor, matches, text, requested_ids)
    return matches


async def list_reply(rt, actor, msg, text):
    """List confirmed, still authorized routines without guessing from current states."""

    if not re.search(r"\b(?:gewohnheit\w*|muster|routinen|habits?|patterns?|routines?)\b", text):
        return None
    if not re.search(
        r"\b(?:gespeichert|gemerkt|gelernt|kennst|liste|zeige?|notiert|weisst|remember|learned|stored|saved|show|list|know)\b",
        text,
    ) and not re.fullmatch(r"(?:meine|my) (?:gewohnheiten|routinen|habits|routines)", text):
        return None
    if (
        actor.shared
        or not (actor.owner or actor.personal)
        or re.search(
            r"\b(?:seine\w*|ihre\w*|deren|von (?!mir)|his|her|their|of (?!mine)|delete|loesche?|vergiss|forget)\b",
            text,
        )
    ):
        raise Rejected("denied")
    return await stored_reply(rt, actor, msg)


async def handle(rt, actor, msg, sess, text, items, pending):

    if pending.get("type") == "habit_save" and text in {"ja", "yes", "nein", "no"}:
        if text in {"nein", "no"}:
            return msg.reply("cancelled")
        if pending["expires"] < monotonic():
            raise Rejected("targets_changed")
        await save(rt, actor, pending)
        return msg.reply("habit_saved")
    resumed = pending.get("type") in {"habit_day", "habit_source"} and equipment.fragment(text)
    if resumed:
        if pending["expires"] <= monotonic():
            return msg.reply("no_pending")
        if pending.get("revision") != analysis_revision(rt):
            raise Rejected("targets_changed")
        reply = text
        text = pending["text"]
        category = pending["category"]
        pool = equipment.restore(rt, actor, pending["choices"])
        for item in pool:
            authority(rt, actor, item, category)
        if pending["type"] == "habit_source":
            chosen = equipment.choose(pool, reply)
            if not chosen:
                sess.pending = pending
                return msg.reply("choose", names=equipment.source_labels(pool), ask=True)
            pool = [chosen]
        daytype = day_kind(reply) or day_kind(text)
    else:
        from .metadata import known_rooms

        regular = ROUTINE.search(text)
        if not regular and not (
            (day_kind(text) or re.search(r"\b(?:am tag|pro tag|per day|taeglich|daily)\b", text))
            and re.search(
                r"\b(?:wie (?:oft|haeufig|lang|lange)|laufzeit|how (?:long|often)|starts?|startet|einschaltung|eingeschaltet|lights?|an|on|nach hause|heim|home|ankunft)\b",
                text,
            )
        ):
            return None
        if not (category := operation(text, known_rooms(rt.hass))):
            return None
        scope = "personal" if category == "arrival" else "devices"
        if (
            actor.shared
            or not (actor.owner or actor.personal)
            or scope not in scopes(rt, actor.key)
            and not legacy(rt, actor.key, category)
        ):
            raise Rejected("habits_off")
        pool = await candidates(rt, actor, text, items, category)
        daytype = day_kind(text)
    rt.note("routine", category, count=len(pool))
    window = period_days(text)
    if not pool:
        raise Rejected("no_sensor")
    if len(pool) > 8:
        raise Rejected("too_many")
    if len(pool) > 1 or not daytype:
        if len(text) > 400:
            raise Rejected("too_long")
        sess.pending = {
            "type": "habit_source" if len(pool) > 1 else "habit_day",
            "choices": [(i.entity_id, i.identity) for i in pool],
            "text": text,
            "category": category,
            "revision": analysis_revision(rt),
            "expires": pending["expires"] if resumed else monotonic() + 120,
        }
        trace_data.record(selection=sess.pending["type"])
        if len(pool) > 1:
            return msg.reply("choose", names=equipment.source_labels(pool), ask=True)
        return msg.reply("habit_day", ask=True)
    return await answer(rt, actor, msg, sess, pool[0], category, daytype, window, text)


async def answer(rt, actor, msg, sess, item, category, daytype, window, text):

    late = category == "arrival" and bool(re.search("spaeter|later", text))
    try:
        extra = {} if window == 30 else {"window": window}
        data = await estimate(
            rt, actor, item, category, daytype, late, bool(re.search("morgens|morning", text)), **extra
        )
    except Sparse as exc:
        return msg.reply("habit_short", samples=exc.count, days=exc.days, minimum=exc.minimum)
    trace_data.record(stage="routine", history_op="routine", result_count=data["samples"])
    revision = analysis_revision(rt)
    sess.kind = "routine"
    sess.remember("statistic_detail", (revision, data))
    if data["learnable"]:
        sess.pending = {
            "type": "habit_save",
            "result": data,
            "expires": monotonic() + 120,
            "revision": revision,
        }
    return statistic_reply(
        msg,
        data,
        item.name,
        bool(re.search(r"\b(?:details|ausfuehrlich|detailliert|in detail)\b", text)),
    )


def statistic_reply(msg, data, name, details):
    learn = data["learnable"]
    return msg.reply(
        "habit_confirm" if learn else "routine_answer",
        result=render(msg, data, name, details=details),
        ask=learn,
    )


def period_days(text):
    from .durations import integer

    periods = re.findall(
        r"\b(?:letzte[nr]?|vergangene[nr]?|last|past) (\w+) (tage?n?|days?|wochen?|weeks?)\b", text
    )
    if not periods:
        if re.search(r"\b(?:monate?n?|months?|jahre?n?|years?|wochen|weeks|stunden|hours)\b", text):
            raise Rejected("routine_days")
        return 30
    if len(periods) != 1:
        raise Rejected("routine_days")
    amount, unit = periods[0]
    count = (integer(amount) or 0) * (7 if unit.startswith(("woche", "week")) else 1)
    if not 1 <= count <= 90:
        raise Rejected("routine_days")
    return count


async def detail_reply(rt, actor, msg, sess, text, pending):

    more = re.fullmatch(
        r"(?:(?:und|and) )?(?:(?:wie oft|wie haeufig|how often)(?: am tag| pro tag| per day)?|wie lange|how long|(?:am )?wochenende|werktags|(?:on )?week(?:days|ends)|(?:in den |fuer die |for the )?(?:letzten|last) \w+ (?:tagen?|wochen|days|weeks))",
        text,
    )
    if not more and not re.fullmatch(
        r"(?:(?:und|and|bitte|please) )?(?:(?:welche[rnm]?|fuer welchen|wie ist die|was ist die|zeig mir die|show me the|what is the|which) )?(?:details|mehr details|quelle|zeitraum|methodik|methode|berechnung|wie (?:hast du das berechnet|wurde das berechnet)|source|period|method|how did you calculate that)(?: bitte| please)?",
        text,
    ):
        return None
    ref = sess.recall("statistic_detail", 120)
    if not ref:
        return None
    await check_actor(rt, actor)
    revision, data = ref
    if (
        revision != analysis_revision(rt)
        or data["learnable"]
        and (
            pending.get("type") != "habit_save"
            or pending.get("result") is not data
            or pending["expires"] <= monotonic()
        )
    ):
        raise Rejected("targets_changed")
    item = checked_result(rt, actor, data)
    if more:
        requested = operation(text)
        if data["category"] == "arrival" and requested:
            return msg.reply("which_source", ask=True)
        category = requested or data["category"]
        days = day_kind(text) or data["daytype"]
        window = period_days(text) if re.search("letzten|last", text) else data.get("window", 30)
        rt.note("routine", category, count=1)
        return await answer(
            rt, actor, msg, sess, item, category, days, window, "morning" if data.get("morning") else ""
        )
    if data["learnable"]:
        sess.pending = pending
    sess.kind = "routine"
    rt.note("routine", data["category"])
    name = item.name
    if data["category"] == "arrival":
        sources, _ = resolved(rt, actor, item, "arrival")
        name += " (" + ", ".join(t.name for t in sources) + ")"
    return statistic_reply(msg, data, name, True)


async def stored_reply(rt, actor, msg):
    from .access import check_actor

    await check_actor(rt, actor)
    entries = visible(rt, actor)
    rt.note("routine", "stored", count=len(entries))
    if not entries:
        return msg.reply("habits_empty")
    labels = [e["source"] + " · " + msg.say("habit_" + e["daytype"]) for e in entries]
    return msg.reply("habits_list", count=len(entries), names=", ".join(labels[:8])[:800])
