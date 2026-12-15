"""Private lookups and arithmetic reuse only explicitly authorised, local data."""

from copy import deepcopy

import pytest
from test_v014 import lamp
from test_v022_interpreter import selection
from test_v023_meaning import ON, server

from custom_components.friday_local import memory
from custom_components.friday_local.local_facts import duration_conversion
from custom_components.friday_local.model import Rejected


@pytest.mark.parametrize(
    "question,value",
    [
        ("Wie viele Sekunden hat eine Viertelstunde?", "900 Sekunden"),
        ("Was sind 2 Stunden und 15 Minuten in Minuten?", "135 Minuten"),
        ("Wie viele Minuten haben drei Stunden und zwölf Minuten?", "192 Minuten"),
        ("Rechne eine halbe Stunde in Sekunden um", "1.800 Sekunden"),
        ("Wie viele Minuten hat eine Dreiviertelstunde?", "45 Minuten"),
        ("Zwei Tage und drei Stunden in Stunden", "51 Stunden"),
        ("Was sind 2 Minuten und 30 Sekunden in Minuten?", "2,5 Minuten"),
    ],
)
async def test_whole_duration(installed, question, value):
    rt, _, calls, ask = await lamp(installed)
    request = server(rt, selection(ON))
    answer = await ask(question)
    assert value.replace(".", "") in answer.replace(".", ""), answer
    assert not calls and not request.called and not rt.paid.calls and not rt.db.jobs


@pytest.mark.parametrize(
    "line",
    [
        "minus 1 stunde in minuten",
        "2 stunden und 15 minuten in watt",
        "1 stunde oder 5 minuten in sekunden",
        "1 stunde und 1 stunde in sekunden",
        "timer fuer eine stunde in minuten",
        "eine halbe stunde in stunden und schalte es an",
        "2 stunden ohne 15 minuten in minuten",
        "sekunden hat heute",
        "1 minute 2 stunden in sekunden",
    ],
)
def test_no_partial_duration(line):
    assert duration_conversion(line) is None


async def test_follow_portion(installed):
    rt, _, calls, ask = await lamp(installed)
    request = server(rt, selection(ON))
    assert "24" in await ask("Rechne 48 geteilt durch zwei")
    assert "12" in await ask("Und davon die Hälfte?")
    assert "4" in await ask("Ein Drittel davon?")
    assert "8" in await ask("Dann das Doppelte davon")
    assert "2" in await ask("Davon ein Viertel")
    assert "1" not in await ask("Und davon die Hälfte?", "other")
    await ask("Hallo")
    assert "ergibt" not in await ask("Davon die Hälfte?")
    assert not request.called and not calls and not rt.paid.calls


@pytest.mark.parametrize(
    "key,query", [("Testwort", "Testwrot"), ("Reiseziel", "Reiseziel"), ("Lieblingsobst", "Lieblingsosbt")]
)
async def test_read_only_swap(installed, key, query):
    rt, _, calls, ask = await lamp(installed)
    request = server(rt, selection(ON))
    await ask(f"Merke dir, dass mein {key} Lavendel ist.")
    await ask("Ja")
    facts = deepcopy(rt.journal.data["facts"])
    assert "Lavendel" in await ask(f"Wie lautet mein {query}?")
    if query != key:
        await ask(f"Vergiss mein {query}.")
        await ask("Ja")
        assert rt.journal.data["facts"] == facts
    await ask(f"Vergiss mein {key}.")
    assert not rt.journal.data["facts"]
    assert "Lavendel" not in await ask(f"Wie lautet mein {query}?")
    assert not request.called and not rt.paid.calls and not calls


def test_conflicting_swaps_do_not_display_values():
    facts = [
        {"type": "note", "text": f"mein {name} ist Blau"} for name in ("Testwort", "Tetswrot", "Testwrot")
    ]
    with pytest.raises(Rejected, match="memory_ambiguous"):
        memory._read_subject(facts[:2], "testwrot", {})
    assert memory._read_subject(facts, "testwrot", {}) == facts[2:]
    assert not memory._read_subject(facts[:1], "testwrot", {"testwort": ("switch.dummy",)})
    assert not memory._read_subject(facts[:1], "testwrot", {"testwrot": ("switch.dummy",)})
    for word in ("testwort1", "testwart", "fremdwort", "testwor", "ets twort", "tsetwort2"):
        assert not memory._read_subject(facts[:1], word, {})
