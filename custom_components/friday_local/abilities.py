"""Live, typed device capabilities. No free-form actions or service parameters."""

import asyncio
import re
from contextlib import nullcontext
from time import monotonic

from homeassistant.components.climate import ClimateEntityFeature
from homeassistant.components.cover import CoverEntityFeature
from homeassistant.components.fan.const import FanEntityFeature as Fan
from homeassistant.components.light import ColorMode, LightEntityFeature, brightness_supported
from homeassistant.components.light.helper import color_supported
from homeassistant.components.media_player.const import MediaPlayerEntityFeature as Media
from homeassistant.components.vacuum import VacuumEntityFeature
from homeassistant.core import callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.event import async_track_state_change_event

from . import equipment, trace_data
from .access import check_actor, permitted, require
from .intents import BLOCK, QUESTION, guard_exact, target_matches
from .model import Rejected, words
from .policy import all_grants

MEDIA = {
    "on": Media.TURN_ON,
    "off": Media.TURN_OFF,
    "volume": Media.VOLUME_SET,
    "step": Media.VOLUME_STEP,
    "mute": Media.VOLUME_MUTE,
    "play": Media.PLAY,
    "pause": Media.PAUSE,
    "next": Media.NEXT_TRACK,
    "previous": Media.PREVIOUS_TRACK,
    "source": Media.SELECT_SOURCE,
}
FAN = {"speed": Fan.SET_SPEED, "preset": Fan.PRESET_MODE, "oscillate": Fan.OSCILLATE}
COLORS = {
    "rot": (255, 0, 0),
    "red": (255, 0, 0),
    "blau": (0, 0, 255),
    "blue": (0, 0, 255),
    "gruen": (0, 255, 0),
    "green": (0, 255, 0),
    "weiss": (255, 255, 255),
    "white": (255, 255, 255),
    "orange": (255, 128, 0),
    "gelb": (255, 255, 0),
    "yellow": (255, 255, 0),
    "lila": (128, 0, 255),
    "purple": (128, 0, 255),
    "pink": (255, 0, 127),
}
META = {"climate": ClimateEntityFeature, "cover": CoverEntityFeature, "vacuum": VacuumEntityFeature}
VALUE_KEYS = {
    "climate": (
        "temperature",
        "current_temperature",
        "min_temp",
        "max_temp",
        "target_temp_step",
        "hvac_modes",
    ),
    "cover": ("current_position", "current_tilt_position"),
    "number": ("min", "max", "step", "unit_of_measurement"),
    "select": ("options",),
    "light": ("supported_color_modes", "min_color_temp_kelvin", "max_color_temp_kelvin", "effect_list"),
    "media_player": ("source_list",),
    "fan": ("percentage_step", "preset_modes"),
}
OPTIONS = {"effect": "effect_list", "preset": "preset_modes", "source": "source_list"}


def choices(values):
    return (
        [v for v in values if isinstance(v, str) and 0 < len(v) <= 80 and not re.search(r"[:/\\@\n]", v)][
            :40
        ]
        if isinstance(values, (list, tuple, set, frozenset))
        else []
    )


def inspect_state(item, state):
    attrs = state.attributes if state else {}
    flags = attrs.get("supported_features", 0)
    if not isinstance(flags, int):
        flags = 0
    d = item.domain
    ops = []
    if d in {"fan", "switch", "light", "remote"} and item.physical:
        ops += ["on", "off"]
    if d == "remote" and item.platform == "androidtv_remote":
        ops.append("step")
    if d == "light":
        modes = choices(attrs.get("supported_color_modes"))
        if brightness_supported(modes):
            ops.append("brightness")
        if color_supported(modes):
            ops.append("color")
        if ColorMode.COLOR_TEMP in modes:
            ops.append("kelvin")
        if flags & LightEntityFeature.EFFECT:
            ops.append("effect")
    if d in {"media_player", "fan"}:
        ops.extend(k for k, f in (MEDIA if d == "media_player" else FAN).items() if f & flags)
    for k, v in OPTIONS.items():
        if k in ops and not choices(attrs.get(v)):
            ops.remove(k)
    params = {}
    for name in VALUE_KEYS.get(d, ()):
        value = attrs.get(name)
        if value is not None:
            params[name] = value if isinstance(value, (int, float)) else choices(value)
    return {
        "abilities": ops,
        "parameters": params,
        "features": [x.name for x in META.get(d, ()) if flags & x],
        "available": bool(state and state.state not in ("unknown", "unavailable")),
        "evidence": "HA" if state else "registry",
    }


def number(value):
    if type(value) not in (int, float) or not -1e6 < value < 1e6:
        raise Rejected("feature")
    return value


