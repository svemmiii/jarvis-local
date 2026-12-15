"""Bounded arithmetic and local clock queries. All operands originate in the spoken text."""

import ast
import operator
import re
from datetime import date, datetime, time, timedelta
from decimal import Decimal, DecimalException

from homeassistant.util import dt as dt_util

from .arithmetic_phrases import spoken_expression
from .durations import SMALL, seconds
from .language import distance
from .model import Rejected, words

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}
NUMBERS = {w: n for w, n in SMALL.items() if w not in {"a", "an"}}
DOUBLE_WORD = re.compile(r"\b(?:" + "|".join(w for w in NUMBERS if " " in w) + r")\b")
UNITS = {}
for group, factor, de, en, aliases in (
    ("time", 1, "Sekunden", "seconds", "sekunde sekunden second seconds s"),
    ("time", 60, "Minuten", "minutes", "minute minuten minutes min"),
    ("time", 3600, "Stunden", "hours", "stunde stunden hour hours h"),
    ("time", 86400, "Tage", "days", "tag tage tagen day days"),
    ("time", 604800, "Wochen", "weeks", "woche wochen week weeks"),
    ("power", 1, "Watt", "watts", "w watt watts"),
    ("power", 1000, "Kilowatt", "kilowatts", "kw kilowatt kilowatts"),
    ("energy", 1, "Wattstunden", "watt-hours", "wh wattstunde wattstunden"),
    ("energy", 1000, "Kilowattstunden", "kilowatt-hours", "kwh kilowattstunde kilowattstunden"),
):
    for alias in aliases.split():
        UNITS[alias] = group, factor, de, en


