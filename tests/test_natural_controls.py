"""Natural manual commands and model proposals through the public HA conversation path."""

from time import monotonic
from unittest.mock import AsyncMock

import pytest
from test_household import create, grant, say
from test_semantic import proposal

from custom_components.friday_local.control_proposal import alternative_command
from custom_components.friday_local.intents import FOLLOW, clean, parse_command
from custom_components.friday_local.public_questions import eligible


@pytest.mark.parametrize(
    ("line", "action"),
    [
        ("Schalte das Licht im Flur bitte aus", "off"),
        ("Könntest du bitte das Licht im Flur einschalten?", "on"),
        ("Können Sie das Licht im Flur ausschalten?", "off"),
        ("Could you please turn the hall light on?", "on"),
        ("Okay, switch off the hall light, please.", "off"),
        ("Bitte schalten Sie das Flurlicht ein", "on"),
    ],
)
def test_direct_polite_commands(line, action):
    command = parse_command(line)
    assert command.action == action and "bitte" not in command.target and "please" not in command.target


@pytest.mark.parametrize(
    "line",
    [
        "Wie kann ich das Licht im Flur einschalten?",
        "Schalte nichts bei der Leselampe ein",
        "Schalte die Lampe nie ein",
        "Please don’t turn on the lamp",
        "Schalte den Flur an oder aus",
        "Könntest du die Lampe nicht einschalten?",
        "Schalte die Lampe aus, wenn ich gehe",
        "Ist das Licht im Flur an?",
        "Would you never turn on the lamp?",
    ],
)
def test_questions_conditions_and_negation(line):
    assert parse_command(line) is None and alternative_command(line) is None


@pytest.mark.parametrize(
    "line",
    [
        "Okay, und jetzt wieder an",
        "Und jetzt bitte wieder aus",
        "Please turn it back on",
        "OK and now switch it off again",
    ],
)
def test_followup_particles(line):
    assert FOLLOW.fullmatch(clean(line))


@pytest.mark.parametrize(
    ("line", "allowed"),
    [
        ("Wie hoch ist der Mount Everest?", True),
        ("How does photosynthesis work?", True),
        ("Explain gravity", True),
        ("Was ist das Ohmsche Gesetz?", True),
        ("Wie hoch ist der Mount Everest bei Familie Müller?", False),
        ("Wie schwer ist Lars?", False),
        ("Was ist meine E-Mail-Adresse?", False),
        ("What is gravity for jane@example.com?", False),
        ("Was ist 0049 123456?", False),
        ("Wo liegt der Schlüssel vom Nachbarn?", False),
        ("Wo liegt der Mount Everest? Siehe Karte", False),
        ("Und in welchem Land liegt er?", False),
        ("Wie hoch ist der Mount Everest? 🔑", False),
    ],
)
def test_public_cloud_scope(line, allowed):
    assert eligible(line) is allowed


async def lighting(installed):
    hass, entry, owner = installed
    rt = entry.runtime_data
    eid = create(hass, "light", "sofa", "Leselampe Sofa", "Salon")
    create(hass, "light", "private_sofa", "Privates Sofa", "Salon")
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [eid], "control")
    calls = []

    async def device(call):
        calls.append(call.service)
        hass.states.async_set(call.data["entity_id"], "on" if call.service == "turn_on" else "off")

    for service in ("turn_on", "turn_off"):
        hass.services.async_register("light", service, device)
    rt.settings.update(local_url="http://127.0.0.1", local_model="fixture")
    return rt, eid, calls


async def test_proposal_confirmation_and_local_followups(installed):
    hass, entry, user = installed
    rt, eid, calls = await lighting(installed)

    async def infer(*args):
        _, _, _, body, _ = args
        assert "Privates" not in str(body) and eid not in str(body) and "tools" not in body
        return proposal("on", ["e1"])

    rt.provider.health_supported = False  # This fixture implements chat only.
    rt.provider.request = AsyncMock(side_effect=infer)
    reply, cid = await say(hass, entry, user.id, "Bring bitte die Lampe beim Sofa zum Leuchten")
    assert "Leselampe Sofa" in reply and "?" in reply and not calls
    assert "eingeschaltet" in (await say(hass, entry, user.id, "Ja", cid))[0]
    for line in ("Und jetzt bitte wieder aus", "Okay und jetzt wieder an"):
        await say(hass, entry, user.id, line, cid)
    assert calls == ["turn_on", "turn_off", "turn_on"]
    assert rt.provider.request.await_count == 1
    reply, _ = await say(hass, entry, user.id, "Hey FRIDAY", cid)
    assert reply == rt.messages("de").for_actor(True).say("greeting")
    await say(hass, entry, user.id, "Wieder aus", cid)
    assert len(calls) == 3


