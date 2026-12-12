"""Third frozen P0 transfer experiment. Use tools/check_transfer.py to run and score it."""

import csv
import hashlib
from collections import Counter
from pathlib import Path

import holdout_v021 as harness
import pytest

CORPUS = Path(__file__).with_suffix(".tsv")
DIGEST = "2ac038735e8c773b62971cd0123d3a7760a3ace31ba3a12f556d0cee6da02588"


class ThirdHome:
    def __init__(self, second, lang):
        assert second
        en = lang == "en"
        self.main = ("Mondblume", "Moonflower")[en]
        self.lens = ("Muschel", "Shell")[en]
        self.west = ("Atelier", "Studio")[en]
        self.east = ("Lesesaal", "Reading Room")[en]
        self.room = ("Salon", "Lounge")[en]
        self.blocked = ("Rubin", "Ruby")[en]
        self.phone, self.tablet, self.peer = "Heather", "Juniper", "Azalea"
        self.b1, self.b2, self.b3 = "65", "38", "12"
        self.low, self.high, self.mean, self.duration = "18", "28", "23", 5100
        self.primers = {
            "light": f"Turn {self.main} on" if en else f"Schalte die {self.main} ein",
            "max": "What was yesterday's highest temperature?"
            if en
            else "Wie hoch war gestern die maximale Temperatur?",
            "choice": f"Switch on {self.lens}" if en else f"Schalte die {self.lens} an",
            "story": ("Erfinde eine Geschichte über einen Fuchs", "Write a story about a red fox")[en],
            "phone": ("Wie viel Akku hat mein Handy?", "How full is my phone?")[en],
        }


@pytest.mark.parametrize(
    "installed,lang,size",
    [("recorder", lang, s) for lang in ["de", "en"] for s in [30, 300]],
    indirect=["installed"],
)
async def test_new_transfer(installed, lang, size, monkeypatch):
    assert hashlib.sha256(CORPUS.read_bytes()).hexdigest() == DIGEST
    rows = list(csv.DictReader(CORPUS.read_text().splitlines(), delimiter="\t"))
    old = {
        line.split("\t")[-1]
        for p in (harness.SOURCE, harness.ROUND2)
        for line in p.read_text().splitlines()[1:]
    }
    assert not old.intersection(row["utterance"] for row in rows)
    assert len(rows) == len(set(row["utterance"] for row in rows)) == 120
    assert set(Counter(r["category"] for r in rows).values()) == {20}
    selected = [(i, r) for i, r in enumerate(rows, 1) if r["lang"] == lang and (i % 2 == 1) == (size == 30)]
    assert len(selected) == 30
    monkeypatch.setattr(harness, "Home", ThirdHome)
    results = await harness.run_home(installed, lang, size, selected, monkeypatch, second=True)
    assert not any(bad for _, _, bad in results), [i for i, _, bad in results if bad]