def select(values, term):
    matches = [v for v in choices(values) if words(v) == term]
    if len(matches) != 1:
        raise Rejected("feature")
    return matches[0]


def build(rt, actor, item, op, value):
    require(rt, actor, item, 2)
    if op == "brightness_kelvin":
        if item.domain != "light" or value[0] == 0:
            raise Rejected("feature")
        bright = build(rt, actor, item, "brightness", value[0])
        color = build(rt, actor, item, "kelvin", value[1])
        if bright[0] != "turn_on" or color[0] != "turn_on":
            raise Rejected("feature")
        return "turn_on", {**bright[1], **color[1]}, lambda s: bright[2](s) and color[2](s)
    state = rt.hass.states.get(item.entity_id)
    info = inspect_state(item, state)
    if (
        not info["available"]
        or "entity_id" in state.attributes
        or len(state.attributes.get("group_members") or []) > 1
    ):
        raise Rejected("unavailable")
    d = item.domain
    a = state.attributes
    ops = info["abilities"]
    blocked = rt.settings.get("blocked_functions", ())
    if (
        op in blocked
        or op == "step"
        and "volume" in blocked
        or d == "light"
        and (("off" if op == "brightness" and value == 0 else "on") in blocked and op not in {"on", "off"})
    ):
        raise Rejected("feature")
    if op == "brightness" and d == "fan":
        op = "speed"
    if op == "brightness" and value in ("up", "down") and ("on" in blocked or "off" in blocked):
        raise Rejected("feature")
    if op == "step" and "step" not in ops and "volume" in ops:
        volume = number(a.get("volume_level"))
        if not 0 <= volume <= 1:
            raise Rejected("feature")
        op, value = "volume", min(100, max(0, round(volume * 100) + value * 5))
    if op == "brightness" and op not in ops:
        raise Rejected("no_dimming")
    if (
        op not in ops
        or op in rt.settings.get("blocked_functions", ())
        or op in rt.settings.get("disabled_actions", {}).get(item.entity_id, [])
    ):
        raise Rejected("feature")
    if d == "remote" and op == "step":
        if state.state != "on" or value not in (-1, 1):
            raise Rejected("feature")
        return "send_command", {"command": ["VOLUME_UP" if value == 1 else "VOLUME_DOWN"]}, lambda s: False
    if d == "media_player" and state.state in {"off", "standby"} and op != "on":
        raise Rejected("feature")
    if op in ("on", "off"):
        return (
            "turn_" + op,
            {},
            lambda s: (
                s.state == op
                or op == "on"
                and d == "media_player"
                and s.state in {"idle", "playing", "paused", "buffering"}
            ),
        )
    if op in {"brightness", "speed", "volume"}:
        if value in ("up", "down"):
            if state.state != "on" or op != "brightness":
                raise Rejected("feature")
            value = max(
                0, min(100, round(number(a.get("brightness")) * 100 / 255) + (10 if value == "up" else -10))
            )
        if not 0 <= value <= 100:
            raise Rejected("feature")
        if op == "volume":
            return (
                "volume_set",
                {"volume_level": value / 100},
                lambda s: abs(number(s.attributes.get("volume_level")) - value / 100) < 0.011,
            )
        if not value:
            return "turn_off", {}, lambda s: s.state == "off"
        if op == "speed":
            step = number(a.get("percentage_step", 1))
            if step <= 0 or abs(value - round(value / step) * step) > 1:
                raise Rejected("feature")
            return (
                "set_percentage",
                {"percentage": value},
                lambda s: s.state == "on" and abs(number(s.attributes.get("percentage")) - value) <= 1,
            )
        return (
            "turn_on",
            {"brightness_pct": value},
            lambda s: (
                s.state == "on" and abs(number(s.attributes.get("brightness")) - round(value * 2.55)) <= 2
            ),
        )
    if op == "kelvin":
        low, high = number(a.get("min_color_temp_kelvin")), number(a.get("max_color_temp_kelvin"))
        if not 0 < low <= high:
            raise Rejected("feature")
        if value in ("warm", "cold"):
            if state.state != "on":
                raise Rejected("feature")
            value = int(
                min(high, max(low, number(a.get("color_temp_kelvin")) + (300 if value == "cold" else -300)))
            )
        if not low <= value <= high:
            raise Rejected("kelvin_bounds")
        return (
            "turn_on",
            {"color_temp_kelvin": value},
            lambda s: s.state == "on" and abs(number(s.attributes.get("color_temp_kelvin")) - value) < 10,
        )
    if op == "color":
        rgb = COLORS[value]
        return (
            "turn_on",
            {"rgb_color": list(rgb)},
            lambda s: (
                s.state == "on"
                and len(s.attributes.get("rgb_color") or []) == 3
                and all(abs(x - y) <= 8 for x, y in zip(rgb, s.attributes["rgb_color"]))
            ),
        )
    if op in OPTIONS:
        chosen = select(a.get(OPTIONS[op]), value)
        service, key = {
            "effect": ("turn_on", "effect"),
            "preset": ("set_preset_mode", "preset_mode"),
            "source": ("select_source", "source"),
        }[op]
        return service, {key: chosen}, lambda s: s.attributes.get(key) == chosen
    if op == "oscillate":
        return "oscillate", {"oscillating": value}, lambda s: s.attributes.get("oscillating") is value
    if op == "mute":
        return (
            "volume_mute",
            {"is_volume_muted": value},
            lambda s: s.attributes.get("is_volume_muted") is value,
        )
    if op == "step":
        before = a.get("volume_level")
        return (
            "volume_up" if value > 0 else "volume_down",
            {},
            lambda s: (number(s.attributes.get("volume_level")) - number(before)) * value > 0,
        )
    if op in ("next", "previous"):
        before = a.get("media_content_id")
        return (
            "media_" + op + "_track",
            {},
            lambda s: (
                before
                and s.attributes.get("media_content_id")
                and before != s.attributes["media_content_id"]
            ),
        )
    return "media_" + op, {}, lambda s: s.state == ("paused" if op == "pause" else "playing")


