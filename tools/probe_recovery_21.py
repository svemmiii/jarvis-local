"""Stand 21. Keep the 23 first-turn misses in the score and test recovery separately.

Run with FRIDAY_LANG_SEED=103737752 and the same PYTHONPATH as probe_natural_19.
The expected binding is fixed from the original utterances, not the current reply.
"""

import pytest
from probe_de_10 import FINGERPRINT, HOMES, PLAN, SEED
from probe_natural_19 import exercise_followup

IDS = """S0159 S0204 S0219 S0234 S0282 S0329 S0339 S0374 S0682 S0687 S0767 S0869
S0919 S0920 S1222 S1232 S1252 S1339 S1359 S1377 S1407 S1417 S1442""".split()
FULL_ONLY = {"S0234", "S0339", "S0869", "S0919", "S0920", "S1339"}
assert SEED == 103737752
assert FINGERPRINT == "6c02a36de14f1f0bbc85336589838e290edef6c0aa5a2902fe1d1cf3a5029407"
CASES = [case for group in PLAN for case in group if case["id"] in IDS]
assert [case["id"] for case in CASES] == IDS


@pytest.mark.parametrize("index,case", list(enumerate(CASES)), ids=IDS)
async def test_recovery(installed, index, case):
    label = HOMES[case["home"]][2]
    question = dict(case, source=label, seed=SEED)
    await exercise_followup(installed, index, question, bound=case["id"] not in FULL_ONLY)
