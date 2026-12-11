"""Local speech style is deterministic, bounded to safe outcomes and scoped to the speaker."""

import pytest

from custom_components.friday_local.const import DEFAULTS
from custom_components.friday_local.messages import Messages, load_catalogs
from custom_components.friday_local.personality import style_preview


@pytest.fixture(scope="module")
def catalogs():
    return load_catalogs()


@pytest.mark.parametrize("language", ["de", "en"])
@pytest.mark.parametrize(
    ("key", "changed"),
    [("length", 15), ("humor", 80), ("formality", 20), ("initiative", 80)],
)
def test_sliders_are_audible(language, key, changed, catalogs):
    msg = Messages(language, catalogs[language], DEFAULTS)
    assert style_preview(msg, {key: changed}) != style_preview(msg, {})
    assert (
        "Example light" in style_preview(msg, {})
        if language == "en"
        else "Beispiellampe" in style_preview(msg, {})
    )


@pytest.mark.parametrize("language", ["de", "en"])
def test_profile_privacy_and_vocative(language, catalogs):
    settings = {**DEFAULTS, "profile_name": "Nova", "honorific": "Captain", "initiative": 85}
    msg = Messages(language, catalogs[language], settings)
    assert "Captain Nova" in msg.for_actor(True).say("greeting")
    assert "Captain" not in msg.for_actor(False).say("greeting")
    assert "Nova" not in msg.for_actor(False).say("greeting")
    empty = Messages(language, catalogs[language], {**settings, "profile_name": "", "honorific": ""})
    assert "," not in empty.for_actor(True).say("greeting")
    casual = Messages(language, catalogs[language], {**settings, "formal": False})
    assert casual.for_actor(True).say("greeting") != msg.for_actor(True).say("greeting")
    assert not casual.reply("greeting").ask


@pytest.mark.parametrize("extent,register", [(0, 0), (40, 85), (100, 100)])
def test_control_address_independent_of_sliders(extent, register, catalogs):
    settings = {
        **DEFAULTS,
        "length": extent,
        "formality": register,
        "honorific": "Captain",
        "profile_name": "Nova",
    }
    for language in ("de", "en"):
        msg = Messages(language, catalogs[language], settings)
        owner = msg.for_actor(True).say("turned_on", name="A1")
        assert owner.startswith("Captain, ") and "Nova" not in owner
        assert "Captain" not in msg.for_actor(False).say("turned_on", name="A1")


@pytest.mark.parametrize("language", ["de", "en"])
def test_errors_and_cost_unaffected(language, catalogs):
    settings = {
        **DEFAULTS,
        "length": 100,
        "humor": 100,
        "formality": 0,
        "initiative": 100,
        "formal": False,
        "honorific": "Captain",
        "profile_name": "Nova",
    }
    msg = Messages(language, catalogs[language], settings).for_actor(True)
    for key in ["schema", "denied", "unconfirmed", "unavailable", "timeout", "failed"]:
        assert msg.say(key) == catalogs[language][key]
        assert not msg.reply(key).ask
    for key, values in [
        ("pay", {"model": "demo", "cost": "0.001", "question": "Example?"}),
        ("partial", {"success": 1, "count": 3}),
    ]:
        assert msg.say(key, **values) == catalogs[language][key].format(**values)


def test_du_and_sie(catalogs):
    settings = {**DEFAULTS, "formal": False}
    assert Messages("de", catalogs["de"], settings).say("which_source") == "Welchen Messwert meinst du?"
    assert Messages("de", catalogs["de"], DEFAULTS).say("which_source") == "Welchen Messwert meinen Sie?"


async def test_short_control_through_home_assistant_uses_owner_title(installed):
    from test_household import create, grant, say

    hass, entry, owner = installed
    rt = entry.runtime_data
    rt.settings.update(honorific="Captain", profile_name="Vega", length=0, formality=0)
    lamp = create(hass, "light", "desk", "Tischlampe")
    await rt.catalog.rebuild()
    await grant(rt, owner.id, [lamp], "control")

    async def turn_on(call):
        hass.states.async_set(call.data["entity_id"], "on", context=call.context)

    hass.services.async_register("light", "turn_on", turn_on)
    speech, _ = await say(hass, entry, owner.id, "Schalte die Tischlampe ein")
    assert speech.startswith("Captain, ") and "Vega" not in speech
    assert hass.states.get(lamp).state == "on"
    assert rt.provider.calls == rt.paid.calls == 0


@pytest.mark.asyncio
async def test_live_style_preview_uses_fictitious_data(installed):
    import asyncio

    import aiohttp

    hass, entry, owner = installed
    await hass.async_start()
    rt = entry.runtime_data
    before = rt.provider.calls, rt.paid.calls, rt.rights_revision, rt.db.revision
    url = f"http://127.0.0.1:{hass.http.server_port}/api/websocket"
    refresh = await hass.auth.async_create_refresh_token(owner, client_id="https://example.test/")
    token = hass.auth.async_create_access_token(refresh)
    async with aiohttp.ClientSession() as session, asyncio.timeout(10), session.ws_connect(url) as ws:
        assert (await ws.receive_json())["type"] == "auth_required"
        await ws.send_json({"type": "auth", "access_token": token})
        assert (await ws.receive_json())["type"] == "auth_ok"
        await ws.send_json({"id": 1, "type": "friday_local/list"})
        settings = (await ws.receive_json())["result"]["style"]
        assert {
            "formal",
            "honorific",
            "profile_name",
            "initiative",
            "humor",
            "length",
            "formality",
        } == settings.keys()
        settings.update(humor=90, initiative=80, formal=False, profile_name="Vega", honorific="Captain")
        await ws.send_json(
            {"id": 2, "type": "friday_local/style_preview", "style": settings, "language": "de"}
        )
        response = await ws.receive_json()
        assert response["success"]
        assert all(
            word in response["result"]["sample"]
            for word in ("Captain Vega", "dir helfen", "Beispiellampe", "Dienstweg")
        )
        assert response["result"]["sample"].count("Captain") == 1
    assert before == (rt.provider.calls, rt.paid.calls, rt.rights_revision, rt.db.revision)