@pytest.mark.parametrize(
    "case", ["wrong_action", "unknown", "negative", "expired", "revoke", "other_chat", "question"]
)
async def test_proposal_needs_bound_valid_consent(installed, case):
    hass, entry, user = installed
    rt, eid, calls = await lighting(installed)
    action = "off" if case == "wrong_action" else "on"
    ref = "unknown" if case == "unknown" else "e1"
    rt.provider.health_supported = False  # This fixture implements chat only.
    rt.provider.request = AsyncMock(return_value=proposal(action, [ref]))
    _, cid = await say(hass, entry, user.id, "Schalte die Lampe neben dem Sofa ein")
    if case == "expired":
        next(iter(rt.dialogs.sessions.values())).pending["expires"] = monotonic() - 1
    if case == "revoke":
        await grant(rt, user.id, [eid], "revoke")
    answer = {"negative": "Nein", "question": "Ja?"}.get(case, "Ja")
    await say(hass, entry, user.id, answer, None if case == "other_chat" else cid)
    assert not calls and rt.provider.request.await_count == 1


async def test_proposal_refusals_do_not_dispatch(installed):
    hass, entry, owner = installed
    rt, eid, calls = await lighting(installed)
    msg = rt.messages("de").for_actor(True)
    rt.provider.health_supported = False  # This fixture implements chat only.
    rt.provider.request = AsyncMock(side_effect=RuntimeError("should not call the model"))
    for line in ("Bring das Segelboot zum Leuchten", "Schalte die Schreibtischleuchte ein"):
        assert (await say(hass, entry, owner.id, line))[0] == msg.say("no_target")
    # A model timeout yields a provider error and a new turn cannot approve it.
    from custom_components.friday_local.model import Rejected

    rt.provider.health_supported = False  # This fixture implements chat only.
    rt.provider.request = AsyncMock(side_effect=Rejected("timeout"))
    _, cid = await say(hass, entry, owner.id, "Bring die Lampe beim Sofa zum Leuchten")
    assert (await say(hass, entry, owner.id, "Ja", cid))[0] == msg.say("no_pending")
    assert not calls
    second = create(hass, "light", "other_sofa", "Stehlampe Sofa", "Salon")
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [second], "control")
    reply, _ = await say(hass, entry, owner.id, "Bring die Lampe beim Sofa zum Leuchten")
    assert reply == msg.say("which_target") and rt.provider.request.await_count == 1
    # A real, permitted ref to a weaker match still cannot replace the local best.
    rt.provider.health_supported = False  # This fixture implements chat only.
    rt.provider.request = AsyncMock(return_value=proposal("on", ["e1"]))
    reply, cid = await say(hass, entry, owner.id, "Bring bitte die Leselampe beim Sofa zum Leuchten")
    assert reply == msg.say("which_target")
    assert (await say(hass, entry, owner.id, "Ja", cid))[0] == msg.say("no_pending")
    assert not calls


async def test_disallowed_proposal_metadata_and_reported_speech():
    from custom_components.friday_local.control_proposal import ranked_targets
    from custom_components.friday_local.model import Item

    candidates = [
        Item("light.one", "1", "Sofa", area="Salon"),
        Item("light.two", "2", "Sofa", area="Bad"),
        Item("light.three", "3", "Sofa", area="Salon", restricted=True),
    ]
    assert [item for _, item in await ranked_targets("Sofa im Salon", candidates)] == [candidates[0]]
    assert not await ranked_targets("Garten", candidates)
    assert not parse_command("Ich wollte die Lampe am Sofa einschalten")
    assert not parse_command("Könntest du mir sagen ob wir die Lampe am Sofa einschalten?")
