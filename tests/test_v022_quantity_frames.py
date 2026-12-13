"""X15. Literal operands, unchanged signs and no hand-off to a language model."""

import pytest
from test_v014 import lamp

from custom_components.friday_local.local_facts import arithmetic, arithmetic_form, normalize_numbers


@pytest.mark.parametrize(
    ("line", "answer"),
    [
        ("wie lautet das ergebnis von 14 mal 81", 1134),
        ("rechne einmal 19 plus -8 aus", 11),
        ("dann rechne -42 durch -6", 7),
        ("rechne mir 184 dividiert durch 4 aus", 46),
        ("was macht 12,5 plus 2,5", 15),
        ("sag mir mal, was 37 plus 19 ist", 56),
        ("ziehe von 3 19 ab", -16),
        ("subtrahiere 3 von 19", 16),
        ("suubtrahiere 19 von 3", -16),
        ("berechne die differenz von -13 und -7", -6),
        ("wie oft passt 9 in 198", 22),
        ("nenne das produkt aus -19 und 8", -152),
        ("zaehle 9 zu 13 dazu", 22),
        ("bitte die summe aus 74 und 18 berechnen", 92),
        ("what does 149 plus 1 come to", 150),
        ("please work out 13 times 11", 143),
        ("subtract 13 from 2", -11),
        ("calculate the quotient of 72 and 3", 24),
        ("multiply -5 by -11", 55),
    ],
)
def test_numeric_form(line, answer):
    # Use the same literal evaluator as the agent, independent of response formatting.
    expr = normalize_numbers(arithmetic_form(line), "de")
    assert arithmetic(expr) == answer, expr


@pytest.mark.parametrize(
    "line",
    [
        "was macht 12 minuus 3",
        "rechne 8 geteilt durch 0",
        "addiere 1 und 2 und 4",
        "nenne die summe aus 2 und 3 prozent",
        "was macht 3 plus 8 wenn die lampe an ist",
        "rechne mal 6 durch 4 und schalte das licht ein",
        "subtract 5 from @ 4",
        "what does 10 plus 4 come to when doubled",
        "subtrahiere 8 von 3 statt 5",
        "wie oft passt 0 in 18",
        "was macht 1e4 plus 3",
    ],
)
def test_no_partial_expression(line):
    assert arithmetic(normalize_numbers(arithmetic_form(line), "de")) is None


async def test_calculations_stay_local(installed):
    rt, _, log, ask = await lamp(installed)
    for line, expected in [
        ("Nenne mir die Summe aus 13,5 und 11,5.", "25"),
        ("Dann rechne 86 mal 5.", "430"),
        ("Wie lautet das Ergebnis von 574 dividiert durch 7?", "82"),
    ]:
        out = await ask(line)
        assert expected in out, out
    assert not log and not rt.provider.calls
