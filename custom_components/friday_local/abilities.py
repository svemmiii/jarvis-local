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
from .intents import BLOCK, POLITE_COMMAND, QUESTION, clean, guard_exact, invalid_setting, target_matches
from .levels import IDENTIFIER, Relative, adjust, adjustment
from .model import Rejected, Reply, words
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


# A question can refer to an existing device. It cannot supply a new
# target, a setting, or a command. Do not treat ambient heat as light CCT.
LEVEL_QUESTIONS = {
    "brightness": re.compile(
        r"(?:wie hell (?:ist|leuchtet) (?:sie|es|die lampe|die leuchte|das licht)|"
        r"welche helligkeit hat (?:sie|es|die lampe|die leuchte|das licht)|"
        r"auf welche helligkeit ist (?:sie|es|die lampe|die leuchte|das licht)|"
        r"wie hoch ist (?:die|ihre|seine) helligkeit|"
        r"how bright is (?:it|the lamp|the light)|what is (?:its|the) brightness)"
        r"(?: jetzt| gerade| aktuell| im moment| now| right now)?(?: eingestellt)?"
    ),
    "kelvin": re.compile(
        r"(?:wie (?:warm|kalt) (?:leuchtet (?:sie|es|die lampe|die leuchte|das licht)|ist (?:sie|die lampe|die leuchte|das licht))|"
        r"welche farbtemperatur hat (?:sie|es|die lampe|die leuchte|das licht)|"
        r"auf welche farbtemperatur ist (?:sie|die|es|die lampe|die leuchte|das licht)|"
        r"auf wie ?viel kelvin steht (?:sie|es|die lampe|die leuchte|das licht)|"
        r"what is (?:its|the) colou?r temperature|how many kelvin is it)"
        r"(?: jetzt| gerade| aktuell| im moment| now| right now)?(?: eingestellt)?"
    ),
    "volume": re.compile(
        r"(?:wie laut ist (?:er|sie|es|der fernseher)|wie hoch ist (?:die|ihre|seine) lautstaerke|"
        r"how loud is (?:it|the tv)|what is (?:its|the) volume)"
        r"(?: jetzt| gerade| aktuell| now| right now)?"
    ),
    "percentage": re.compile(
        r"(?:wie ?viel prozent (?:sind das|hat (?:sie|es|er))|what percentage is (?:that|it))"
        r"(?: jetzt| gerade| aktuell| now| right now)?"
    ),
}


def level_question(s):
    if not s.startswith(("wie", "welche ", "auf wie", "auf welche ", "how ", "what ", "und ", "and ")):
        return None
    phrase = s.removeprefix("und ").removeprefix("and ")
    return next((op for op, pattern in LEVEL_QUESTIONS.items() if pattern.fullmatch(phrase)), None)


def live_level(msg, item, state, op):
    """Report only a current, representable HA reading, never a requested setpoint."""
    if item.domain != ("media_player" if op == "volume" else "light"):
        raise Rejected("which_target")
    if op == "brightness_kelvin":
        # Use the same HA snapshot for both answers. Never infer the missing half.
        answers = []
        for feature in ("brightness", "kelvin"):
            try:
                sentence = live_level(msg, item, state, feature).text
            except Rejected as err:
                if err.key not in {"no_cct", "no_dimming"}:
                    raise
                sentence = msg.say(err.key)
            if sentence not in answers:
                answers.append(sentence)
        return Reply(" ".join(answers))
    info = inspect_state(item, state)
    if not info["available"]:
        raise Rejected("unavailable")
    if state.state == "off":
        return msg.reply("level_off", name=item.name)
    attrs = state.attributes
    ops = info["abilities"]

    def current(key):
        value = attrs.get(key)
        return value if type(value) in (float, int) and -1e6 < value < 1e6 else None

    def missing():
        return msg.reply("level_missing", name=item.name, metric=msg.say("feat_" + op))

    if op == "volume":
        value = current("volume_level")
        if (
            not ("step" in ops or "volume" in ops)
            or value is None
            or not 0 <= value <= 1
            or state.state == "standby"
        ):
            return missing()
        return msg.reply("live_volume", name=item.name, value=msg.number(value * 100))
    if op not in ops:
        raise Rejected("no_dimming" if op == "brightness" else "no_cct")
    if state.state != "on":
        return missing()
    if op == "brightness":
        value = current("brightness")
        if value is None or not 1 <= value <= 255:
            return missing()
        return msg.reply("live_brightness", name=item.name, value=max(1, round(100 * value / 255)))
    value = current("color_temp_kelvin")
    low = current("min_color_temp_kelvin")
    high = current("max_color_temp_kelvin")
    if (
        attrs.get("color_mode") != ColorMode.COLOR_TEMP
        or None in (low, value, high)
        or not 0 < low <= value <= high
    ):
        return missing()
    return msg.reply("live_kelvin", name=item.name, value=msg.number(value))


