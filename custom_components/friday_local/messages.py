"""Localized speech text, loaded off-loop at entry setup."""

import json
from pathlib import Path

from .model import Reply
from .personality import render


class Messages:
    def __init__(self, language, table, settings, *, owner=False):
        self.lang, self.table, self.settings = language, table, settings
        self.owner = owner

    def for_actor(self, owner: bool):
        return Messages(self.lang, self.table, self.settings, owner=owner)

    def say(self, key, **values):
        return render(self.table, self.settings, self.owner, key, values)

    def reply(self, key, *, ask=False, **values):
        follow = key not in {"cancelled", "no_pending", "failed", "partial", "unconfirmed", "stop"}
        return Reply(self.say(key, **values), ask, follow)

    def quantity(self, noun, count):
        return self.say(f"qty_{noun}_{'one' if count == 1 else 'many'}", count=count)

    def number(self, value):
        text = f"{value:.2f}".rstrip("0").rstrip(".")
        return text.replace(".", ",") if self.lang == "de" else text


def load_catalogs():
    p = Path(__file__).parent / "speech"
    return {lang: json.loads((p / f"{lang}.json").read_text(encoding="utf-8")) for lang in ("de", "en")}
