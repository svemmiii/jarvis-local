"""Parse spoken and numeric DE/EN durations without losing signs or raw text offsets."""

import re
from dataclasses import dataclass
from decimal import Decimal
from math import ceil

from .model import Rejected, words


def countdown_seconds(remaining: float) -> int:
    """Display unfinished seconds until they elapse. Never round a stored deadline."""
    return max(0, ceil(remaining))


TIME_CAP = 366 * 86400
EN = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
DE = "null eins zwei drei vier fuenf sechs sieben acht neun zehn elf zwoelf dreizehn vierzehn fuenfzehn sechzehn siebzehn achtzehn neunzehn".split()
SMALL = {word: i for group in (DE, EN) for i, word in enumerate(group)}
SMALL.update(dict.fromkeys(("a", "an", "ein", "eine", "einer", "einem", "einen"), 1))
for i, (de, en) in enumerate(
    zip(
        "zwanzig dreissig vierzig fuenfzig sechzig siebzig achtzig neunzig".split(),
        "twenty thirty forty fifty sixty seventy eighty ninety".split(),
        strict=True,
    ),
    2,
):
    SMALL[de] = SMALL[en] = 10 * i
    for j in range(1, 10):
        SMALL[("ein" if j == 1 else DE[j]) + "und" + de] = SMALL[en + " " + EN[j]] = 10 * i + j

UNITS = re.compile(
    r"(?<![^\W\d_])(?:sekunden?|seconds?|minuten?|minutes?|stunden?|hours?|tage?[n]?|days?|(?:dreiviertel|viertel|halb)stunde[n]?)\b",
    re.I,
)
# Keep a whole numeric expression in one token, even if its grouping is malformed.
TOKEN = re.compile(r"(?:[+\-−]+\s*)?\d+(?:[., \u00a0\u202f]+\d+)*|[^\W\d_]+(?:-[^\W\d_]+)*|[^\s]")
NUMERIC = re.compile(r"\+?\s*([0-9][0-9., \u00a0\u202f]{0,16})")
# The first alternative accepts ungrouped digits. Grouped integers must use complete triplets.
LOCAL_NUMBER = {
    lang: re.compile(
        rf"(?:[0-9]{{1,8}}|[1-9][0-9]{{0,2}}(?:{group}[0-9]{{3}}){{1,2}}|[1-9][0-9]{{0,2}}(?:[ \u00a0\u202f][0-9]{{3}}){{1,2}})(?:{decimal}[0-9]{{1,3}})?"
    )
    for lang, group, decimal in (("de", r"\.", ","), ("en", ",", r"\."))
}
FRACTIONS = {
    "half": ".5",
    "a half": ".5",
    "half an": ".5",
    "half a": ".5",
    "halb": ".5",
    "halbe": ".5",
    "eine halbe": ".5",
    "einer halben": ".5",
    "einen halben": ".5",
    "quarter": ".25",
    "a quarter": ".25",
    "quarter of an": ".25",
    "a quarter of an": ".25",
    "three quarters of an": ".75",
    "ein viertel": ".25",
    "viertel": ".25",
    "dreiviertel": ".75",
    "drei viertel": ".75",
    "anderthalb": "1.5",
    "eineinhalb": "1.5",
    "anderthalbe": "1.5",
}


