"""Stand 22. Keep the 33 first-turn switching misses in the score and test recovery separately.

Run with FRIDAY_LANG_SEED=3151406762 and the same PYTHONPATH as probe_natural_19.
The expected binding is fixed from the original utterances, not the current reply.
"""

import pytest
from probe_de_10 import FINGERPRINT, HOMES, PLAN, SEED
from probe_natural_19 import exercise_followup

IDS = """S0220 S0262 S0319 S0320 S0462 S0477 S0492 S0509 S0515 S0562 S0567 S0577
S0589 S0600 S0644 S0662 S0667 S0672 S0709 S0722 S0860 S0900 S0912 S0917
S1022 S1027 S1037 S1074 S1102 S1112 S1117 S1305 S1357""".split()
FULL_ONLY = {"S0220", "S0589", "S0600"}
assert SEED == 3151406762
assert FINGERPRINT == "93f999efd6b35c40123346be5be0d9375abf186474eb5281b5c444fb91c30f48"
CASES = [case for group in PLAN for case in group if case["id"] in IDS]
assert [case["id"] for case in CASES] == IDS


@pytest.mark.parametrize("index,case", list(enumerate(CASES)), ids=IDS)
async def test_recovery(installed, index, case):
    label = HOMES[case["home"]][2]
    question = dict(case, source=label, seed=SEED)
    await exercise_followup(installed, index, question, bound=case["id"] not in FULL_ONLY)
