"""X06, X08, X10. Signs in raw device settings and ambiguous ordinals must survive parsing."""

import pytest
from test_household import create, grant, say
from test_v014 import bind, lamp

from custom_components.friday_local.intents import invalid_setting, parse_command


@pytest.mark.parametrize(
    "value",
    [
        "–80%",
        "53 %%",
        "—7 %",
        "＋18%",
        "− 22 Prozent",
        "‐45 %",
        "±16%",
        "43‰",
        "²%",
        "77％％",
        "～37 %",
        "17½%",
        "＜59%",
        "2 ／ 3%",
        "4, 3 %",
    ],
)
def test_original_lexeme(value):
    phrase = "Mach das Licht auf " + value
    assert invalid_setting(phrase) and parse_command(phrase) is None


async def test_invalid_levels_cannot_switch_or_become_pending(installed):
    rt, eid, log, ask = await lamp(installed)
    for i, setting in enumerate(
        [
            "–80%",
            "53 %%",
            "— 30 %",
            "‐10 Prozent",
            "＋45%",
            "⁺25%",
            "±72%",
            "3, 5%",
            "63‰",
            "⁷⁵%",
            "~27 %",
            "<17%",
        ]
    ):
        cid = "value" + str(i)
        await ask("Mach Fensterlicht auf " + setting, cid)
        await ask("ja", cid)
        assert not log and not rt.planner.tasks and not rt.provider.calls, setting
    await ask("Mach Fensterlicht auf 53 %")
    assert len(log) == 1 and log[0][3]["brightness_pct"] == 53


async def test_non_ordinal_does_not_consume_or_execute_selection(installed):
    hass, entry, user = installed
    rt = entry.runtime_data
    log = []
    lamps = [create(hass, "light", key, "Hoflicht", key) for key in ("innen", "aussen")]
    await rt.catalog.rebuild()
    await grant(rt, user.id, lamps, "control")
    bind(hass, "light", "turn_on turn_off", log)

    async def ask(q):
        return (await say(hass, entry, user.id, q, "ordinal"))[0]

    assert "Hoflicht" in await ask("Schalte das Hoflicht ein")
    for q in ["−1", "– 1", "+2", "Nr. -2", "1?", "2 %", "½", "²"]:
        await ask(q)
        assert not log, q
    await ask("1")
    assert len(log) == 1 and log[0][0] == "turn_on"
    await ask("1")
    assert len(log) == 1