def select(values, term):
    matches = [v for v in choices(values) if words(v) == term]
    if len(matches) != 1:
        raise Rejected("feature")
    return matches[0]


def reported_volume(state):
    if not state or state.state in {"unavailable", "unknown", "off", "standby"}:
        return None
    level = state.attributes.get("volume_level")
    return level if type(level) in (float, int) and 0 <= level <= 1 else None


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
    disabled = rt.settings.get("disabled_actions", {}).get(item.entity_id, ())
    if (
        op in disabled
        or op == "step"
        and "volume" in disabled
        or d == "light"
        and op not in {"on", "off"}
        and ("off" if op == "brightness" and value == 0 else "on") in disabled
    ):
        raise Rejected("feature")
    if d == "media_player" and op in {"step", "volume"}:
        if state.state in {"off", "standby"}:
            raise Rejected("player_off")
        if op == "step":
            if value not in (-1, 1):
                raise Rejected("feature")
            # A native step needs a direction only. Never calculate an absolute
            # fallback from a missing or invalid reported level.
            if "step" not in ops and "volume" in ops:
                current = reported_volume(state)
                if current is None:
                    raise Rejected("volume_unknown")
                target = max(0, min(1, round(current + value * 0.05, 10)))
                return (
                    "volume_set",
                    {"volume_level": target},
                    lambda s: (
                        (after := reported_volume(s)) is not None
                        and (after - current) * value > 0
                        and abs(after - target) < 0.011
                    ),
                )
            elif "step" not in ops:
                raise Rejected("volume_unsupported")
        elif "volume" not in ops:
            raise Rejected("volume_unsupported")
    if op == "kelvin" and op not in ops:
        raise Rejected("no_cct")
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
        if isinstance(value, Relative):
            if op != "brightness":
                raise Rejected("feature")
            if state.state != "on":
                raise Rejected("light_off")
            current = a.get("brightness")
            if type(current) not in (int, float) or not 1 <= current <= 255:
                raise Rejected("brightness_unknown")
            value = adjust(max(1, current * 100 / 255), 1, 100, value)
        if not 0 <= value <= 100:
            raise Rejected("feature")
        if op == "volume":
            return (
                "volume_set",
                {"volume_level": value / 100},
                lambda s: (after := reported_volume(s)) is not None and abs(after - value / 100) < 0.011,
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
        if isinstance(value, Relative):
            if state.state != "on":
                raise Rejected("light_off")
            current = a.get("color_temp_kelvin")
            if (
                a.get("color_mode") != ColorMode.COLOR_TEMP
                or type(current) not in (int, float)
                or not low <= current <= high
            ):
                raise Rejected("cct_unknown")
            value = int(adjust(current, low, high, value))
        if not low <= value <= high:
            raise Rejected("kelvin_bounds")
        return (
            "turn_on",
            {"color_temp_kelvin": value},
            lambda s: (
                s.state == "on"
                and s.attributes.get("color_mode") == ColorMode.COLOR_TEMP
                and low <= (after := number(s.attributes.get("color_temp_kelvin"))) <= high
                and abs(after - value) < 10
            ),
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
        before = reported_volume(state)
        return (
            "volume_up" if value > 0 else "volume_down",
            {},
            lambda s: (
                before is not None
                and (after := reported_volume(s)) is not None
                and (after - before) * value > 0
            ),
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
    if mix := re.fullmatch(
        r"(.+?) (?:und|and) ((?:etwas |ein wenig |a little )?)(waermer|kaelter|warmer|cooler)", s
    ):
        if explicit and (first := parse(mix[1])) and first[1] == "brightness" and isinstance(first[2], int):
            return (
                first[0],
                "brightness_kelvin",
                (
                    first[2],
                    Relative((-1 if mix[3] in {"waermer", "warmer"} else 1) * (5 if mix[2] else 10)),
                ),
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
            return m[1], "brightness", Relative(10 if v in {"heller", "brighter"} else -10)
        if v in {"lauter", "louder", "leiser", "quieter"}:
            return m[1], "step", 1 if v in {"lauter", "louder"} else -1
        if v in {"stumm", "lautlos"}:
            return m[1], "mute", True
        return m[1], "kelvin", Relative(-10 if v in {"waermer", "warmer"} else 10)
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
    if guard:
        guard()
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

    trace_data.record(stage="dispatch", operation=op, ability=op, parameter_check="valid")
    start = monotonic()
    stop = async_track_state_change_event(rt.hass, [item.entity_id], changed)
    success = sent = False
    try:
        async with asyncio.timeout(rt.settings["confirmation_seconds"]):
            async with getattr(rt, "hardware_slots", nullcontext()):
                await check_actor(rt, actor)
                if guard:
                    guard()
                service, data, match = build(rt, actor, item, op, value)
                rt.check_request()
                if not rt.hass.services.has_service(item.domain, service):
                    raise Rejected("feature")
                if (
                    item.domain == "light"
                    and (op == "off" or op == "brightness" and value == 0)
                    and confirmed()
                ):
                    sess.kind, sess.ids, sess.action = "control", ((item.entity_id, item.identity),), "off"
                    return msg.reply("already_off", name=item.name)
                if item.domain == "media_player" and op == "step" and service == "volume_set":
                    volume = rt.hass.states.get(item.entity_id).attributes.get("volume_level")
                    if (value == 1 and volume == 1) or (value == -1 and volume == 0):
                        sess.kind, sess.ids, sess.action = "control", ((item.entity_id, item.identity),), op
                        return msg.reply("volume_limit", name=item.name)
                sent = True
                with trace_data.measure("service_ms"):
                    await rt.hass.services.async_call(
                        item.domain,
                        service,
                        {"entity_id": item.entity_id, **data},
                        blocking=True,
                        context=actor.context,
                    )
            if service == "send_command":
                return msg.reply("unconfirmed")
            with trace_data.measure("confirmation_ms"):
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
            dispatch_ms=round((monotonic() - start) * 1000, 1), confirmed=int(success), sent=int(sent)
        )
    await check_actor(rt, actor)
    require(rt, actor, item, 2)
    if not sent:
        raise Rejected("busy")
    if not success:
        if item.domain == "media_player" and op in {"step", "volume"}:
            # This address is not evidence of an effect or permission to repeat it.
            sess.kind, sess.ids, sess.action = "volume_sent", ((item.entity_id, item.identity),), op
            sess.remember("volume_address", (sess.sequence + 1, item))
        return msg.reply("volume_unconfirmed" if op in {"volume", "step"} else "unconfirmed")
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


def missing_target(rt, actor, msg, sess, items, op, value):
    """A missing explicit name never implies the only device available."""
    from .const import MAX_GROUP

    domains = {
        "brightness": {"light"},
        "kelvin": {"light"},
        "brightness_kelvin": {"light"},
        "step": {"media_player", "remote"},
        "volume": {"media_player"},
    }.get(op)
    allowed = []
    for item in items:
        if (
            equipment.display_light(item)
            or domains
            and item.domain not in domains
            or not permitted(rt, actor, item, 2)
        ):
            continue
        if op not in inspect_state(item, rt.hass.states.get(item.entity_id))["abilities"] and not (
            op == "step"
            and item.domain == "media_player"
            or op == "brightness_kelvin"
            and item.domain == "light"
        ):
            continue
        if len(allowed) >= MAX_GROUP:
            raise Rejected("too_many")
        allowed.append(item)
    if allowed:
        sess.pending = {
            "type": "feature",
            "items": allowed,
            "op": op,
            "value": value,
            "expires": monotonic() + 30,
            "needs_name": True,
        }
        return msg.reply("which_target", ask=True)
    return msg.reply("no_target")


async def handle(rt, actor, msg, sess, raw, s, items, old, ids, pending, *, form=None, defer_level=None):
    ask = re.fullmatch(r"(?:was kann|welche funktionen hat|what can|show features of) (.+?)(?: do)?", s)
    with_units = clean(raw.replace("%", " prozent ")) if "%" in raw else s
    with_units = form or with_units
    graded = adjustment(with_units, raw)
    # A polite infinitive names the same operation as an imperative. Preserve
    # the original question check for every other form.
    if not graded and (polite := POLITE_COMMAND.fullmatch(with_units)):
        if m := re.fullmatch(
            r"(.+?) auf (\d{1,3}) prozent (?:stellen|einstellen|dimmen|setzen)", polite[1]
        ):
            graded = (m[1], "brightness", int(m[2]))
        elif m := re.fullmatch(r"stell (.+?) auf (\d{1,3}) prozent", polite[1]):
            graded = (m[1], "brightness", int(m[2]))
    plan = graded or parse(with_units)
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
        if pending.get("needs_name") and equipment.choice_number(s) is not None:
            hit = None
        else:
            hit = equipment.choose(pool, s, write=True, raw=raw)
        if hit:
            return await send(rt, actor, msg, sess, hit, pending["op"], pending["value"])
        sess.pending = pending
        return msg.reply("choose", ask=True, names=equipment.source_labels(pool))
    if plan and invalid_setting(raw):
        raise Rejected("setting_format")
    if plan and plan[1] != "brightness_kelvin" and re.search(r"\b(?:oder|or|und|and)\b", with_units):
        raise Rejected("feature")
    if not ask and (not plan or "?" in raw and not graded):
        return None
    label = ask[1] if ask else plan[0]
    from .memory import matching

    explicit_ids = IDENTIFIER.findall(raw)
    if explicit_ids and plan:
        if len(explicit_ids) != 1 or re.sub(r"^(?:der|die|das|den|the) ", "", label) != words(
            explicit_ids[0]
        ):
            raise Rejected("no_target")
        explicit = rt.catalog.live(explicit_ids[0].lower())
        if not explicit or not permitted(rt, actor, explicit, 2, fresh=True):
            raise Rejected("no_target")
        hits = [explicit]
    elif plan and (
        label in {"it", "es", "sie", "die", "ihn", "den", "them", "das"}
        or label in {"das licht", "die lampe", "that light", "the light"}
        and old == "control"
        and len(ids) == 1
        and ids[0][0].startswith("light.")
        and plan[1] in {"brightness", "kelvin"}
        and isinstance(plan[2], Relative)
        and not rt.catalog.exact_names.get(label.split()[-1])
    ):
        hits = [i for i in items if (i.entity_id, i.identity) in ids] if old == "control" else []
        if old == "control" and len(hits) != len(ids):
            raise Rejected("targets_changed")
    else:
        if plan:
            guard_exact(rt, actor, label)
        hits, _ = await target_matches(label, items, all_grants(rt))
        hits = list(dict.fromkeys(hits + matching(rt, actor, label, items)))
    if not hits:
        # A grammatical target can contain the property itself. Keep an
        # exact literal candidate available for the checked interpreter.
        if ask or (defer_level is not None and plan[1] == "brightness" and plan[2] == defer_level):
            return None
        if plan[1] in {"step", "volume"} and re.search(
            r"\b(?:fernseher|fernsehgeraet|tv|television)\b", label
        ):
            return msg.reply("no_target")
        return missing_target(rt, actor, msg, sess, items, plan[1], plan[2])
    if (
        plan
        and plan[1] == "brightness"
        and type(plan[2]) is int
        and all(i.domain == "media_player" for i in hits)
    ):
        if not re.search(r"helligkeit|heller|dimm|bright", s):
            plan = (label, "volume", plan[2])
    if (
        plan
        and not explicit_ids
        and plan[1] in {"step", "volume", "mute", "play", "pause", "next", "previous", "source"}
    ):
        hits = media_targets(rt, actor, hits, items, plan[1], plan[2])
    if len(hits) > 8:
        raise Rejected("too_many")
    if len(hits) > 1:
        for i in hits[:8]:
            require(rt, actor, i, 1 if ask else 2)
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
