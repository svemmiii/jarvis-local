"""Cross-check development fixtures against new, individually labelled evaluation requests."""

import ast
import csv
import json
import re
from collections import defaultdict
from difflib import SequenceMatcher

from corpus_022 import ROOT, clean, singles


def previous():
    for path in sorted(ROOT.parent.glob("*.tsv")):
        for record in csv.DictReader(path.read_text().splitlines(), delimiter="\t"):
            if text := record.get("utterance"):
                yield text, path.name
    for path in sorted(ROOT.parent.glob("*.py")):
        if path.name.startswith(("corpus_022", "audit_022", "language_022", "oracle_022")):
            continue
        tree = ast.parse(path.read_text())
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Constant)
                and isinstance(node.value, str)
                and 6 < len(node.value) <= 200
            ):
                if " " in node.value and "\n" not in node.value and "\\" not in node.value:
                    yield node.value, path.name


def key(text):
    return re.sub(r"\b\d+\b", "0", clean(text))


def check():
    prior = {key(v): p for v, p in previous()}
    words = defaultdict(set)
    for old in prior:
        for token in old.split():
            words[token].add(old)
    matches = []
    for row in singles():
        for q in {key(row["utterance"]), key(row["clean"])}:
            for old in sorted(set().union(*(words[t] for t in q.split()))):
                if abs(len(old) - len(q)) > 0.22 * max(len(old), len(q)):
                    continue
                same = set(old.split()) & set(q.split())
                if (
                    len(same) / max(len(set(q.split())), len(set(old.split()))) < 0.6
                    and q[:6] != old[:6]
                    and q[-5:] != old[-5:]
                ):
                    continue
                comp = SequenceMatcher(None, q, old, autojunk=False)
                if (
                    comp.quick_ratio() >= 0.9
                    and comp.ratio() >= 0.90
                    or len(same) >= 4
                    and len(same) == len(set(q.split()) | set(old.split()))
                ):
                    matches.append((row["id"], q, old, prior[old]))
    return len(prior), matches


if __name__ == "__main__":
    total, found = check()
    print(json.dumps({"reference_keys": total, "review": found}, ensure_ascii=False, indent=2))
