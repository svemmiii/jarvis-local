"""Format a small allowlist of local responses. Style never dispatches anything."""

from collections.abc import Mapping
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .messages import Messages

STYLE_KEYS = ("humor", "length", "formality", "initiative", "formal", "honorific", "profile_name")
CONFIRMED = frozenset({"turned_on", "turned_off", "set_level"})


def _personal_name(settings: Mapping, owner: bool) -> str:
    """Names are used only in the explicitly identified owner's local greeting."""
    if not owner:
        return ""
    return " ".join(
        text
        for key in ("honorific", "profile_name")
        if (text := " ".join(str(settings.get(key) or "").split())[:30])
    )


def render(table: Mapping[str, str], settings: Mapping, owner: bool, key: str, values: Mapping) -> str:
    """Style only known noncritical messages. The defaults preserve terse confirmations."""
    formal = settings.get("formal", True)
    extent = settings.get("length", 40)
    register = settings.get("formality", 85)
    if key == "greeting":
        salutation = table["greeting_formal" if register >= 65 else "greeting_casual"]
        name = _personal_name(settings, owner)
        greeting = (
            table["greeting_named"].format(greeting=salutation, name=name) if name else salutation + "."
        )
        if settings.get("initiative", 25) >= 70:
            greeting += " " + table["greeting_help" if formal else "greeting_help_informal"]
        return greeting
    if (
        key in {"which_target", "which_source", "choose", "general_topic", "job_choices", "room_follow"}
        and not formal
    ):
        return table[key + "_informal"].format(**values)
    if key == "value" and extent <= 20:
        return table["value_short"].format(**values)
    if key not in CONFIRMED:
        return table[key].format(**values)
    text = table[key + "_short" if extent <= 20 else key].format(**values)
    if register < 35 and extent > 20:
        text = table["style_casual"].format(message=text)
    if extent >= 70:
        text += " " + table["style_confirmed"]
    if settings.get("humor", 35) >= 75:
        text += " " + table["style_humor"]
    if settings.get("initiative", 25) >= 70 and key != "set_level":
        text += " " + table["style_undo_on" if key == "turned_on" else "style_undo_off"]
    if owner and (title := " ".join(str(settings.get("honorific") or "").split())[:30]):
        text = table["addressed"].format(title=title, text=text)
    return text


def style_preview(msg: "Messages", settings: Mapping) -> str:
    """Use exactly the production formatter and fictitious data, with no I/O."""
    style = {**msg.settings, **{k: settings[k] for k in STYLE_KEYS if k in settings}}
    greeting = render(msg.table, style, True, "greeting", {})
    switch = render(msg.table, style, False, "turned_on", {"name": msg.table["preview_light"]})
    return f"{greeting} {switch}"
