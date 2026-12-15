"""Interpret Companion observations from a single verified registration, without raw text."""

from .model import words

# Stable wire values. A connected charger may supply a full or paused battery.
BATTERY = {
    "charging": "yes",
    "laden": "yes",
    "wird geladen": "yes",
    "not charging": "no",
    "discharging": "no",
    "entladen": "no",
    "full": "full",
    "voll": "full",
}
CONNECTORS = {
    "ac": "ac",
    "usb": "usb",
    "wireless": "wireless",
    "dock": "dock",
    "none": "none",
    "no charger": "none",
}
EXTRA = {
    "_battery_temperature": "temperature",
    "_battery_power": "power",
    "_battery_current": "current",
    "_connection_type": "network",
    "_wifi_state": "wifi",
}


def field(row):
    """Labels only. These extra measurements always need a separate explicit read grant."""
    uid = str(row.unique_id)
    return next((role for suffix, role in EXTRA.items() if uid.endswith(suffix)), "other")


def observe(rt, item, role):
    state = rt.hass.states.get(item.entity_id)
    if not state or state.attributes.get("restored"):
        return ""
    value = words(state.state)
    if role == "charger":
        return CONNECTORS.get(value, "")
    if item.domain == "binary_sensor":
        return {"on": "yes", "off": "no"}.get(value, "")
    return BATTERY.get(value, "")


def combine(rt, sources):
    """Reconcile usable observations only. Never count the connector as an active charge."""
    statuses, plugs = set(), set()
    for item, metric in sources:
        if value := observe(rt, item, metric):
            (plugs if metric == "charger" else statuses).add(value)
    plug = "conflict" if len(plugs) > 1 else next(iter(plugs), "")
    if "yes" in statuses and (len(statuses) > 1 or plug == "none"):
        return "conflict", plug
    if "full" in statuses:
        return "full", plug
    return next(iter(statuses), "unknown"), plug


def response(msg, name, status, plug, *, connector_only=False):
    if connector_only:
        return msg.reply(
            "mobile_reading",
            name=name,
            label=msg.say("mobile_charger"),
            value=msg.say("plug_" + plug) if plug else msg.say("mobile_unavailable"),
        )
    code = {
        "yes": "own_charging",
        "no": "own_discharging",
        "full": "own_charge_full",
        "conflict": "own_charge_conflict",
        "unknown": "own_charge_unknown",
    }[status]
    if plug:
        return msg.reply("mobile_supply", answer=msg.say(code, name=name), plug=msg.say("plug_" + plug))
    return msg.reply(code, name=name)
