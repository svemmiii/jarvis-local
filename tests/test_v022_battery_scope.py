"""X12/X13. Neutral battery questions must stay within the current private profile."""

from homeassistant.auth.const import GROUP_ID_USER
from test_household import grant, say
from test_runtime import message
from test_v020 import fixture_device
from test_v022_personal import household


async def test_neutral_battery_read_is_account_bound(installed):
    h, entry, owner = installed
    rt, _, _, p, _, _, ask = await household(installed)
    peer = await h.auth.async_create_user("Hedi", group_ids=[GROUP_ID_USER])
    await fixture_device(h, peer.id, "Fichte", "Phone", "17")
    await rt.catalog.rebuild()
    for question in (
        "Wie sieht es mit der Batterie beim Telefon aus?",
        "Wie ist der Ladestand am Mobiltelefon?",
        "Wie steht es gerade um den Akku beim Smartphonne?",
        "Wie schaut’s am Smartphone mit dem Akku aus?",
    ):
        result = await ask(question)
        assert "Quarz" in result and "71" in result and "17" not in result, result
        result, _ = await say(h, entry, peer.id, question, "another")
        assert "Fichte" in result and "17" in result and "71" not in result, result
    assert "39" in await ask("Wie ist der aktuelle Akkustand beim Tablet?")
    await grant(rt, owner.id, [p[0]], "block")
    assert "71" not in await ask("Wie ist der Ladestand am Handy?")
    assert not rt.provider.calls


async def test_no_neutral_lookup_across_channels_or_for_private_details(installed):
    _, _, owner = installed
    rt, _, _, _, _, _, _ = await household(installed)
    for n, line in enumerate(
        (
            "Wie ist der Akku am Handy von Elke?",
            "Wie ist der Akku am Handy meiner Schwester?",
            "Wie ist der Akku am Handy und Tablet?",
            "Wie ist der Ladestand beim fremden Smartphone?",
            "Wie ist die Batterie beim Handy von dem Mann?",
            "Wie ist der Standort am Handy?",
            "Wie ist DND am Handy?",
            "Wie ist der Akku beim Handy von uns?",
            "Welche Daten beim Handy?",
            "Wie ist der Akku beim Tablet in der Küche?",
            "Wie ist der Akku bei ihrem Tablet?",
        )
    ):
        reply, _ = await rt.handle(message(owner, line), f"privacy-{n}")
        assert all(w not in reply for w in ("71", "39", "Basalt", "Quarz")), (line, reply)
    req = message(owner, "Wie ist der Akku am Handy?")
    req.device_id = "shared-panel"
    answer, _ = await rt.handle(req, "shared")
    assert "71" not in answer and "Quarz" not in answer
    assert not rt.provider.calls


async def test_neutral_battery_choices_stay_bound(installed):
    h, entry, owner = installed
    rt, _, _, _, _, _, ask = await household(installed)
    await fixture_device(h, owner.id, "Kiefer", "Phone", "23")
    await rt.catalog.rebuild()
    result = await ask("Wie ist der Akku am Handy?")
    assert "23" not in result and "71" not in result
    assert "Kiefer" in result and "Quarz" in result
    assert "23" in await ask("Kiefer")
    rt.settings.update(everyday=False)
    assert "71" not in await ask("Wie ist der Akku am Handy?")
    assert not rt.provider.calls