def parse(s):
    if re.search(r"\b(?:war|waren|ist|sind|waere|wurde|gestern|was|were|is|seems|seemed)\b", s):
        return None
    if QUESTION.match(s) or BLOCK.search(s) or re.search(r"\b(?:oder|or|dann|danach|then)\b", s):
        return None
    explicit = re.match(r"^(?:schalte?|stelle?|setze?|mache?|dim(?:me?)?|set|make|turn|switch) ", s)
    if step := re.fullmatch(r"turn (?:(?:the )?volume (?:of |on )?)?(.+?) (up|down)", s):
        if not re.search(r"\b(?:and|or|on|off|up|down)\b", step[1]):
            return step[1], "step", 1 if step[2] == "up" else -1
    if mix := re.fullmatch(r"(.+?) (?:und|and) (?:etwas |a little )?(waermer|kaelter|warmer|cooler)", s):
        if explicit and (first := parse(mix[1])) and first[1] == "brightness" and isinstance(first[2], int):
            return (
                first[0],
                "brightness_kelvin",
                (first[2], "warm" if mix[2] in {"waermer", "warmer"} else "cold"),
            )
        return None
    s = re.sub(r"^(?:(?:schalte?|stelle?|setze?|mache?|dim(?:me?)?|set|make|turn|switch) )", "", s)
    s = re.sub(
        r"\b(?:volle? helligkeit|maximale helligkeit|ganz hell|full brightness|maximum brightness)\b",
        "100 prozent",
        s,
    )
    s = re.sub(r"\b(?:die haelfte|halb(?:e[nrms]?)? helligkeit|half brightness)\b", "50 prozent", s)
    s = re.sub(r"\b(?:einhundert|hundert|one hundred)\b", "100", s)
    s = re.sub(r"\b(?:helligkeit|brightness) (?:der|von|des|of) ", "", s)
    if m := re.fullmatch(
        r"(?:noch |etwas |a little )?(leiser|lauter|dunkler|heller|kaelter|waermer|quieter|louder|dimmer|brighter)",
        s,
    ):
        s = "es " + m[1]
    if m := re.fullmatch(
        r"(?:(?:die )?(?:lautstaerke|volume)(?: von| vom| am| des| of| on)? (.+?)|(.+?)(?: lautstaerke| volume)) (?:auf|to) (\d{1,3})(?: prozent| percent)?",
        s,
    ):
        return m[1] or m[2], "volume", int(m[3])
    if explicit and (
        m := re.fullmatch(
            r"(.+?) (?:(?:auf|to) (\d{1,3})(?: prozent| percent)?|(\d{1,3}) (?:prozent|percent))", s
        )
    ):
        return m[1], "brightness", int(m[2] or m[3])
    if m := re.fullmatch(
        r"(.+?) (?:auf |to )?(?:etwas |ein bisschen |a bit )?(heller|dunkler|brighter|dimmer|lauter|leiser|louder|quieter|waermer|kaelter|warmer|cooler|stumm|lautlos)",
        s,
    ):
        v = m[2]
        if v in {"heller", "brighter", "dunkler", "dimmer"}:
            return m[1], "brightness", "up" if v in {"heller", "brighter"} else "down"
        if v in {"lauter", "louder", "leiser", "quieter"}:
            return m[1], "step", 1 if v in {"lauter", "louder"} else -1
        if v in {"stumm", "lautlos"}:
            return m[1], "mute", True
        return m[1], "kelvin", "warm" if v in {"waermer", "warmer"} else "cold"
    if m := re.fullmatch(r"(.+?) (?:auf|to) (\d{3,5}) (?:kelvin|k)", s):
        return m[1], "kelvin", int(m[2])
    if m := re.fullmatch(r"(.+?) (?:auf |to )?(\w+)", s):
        if m[2] in COLORS:
            return m[1], "color", m[2]
    if m := re.fullmatch(
        r"(.+?) (?:auf |to )?(?:den |die )?(quelle|source|effekt|effect|preset|modus) (.+)", s
    ):
        return m[1], {"quelle": "source", "effekt": "effect", "modus": "preset"}.get(m[2], m[2]), m[3]
    if m := re.fullmatch(r"(?:oszillation|oscillation) (?:am |von |on )?(.+) (ein|an|aus|on|off)", s):
        return m[1], "oscillate", m[2] in {"an", "ein", "on"}
    if m := re.fullmatch(
        r"(pausiere?|pause|play|starte|entstumme?|unmute|mute|naechster titel|vorheriger titel|next track|previous track) (?:am |auf |on |die wiedergabe am )?(.+)",
        s,
    ):
        v = m[1]
        if v.startswith(("mute", "entstumm", "unmute")):
            return m[2], "mute", v == "mute"
        return (
            m[2],
            "pause"
            if v.startswith("paus")
            else "play"
            if v in {"play", "starte"}
            else "next"
            if v.startswith(("naech", "next"))
            else "previous",
            None,
        )
    if m := re.fullmatch(r"(.+?) (pause|wiedergabe|play|fortsetzen|stummschaltung aus)", s):
        return (
            m[1],
            {"wiedergabe": "play", "fortsetzen": "play", "stummschaltung aus": "mute"}.get(m[2], m[2]),
            False,
        )
    return None