def integer(value, scale=1000):
    if value in SMALL:
        return SMALL[value]
    if value.isascii() and value.isdigit() and len(value) <= 8:
        return int(value)
    for numeral, factor in (("tausend", 1000), ("thousand", 1000), ("hundert", 100), ("hundred", 100)):
        if factor > scale or value.count(numeral) != 1:
            continue
        lead, tail = (part.strip() for part in value.split(numeral))
        first = integer(lead, factor // 10) if lead else 1
        tail = tail.removeprefix("and ")
        last = integer(tail, factor // 10) if tail else 0
        if first is not None and 1 <= first < factor and last is not None and 0 <= last < factor:
            return first * factor + last
    return None


def quantity(raw, language):
    symbols = {"¼": ".25", "½": ".5", "¾": ".75", "1/4": ".25", "1/2": ".5", "3/4": ".75"}
    if raw in symbols:
        return Decimal(symbols[raw])
    if match := NUMERIC.fullmatch(raw):
        number = match[1]
        lang = "en" if language == "en" else "de"
        group, decimal = (",", ".") if lang == "en" else (".", ",")
        if LOCAL_NUMBER[lang].fullmatch(number):
            return Decimal("".join(number.split()).replace(group, "").replace(decimal, "."))
        # Accept the previous short decimal notation only when it cannot denote a group.
        if alternate := re.fullmatch(rf"[0-9]{{1,8}}{re.escape(group)}([0-9]{{1,2}})", number):
            if int(alternate[1]) != 0:
                return Decimal(number.replace(group, "."))
        raise Rejected("duration_format")
    if not re.fullmatch(r"[^\W\d_]+(?:[ -]+[^\W\d_]+)*", raw, re.UNICODE):
        return None
    s = words(raw)
    if s.endswith("einhalb") and (n := integer(s.removesuffix("einhalb"))) is not None:
        return n + Decimal(".5")
    if s in FRACTIONS:
        return Decimal(FRACTIONS[s])
    if m := re.fullmatch(r"(.+?) (?:and|und) (.+)", s):
        n = integer(m[1])
        part = FRACTIONS.get(m[2])
        if n is not None and part and Decimal(part) < 1:
            return n + Decimal(part)
    if m := re.fullmatch(r"(.+?) (?:komma|point) (.+)", s):
        n = integer(m[1])
        digits = [SMALL.get(word) for word in m[2].split()]
        if n is not None and len(digits) <= 3 and all(i is not None and 0 <= i <= 9 for i in digits):
            return Decimal(str(n) + "." + "".join(map(str, digits)))
    n = integer(s)
    return Decimal(n) if n is not None else None


@dataclass(frozen=True)
class Span:
    left: int
    right: int

    def start(self):
        return self.left

    def end(self):
        return self.right


def seconds(text, language="de"):
    """Return one complete contiguous duration and its character range in the original utterance."""
    total = Decimal(0)
    first = end = None
    last_factor = 100000
    for unit in UNITS.finditer(text):
        offset = max(end or 0, unit.start() - 180)
        prefix = text[offset : unit.start()]
        tokens = list(TOKEN.finditer(prefix))
        amount = None
        for token in tokens[-12:]:
            left = token.start()
            candidate = prefix[left:].strip()
            amount = quantity(candidate, language)
            if amount is not None:
                break
        label = words(unit[0])
        if amount is None:
            if first is not None:
                break
            if label.startswith(("dreiviertelstund", "viertelstund", "halbstund")):
                left = len(prefix)
                amount = Decimal(1)
            else:
                continue
        gap = text[end or max(0, offset - 10) : offset + left]
        if re.search(
            r"(?:[.,+/\-−‐‑‒–—―±＋﹣－∓⁻⁺≈~<>≤≥～＜＞]|\b(?:minus|negative|negativ))\s*$", gap, re.I
        ):
            raise Rejected("duration")
        if first is not None and not re.fullmatch(r"\s*(?:,?\s*(?:und|and)|,)?\s*", gap, re.I):
            break
        factor = (
            86400
            if label.startswith(("tag", "day"))
            else 3600
            if label.startswith(("stund", "hour"))
            else 2700
            if label.startswith("dreiviertelstund")
            else 1800
            if label.startswith("halbstund")
            else 900
            if label.startswith("viertelstund")
            else 60
            if label.startswith("min")
            else 1
        )
        if factor >= last_factor or amount < 0:
            raise Rejected("duration")
        last_factor = factor
        total += amount * factor
        if first is None:
            first = offset + left
        end = unit.end()
    if first is None:
        raise Rejected("duration")
    tail = text[end:]
    if extra := re.match(r"\s+(?:and (a half|a quarter)|und (eine halbe|ein viertel))\b", tail, re.I):
        total += Decimal(FRACTIONS[words(extra[1] or extra[2])]) * last_factor
        end += extra.end()
    if not 1 <= total <= TIME_CAP:
        raise Rejected("duration")
    return float(total), Span(first, end)
