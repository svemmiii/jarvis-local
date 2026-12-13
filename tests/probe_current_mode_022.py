"""Optional comparison for color-mode evidence. Never changes the 022-b result."""

import json
import re
from pathlib import Path

import pytest
from test_household import grant
from test_v014 import lamp
from test_v022_knowledge import model


def prompts():
    source = Path(__file__).with_name("field16") / "cases.jsonl"
    for line in source.read_text(encoding="utf-8").splitlines():
        case = json.loads(line)
        if case["group"] == "de" and case["op"] == "kelvin" and case["prior"] == "on":
            yield case["id"], case["text"]


@pytest.mark.parametrize(("key", "question"), list(prompts()))
async def test_live_color_mode(installed, key, question):
    """Same question after the same action, changing only the available state."""
    h, _, owner = installed
    rt, eid, calls, ask = await lamp(installed)
    provider = model(rt, ["Eine Geschichte."] * 8)
    attributes = {**h.states.get(eid).attributes, "brightness": 178, "color_temp_kelvin": 3861}
    answers = {}
    for mode in ("missing", "rgb", "color_temp", "unavailable", "blocked"):
        cid = key + mode
        h.states.async_set(eid, "off", attributes)
        await ask("Schalte Fensterlicht ein", cid)
        assert calls[-1][:2] == ("turn_on", eid)
        fields = dict(attributes)
        if mode != "missing":
            fields["color_mode"] = "rgb" if mode == "rgb" else "color_temp"
        h.states.async_set(eid, "unavailable" if mode == "unavailable" else "on", fields)
        if mode == "blocked":
            await grant(rt, owner.id, [eid], "block")
        count = len(calls)
        line = await ask(question, cid)
        assert len(calls) == count and not provider and not rt.provider.calls and not rt.paid.calls
        if mode == "color_temp":
            assert re.search(r"3861\s*kelvin", line, re.I), line
        else:
            assert not re.search(r"\d", line), line
        answers[mode] = line
    print("CCT19", json.dumps({"id": key, "question": question, "answers": answers}, ensure_ascii=False))