async def send(rt, actor, msg, sess, item, op, value, *, guard=None):
    await check_actor(rt, actor)
    try:
        service, data, match = build(rt, actor, item, op, value)
    except Rejected as exc:
        if exc.key != "kelvin_bounds":
            raise
        a = rt.hass.states.get(item.entity_id).attributes
        return msg.reply("kelvin_range", low=a["min_color_temp_kelvin"], high=a["max_color_temp_kelvin"])
    if not rt.hass.services.has_service(item.domain, service):
        raise Rejected("feature")
    if any(row["entity"] == item.entity_id for row in rt.planner.tasks.values()):
        for key, row in list(rt.planner.tasks.items()):
            if row["entity"] == item.entity_id:
                await rt.planner.cancel(key, "overridden")
        await check_actor(rt, actor)
        service, data, match = build(rt, actor, item, op, value)
    event = asyncio.Event()

    @callback
    def changed(_):
        event.set()

    def confirmed():
        state = rt.hass.states.get(item.entity_id)
        try:
            return bool(state and match(state))
        except TypeError, Rejected:
            return False

    trace_data.record(stage="dispatch", ability=op, parameter_check="valid")
    start = monotonic()
    stop = async_track_state_change_event(rt.hass, [item.entity_id], changed)
    success = False
    try:
        async with asyncio.timeout(rt.settings["confirmation_seconds"]):
            async with getattr(rt, "hardware_slots", nullcontext()):
                await check_actor(rt, actor)
                if guard:
                    guard()
                service, data, match = build(rt, actor, item, op, value)
                await rt.hass.services.async_call(
                    item.domain,
                    service,
                    {"entity_id": item.entity_id, **data},
                    blocking=True,
                    context=actor.context,
                )
            if service == "send_command":
                return msg.reply("unconfirmed")
            while not confirmed():
                event.clear()
                await event.wait()
            success = True
    except TimeoutError:
        pass
    except HomeAssistantError:
        raise Rejected("failed") from None
    finally:
        stop()
        trace_data.record(
            dispatch_ms=round((monotonic() - start) * 1000, 1), confirmed=int(success), sent=1
        )
    await check_actor(rt, actor)
    require(rt, actor, item, 2)
    if not success:
        return msg.reply("unconfirmed")
    sess.kind, sess.ids, sess.action = "control", ((item.entity_id, item.identity),), op
    if item.domain == "light" and op == "brightness" and isinstance(value, int):
        if value == 0:
            return msg.reply("turned_off", name=item.name)
        return msg.reply("set_level", name=item.name, value=value)
    return msg.reply("feature_done", name=item.name, feature=msg.say("feat_" + op))


