"""Bounded arithmetic and local clock queries. All operands originate in the spoken text."""

import ast
import operator
import re
from decimal import Decimal, DecimalException

from homeassistant.util import dt as dt_util

from .model import words

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}
NUMBERS = dict(
    zip("null eins zwei drei vier fuenf sechs sieben acht neun zehn elf zwoelf".split(), range(13))
)
NUMBERS.update(
    zip("zero one two three four five six seven eight nine ten eleven twelve".split(), range(13))
)
NUMBERS.update({"ein": 1, "eine": 1, "einen": 1})
UNITS = {}
for group, factor, de, en, aliases in (
    ("time", 1, "Sekunden", "seconds", "sekunde sekunden second seconds s"),
    ("time", 60, "Minuten", "minutes", "minute minuten minutes min"),
    ("time", 3600, "Stunden", "hours", "stunde stunden hour hours h"),
    ("time", 86400, "Tage", "days", "tag tage tagen day days"),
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
    text = re.sub(r"\b[a-z]+\b", lambda m: str(NUMBERS.get(m[0], m[0])), text)
    if lang == "de":
        text = re.sub(r"(?<=\d)\.(?=\d{3}(?:\D|$))", "", text)
        return re.sub(r"(?<=\d),(?=\d)", ".", text)
    return re.sub(r"(?<=\d),(?=\d{3}(?:\D|$))", "", text)


def local_answer(raw, msg):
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
        .replace("×", "*")
        .replace("÷", "/")
        .replace("−", "-")
        .strip(" ?!.")
    )
    expr = re.sub(
        r"^(?:(?:wie ?viel(?:e)?|was|how much|how many|what) (?:sind |ist |is |are )?|berechne |rechne |calculate )",
        "",
        expr,
    )
    expr = normalize_numbers(expr, msg.lang).strip()
    match = re.fullmatch(r"([0-9]{1,14}(?:\.\d{1,8})?) ([a-z]+) (?:in|in to|to) ([a-z]+)", expr)
    reverse = re.fullmatch(r"([a-z]+) (?:sind|hat|haben|in|are in) (\d{1,14}(?:\.\d{1,8})?) ([a-z]+)", expr)
    if match or reverse:
        number, source, target = match.groups() if match else (reverse[2], reverse[3], reverse[1])
        a, b = UNITS.get(source), UNITS.get(target)
        if a and b and a[0] == b[0]:
            return msg.reply(
                "local_conversion",
                value=msg.number(Decimal(number) * a[1] / b[1]),
                unit=b[2 if msg.lang == "de" else 3],
            )
        return None
    for pattern, symbol in (
        (r"geteilt durch|divided by", "/"),
        (r"mal|times", "*"),
        ("plus", "+"),
        ("minus", "-"),
    ):
        expr = re.sub(r"\b(?:" + pattern + r")\b", symbol, expr)
    value = arithmetic(expr)
    return msg.reply("local_number", value=msg.number(value)) if value is not None else None