def arithmetic(expression):
    if (
        len(expression) > 96
        or not re.fullmatch(r"[0-9+*/(). \-]+", expression)
        or not re.search(r"[+*/-]", expression)
    ):
        return None

    def visit(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            value = Decimal(ast.get_source_segment(expression, node))
        elif isinstance(node, ast.UnaryOp) and type(node.op) in (ast.USub, ast.UAdd):
            value = visit(node.operand) * (-1 if isinstance(node.op, ast.USub) else 1)
        elif isinstance(node, ast.BinOp) and type(node.op) in OPS:
            value = OPS[type(node.op)](visit(node.left), visit(node.right))
        else:
            raise ValueError
        if not value.is_finite() or abs(value) > 10**15:
            raise ValueError
        return value

    try:
        tree = ast.parse(expression, mode="eval")
        if sum(1 for _ in ast.walk(tree)) > 36:
            return None
        return visit(tree.body)
    except SyntaxError, ValueError, DecimalException, RecursionError:
        return None


def normalize_numbers(text, lang):
    text = DOUBLE_WORD.sub(lambda m: str(NUMBERS[m[0]]), text)
    text = re.sub(r"\b[a-z]+\b", lambda m: str(NUMBERS.get(m[0], m[0])), text)
    if lang == "de":
        text = re.sub(r"(?<=\d)\.(?=\d{3}(?:\D|$))", "", text)
        return re.sub(r"(?<=\d),(?=\d)", ".", text)
    return re.sub(r"(?<=\d),(?=\d{3}(?:\D|$))", "", text)


INTEGER_OR_DECIMAL = r"\d{1,14}(?:\.\d{1,8})?"
UNIT_WORDS = frozenset(k for k in UNITS if len(k) >= 4)
QUANTITY = re.compile(r"(" + INTEGER_OR_DECIMAL + r"|a|an) ([a-z]+)")


def unit_word(token):
    # This never enters a scheduling or device-control path. Accept edits only
    # when all nearest ordinary unit spellings agree on a single dimension and scale.
    if token in UNITS or not 4 <= len(token) <= 14:
        return token
    choices = sorted(w for w in UNIT_WORDS if w[0] == token[0] and distance(w, token) == 1)
    if choices and len({UNITS[w] for w in choices}) == 1:
        return choices[0]
    return token


def arithmetic_form(expr):
    """Remove only complete conversational prefixes/suffixes, preserving operand signs."""
    if spoken := spoken_expression(expr):
        return spoken
    expr = re.sub(
        r"^(?:(?:bitte|please|sag mal|sag mir|tell me|(?:kannst|koenntest) du(?: mir)?|could you|can you) )+",
        "",
        expr,
    )
    expr = re.sub(r"(?:,?\s+(?:bitte|please|danke|thanks))$", "", expr)
    expr = re.sub(
        r"^(?:was kommt bei|was ergibt|wie ?viel(?:e)? ergeben|wie ?viel(?:e)? ergibt|what do you get for) ",
        "",
        expr,
    )
    expr = re.sub(r"^(?:wie ?viel(?:e)?|was|how much|how many|what) (?:(?:sind|ist|is|are) )?", "", expr)
    first, _, tail = expr.partition(" ")
    if (
        first in {"calculate", "berechne", "rechne"}
        or first.startswith("re")
        and distance(first, "rechne") == 1
    ):
        expr = re.sub(r"^(?:fuer mich|for me) ", "", tail)
    if m := re.fullmatch(r"(?:addiere|add) (.+?) (?:und|and) (.+)", expr):
        expr = m[1] + " + " + m[2]
    if m := re.fullmatch(r"(?:multipliziere|multiply) (.+?) (?:mit|by) (.+)", expr):
        expr = m[1] + " * " + m[2]
    expr = re.sub(r"^(?:teile|dividiere|divide|wandle|rechne|convert) ", "", expr)
    expr = re.sub(
        r" (?:aus|heraus|raus|teilen|dividieren|umrechnen|um|zusammen|insgesamt|in total)$", "", expr
    )
    return expr


def duration_conversion(phrase):
    """Use the timer vocabulary only for a complete duration with an explicit destination."""
    if " in " in phrase and (direct := re.fullmatch(r"(.+) in ([a-z]+)", phrase)):
        source, target = direct.groups()
    elif reverse := re.fullmatch(
        r"([a-z]+) (?:sind(?: in)?|hat|haben|ergeben|stecken in|passen in) (.+)", phrase
    ):
        target, source = reverse.groups()
    else:
        return None
    target = unit_word(target)
    if target not in UNITS or UNITS[target][0] != "time":
        return None
    try:
        total, span = seconds(source)
    except Rejected:
        return None
    if span.start() != 0 or span.end() != len(source):
        return None
    return str(total), "sekunden", target


_PORTION = re.compile(
    r"(?:(?:und|dann) )?(?:jetzt |nun )?(?:(davon) )?"
    r"(die haelfte|ein (?:drittel|viertel|fuenftel|sechstel|achtel|zehntel)|das doppelte)( davon)?"
)
_SCALE = {
    "die haelfte": "/ 2",
    "ein drittel": "/ 3",
    "ein viertel": "/ 4",
    "ein fuenftel": "/ 5",
    "ein sechstel": "/ 6",
    "ein achtel": "/ 8",
    "ein zehntel": "/ 10",
    "das doppelte": "* 2",
}
_PERCENT_OF = re.compile(rf"({INTEGER_OR_DECIMAL}) *(?:prozent|%) von ({INTEGER_OR_DECIMAL})")


def conversion(expr, prior):
    # Rejoin only known multi-letter unit spellings, keeping numeric grouping intact.
    parts = expr.split()
    if len(parts) > 14:
        return None
    joined = []
    for part in parts:
        if joined and joined[-1] + part in UNIT_WORDS and joined[-1] not in UNITS:
            joined[-1] += part
        else:
            joined.append(part)
    expr = " ".join(joined)
    direct = re.fullmatch(r"(" + INTEGER_OR_DECIMAL + r") ([a-z]+) (?:in|into|in to|to) ([a-z]+)", expr)
    if direct:
        return direct[1], unit_word(direct[2]), unit_word(direct[3])
    reverse = re.fullmatch(
        r"([a-z]+) (?:sind(?: in)?|hat|haben|ergeben|stecken in|passen in|in|are in|are there in) ("
        + QUANTITY.pattern
        + r")",
        expr,
    )
    if reverse:
        return (
            "1" if reverse[3] in {"a", "an"} else reverse[3],
            unit_word(reverse[4]),
            unit_word(reverse[1]),
        )
    if not prior:
        return None
    repeated = re.fullmatch(
        r"(?:(?:und|and) )?(?:(?:wie ?viele |wie sieht es |wie saehe es |was ist |what )?(?:mit |bei |in |for |about |fuer |im fall von )|wenn es |(?:mach das auch|dasselbe|das gleiche|do the same) (?:fuer|for) )?"
        + QUANTITY.pattern
        + r"(?: gerechnet| sind| ist| aus)?",
        expr,
    )
    if repeated and (
        expr.startswith(
            (
                "und ",
                "and ",
                "wie ",
                "was ",
                "what ",
                "mach ",
                "das ",
                "dasselbe ",
                "do ",
                "bei ",
                "fuer ",
                "for ",
            )
        )
        or QUANTITY.fullmatch(expr)
    ):
        return "1" if repeated[1] in {"a", "an"} else repeated[1], unit_word(repeated[2]), prior
    return None


_CALENDAR = re.compile(
    r"wie ?viele? (sekunden|minuten|stunden) (?:hat|hatte|haben|sind an) (?:der |dieser tag |der tag am )?"
    r"(heute|gestern|morgen|\d{4}-\d{2}-\d{2}|\d{1,2}\. ?(?:\d{1,2}\. ?|[a-z]+ )\d{4})"
)
_MONTHS = "januar februar maerz april mai juni juli august september oktober november dezember".split()


def calendar_duration(raw, msg, sess):
    """Elapsed seconds between two local calendar boundaries, including clock changes."""
    match = _CALENDAR.fullmatch(raw.strip(" ?!.").casefold().replace("ä", "ae"))
    if not match:
        return None
    target, given = match.groups()
    zone = dt_util.get_default_time_zone()
    try:
        if given in {"gestern", "heute", "morgen"}:
            d = dt_util.now().date() + timedelta(days={"gestern": -1, "heute": 0, "morgen": 1}[given])
        elif "-" in given:
            d = date.fromisoformat(given)
        else:
            day, month, year = given.replace(".", " ").split()
            d = date(int(year), int(month) if month.isdigit() else _MONTHS.index(month) + 1, int(day))
        start = datetime.combine(d, time.min, tzinfo=zone).timestamp()
        end = datetime.combine(d + timedelta(days=1), time.min, tzinfo=zone).timestamp()
        if end <= start or datetime.fromtimestamp(start, zone).date() != d:
            raise ValueError
    except ValueError, OverflowError, OSError:
        return msg.reply("calendar_invalid", ask=True)
    sess.kind = "conversion"
    sess.remember("conversion_target", target)
    unit = UNITS[target]
    return msg.reply(
        "calendar_span",
        date=d.isoformat(),
        zone=str(zone),
        value=msg.number((end - start) / unit[1]),
        unit=unit[2 if msg.lang == "de" else 3],
    )


def local_answer(raw, msg, sess=None):
    text = words(raw)
    if re.fullmatch(
        r"(?:wie spaet ist es|wie viel uhr ist es|wieviel uhr ist es|what time is it)(?: jetzt| now)?", text
    ):
        return msg.reply("local_time", value=dt_util.now().strftime("%H:%M"))
    if re.fullmatch(
        r"(?:welche[snr]? (?:tag|datum|wochentag) (?:haben wir|ist)(?: heute)?|was ist (?:heute )?das datum|what(?: s| is) (?:today s date|the date today)|what day is it(?: today)?)",
        text,
    ):
        now = dt_util.now()
        day = msg.say("weekdays").split("|")[now.weekday()]
        return msg.reply(
            "local_date", day=day, value=now.strftime("%d.%m.%Y" if msg.lang == "de" else "%Y-%m-%d")
        )
    if len(raw) > 150:
        return None
    # Keep punctuation until after locale-sensitive numbers and operators are recognized.
    expr = (
        raw.casefold()
        .replace("ü", "ue")
        .replace("ä", "ae")
        .replace("ö", "oe")
        .replace("×", "*")
        .replace("÷", "/")
        .replace("−", "-")
        .strip(" ?!.")
    )
    phrase = arithmetic_form(" ".join(expr.split()))
    expr = normalize_numbers(phrase, msg.lang).strip()
    # Both operands must be explicit scalars. No conversion of arbitrary
    # device utterances, references or partial phrases into percentages.
    if msg.lang == "de" and (percentage := _PERCENT_OF.fullmatch(expr)):
        expr = f"({percentage[1]} / 100) * {percentage[2]}"
    prior = sess.recall("conversion_target", 120) if sess else None
    converted = conversion(expr, prior)
    if msg.lang == "de" and (not converted or converted[1] not in UNITS):
        converted = duration_conversion(phrase)
    if converted:
        number, source, target = converted
        a, b = UNITS.get(source), UNITS.get(target)
        if a and b and a[0] == b[0]:
            if sess:
                sess.kind = "conversion"
                sess.remember("conversion_target", target)
            return msg.reply(
                "local_conversion",
                value=msg.number(Decimal(number) * a[1] / b[1]),
                unit=b[2 if msg.lang == "de" else 3],
            )
        return None
    if msg.lang == "de" and " oder " in phrase:
        left, _, right = phrase.partition(" oder ")
        if _PORTION.fullmatch(left) and _PORTION.fullmatch(right):
            return msg.reply("calculation_choice", ask=True)
    if msg.lang == "de" and (portion := _PORTION.fullmatch(phrase)):
        if bool(portion[1]) != bool(portion[3]):
            expr = "das " + _SCALE[portion[2]]
    for pattern, symbol in (
        (r"geteilt durch|dividiert durch|durch|divided by", "/"),
        (r"mal|times", "*"),
        ("plus", "+"),
        ("minus|abzueglich", "-"),
    ):
        expr = re.sub(r"\b(?:" + pattern + r")\b", symbol, expr)
    relative = msg.lang == "de" and re.fullmatch(
        r"(?:(?:und|dann) )?(?:das|dieses ergebnis|das ergebnis) ([+*/-]) (.+)", expr
    )
    if relative:
        # Never recover a numeric operand from prose, profile or the model.
        target = sess.recall("arithmetic_result", 120) if sess else None
        if target is None or not re.fullmatch(INTEGER_OR_DECIMAL, relative[2]):
            raise Rejected("which_source")
        expr = f"({target}) {relative[1]} {relative[2]}"
    value = arithmetic(expr)
    if value is None:
        if relative:
            raise Rejected("unsupported")
        return None
    if sess and msg.lang == "de":
        # A plain base-ten scalar is bounded by the arithmetic parser.
        exact = format(value, "f")
        if len(exact) <= 48:
            sess.kind = "calculation"
            sess.remember("arithmetic_result", exact)
    return msg.reply("local_number", value=msg.number(value))
