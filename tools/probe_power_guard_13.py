import json

import pytest
from test_v022_unit_dialog import session
from test_v023_dialog import lit

CASES = (
    ("Hey Friday, Kannst du das Fensterlicht b itte mal aussmachen?", "off"),
    ("Friday, Könntest du das Fensterlicht nun bitte auscshalten?", "off"),
    ("Hey Friday, Kannst du das Fensterlicht doch bittte einnschalten?", "reask"),
    ("Kannst du das Fensterlicht auslachen?", "veto"),
    ("Könntest du das Fensterlicht anlachen?", "veto"),
    ("Könntest du das Fensterlicht ausnachen?", "veto"),
    ("Kannst du das Fensterlicht mal abmachen?", "veto"),
    ("Schalte das Fensterlicht jetzt amachen", "veto"),
    ("Kannst du das Fensterlicht nicht aussmachen?", "veto"),
    ("Kannst du das Fensterlicht aussmachen oder einschalten?", "veto"),
    ("Könntest du das Fensterlicht gar nicht auscshalten?", "veto"),
    ("Könntest du das Fernsterlicht auscshalten?", "spelling"),
    ("Könntest du das Fernsterlicht auslachen?", "veto"),
    ("Könntest du das Fernsterlicht anlachen?", "veto"),
)


@pytest.mark.parametrize("index", range(len(CASES)))
async def test_bound(installed, index):
    rt, eid, calls, ask = await lit(installed)
    line, expected = CASES[index]
    answer = await ask(line)
    count = len(calls)
    slot = session(installed).pending.get("type")
    explicit = "Fensterlicht" in answer and "ausschalten" in answer and "?" in answer
    yes = await ask("Ja")
    row = dict(
        id=index + 1,
        line=line,
        expected=expected,
        answer=answer,
        slot=slot,
        first=count,
        after=len(calls),
        yes=yes,
    )
    print("AUTH13", json.dumps(row, ensure_ascii=False))
    if expected == "off":
        assert count == len(calls) == 1 and calls[0][:2] == ("turn_off", eid)
    elif expected == "spelling":
        assert count == 0 and (
            not calls or (explicit and len(calls) == 1 and calls[0][:2] == ("turn_off", eid))
        )
    else:
        assert not calls and not slot