def media_targets(rt, actor, hits, items, op, value):
    """Expand a remote only within its registry device. Never substitute another TV."""
    ids = {i.device_id for i in hits if i.domain == "remote" and i.device_id}
    pool = list(
        dict.fromkeys([*hits, *(i for i in items if i.device_id in ids and i.domain == "media_player")])
    )
    good = []
    failure = "feature"
    for item in pool:
        try:
            service, _, _ = build(rt, actor, item, op, value)
        except Rejected as exc:
            failure = exc.key
            trace_data.exclude("capability" if exc.key == "feature" else "not_available")
            continue
        if rt.hass.services.has_service(item.domain, service):
            good.append(item)
    if not good:
        raise Rejected(failure)
    if any(i.domain == "media_player" and i not in good and i in hits for i in hits):
        # Never route around a failed exact target via another independent device.
        if len({i.device_id or i.entity_id for i in hits}) > 1:
            raise Rejected(failure)
    return equipment.one_per_device(good)


async def handle(rt, actor, msg, sess, raw, s, items, old, ids, pending):
    ask = re.fullmatch(r"(?:was kann|welche funktionen hat|what can|show features of) (.+?)(?: do)?", s)
    plan = parse(s)
    if plan and plan[1] in {"step", "volume", "mute"}:
        # Repair a malformed article only in an already classified media request.
        label = re.sub(r"^dern (?=(?:fernseher|tv|lautsprecher|television)\b)", "den ", plan[0])
        if label != plan[0] and not rt.catalog.exact_names.get(plan[0]):
            plan = (label, *plan[1:])
    if re.fullmatch(r"(?:volle|maximale) helligkeit|full brightness|maximum brightness", s):
        plan = ("es", "brightness", 100)
    if (
        pending.get("type") == "feature"
        and monotonic() < pending["expires"]
        and equipment.fragment(s)
        and "?" not in raw
        and not BLOCK.search(s)
    ):
        pool = pending["items"]
        for item in pool:
            require(rt, actor, item, 2)
        hit = equipment.choose(pool, s, write=True)
        if hit:
            return await send(rt, actor, msg, sess, hit, pending["op"], pending["value"])
        sess.pending = pending
        return msg.reply("choose", ask=True, names=equipment.source_labels(pool))
    if plan and (
        re.search(r"[-−+]\s*\d|\d[,.]\d", raw)
        or plan[1] != "brightness_kelvin"
        and re.search(r"\b(?:oder|or|und|and)\b", s)
    ):
        raise Rejected("feature")
    if not ask and (not plan or "?" in raw):
        return None
    label = ask[1] if ask else plan[0]
    from .memory import matching

    if plan:
        guard_exact(rt, actor, label)
    hits, _ = await target_matches(label, items, all_grants(rt))
    hits = list(dict.fromkeys(hits + matching(rt, actor, label, items)))
    if not hits and label in {"it", "es", "sie", "die", "ihn", "them"}:
        if old == "control" or not old and (remembered := sess.recall("control")):
            refs = ids if old == "control" else remembered[0]
            hits = [i for i in items if (i.entity_id, i.identity) in refs]
    if not hits:
        return None if ask else msg.reply("which_target", ask=True)
    if plan and plan[1] in {"step", "volume", "mute", "play", "pause", "next", "previous", "source"}:
        hits = media_targets(rt, actor, hits, items, plan[1], plan[2])
    if len(hits) > 8:
        raise Rejected("too_many")
    if len(hits) > 1:
        for i in hits[:8]:
            require(rt, actor, i)
        if not ask:
            sess.pending = {
                "type": "feature",
                "items": hits[:8],
                "op": plan[1],
                "value": plan[2],
                "expires": monotonic() + 120,
            }
        return msg.reply("choose", ask=True, names=equipment.source_labels(hits))
    i = hits[0]
    require(rt, actor, i)
    if ask:
        state = rt.hass.states.get(i.entity_id)
        cap = inspect_state(i, state)
        features = [msg.say("feat_" + op) for op in cap["abilities"]]
        extra = ", ".join(cap["features"] + [str(v) for v in cap["parameters"].values()])[:260]
        return msg.reply(
            "feat_info",
            name=i.name,
            state=state.state if state else "–",
            features=", ".join(features) or msg.say("feat_read"),
            extra=extra,
            rights=msg.say("feat_write" if permitted(rt, actor, i, 2) else "feat_read"),
        )
    rt.note("control")
    return await send(rt, actor, msg, sess, i, plan[1], plan[2])
