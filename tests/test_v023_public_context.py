"""A23-28. No remote request. Inspect the exact, approved term at the adapter."""

from datetime import datetime
from unittest.mock import AsyncMock

import pytest
from test_v014 import lamp
from test_v022_unit_dialog import session
from test_v023_meaning import server

from custom_components.friday_local import encyclopedia as wiki
from custom_components.friday_local.model import Rejected

NAME = "Nora Sommer"
LEAD = "Nora Sommer (* 11. August 1983 in Musterstadt) ist eine fiktive Autorin."
PERSON = (NAME, LEAD, 843)
FOLLOW = "Und wie alt ist sie?"


async def prepare(installed, monkeypatch, *responses):
    rt, _, log, ask = await lamp(installed)
    request = server(rt)
    rt.settings.update(research_enabled=True)
    fetch = AsyncMock(side_effect=responses)
    monkeypatch.setattr(wiki, "lookup", fetch)
    return rt, log, ask, request, fetch


async def consent(ask, fetch):
    assert "öffentliche" in await ask("Recherchiere " + NAME)
    assert "Wikipedia" in await ask("Ja")
    fetch.assert_not_awaited()
    reply = await ask("Ja")
    fetch.assert_awaited_once_with("nora sommer", "de")
    return reply


@pytest.mark.parametrize(
    "line", ["Such nach Photosynthese", "Suche bitte nach Photosynthese", "Such mal nach Photosynthese"]
)
async def test_public_search_needs_explicit_consent(installed, monkeypatch, line):
    rt, log, ask, request, fetch = await prepare(
        installed, monkeypatch, ("Photosynthese", "Pflanzen wandeln Licht um.", 53)
    )
    prompt = await ask(line)
    assert "Wikipedia" in prompt and "photosynthese" in prompt.casefold(), prompt
    await ask("Nein")
    await ask("Ja")
    fetch.assert_not_awaited()
    await ask(line)
    assert "curid=53" in await ask("Ja")
    fetch.assert_awaited_once_with("photosynthese", "de")
    assert not log and not request.called


async def test_corrected_public_topic_preview(installed, monkeypatch):
    rt, log, ask, request, fetch = await prepare(
        installed, monkeypatch, ("Photosynthese", "Ein Prozess im Blatt.", 81)
    )
    prompt = await ask("Such nach Photosyntese")
    assert "photosynthese" in prompt.casefold() and "Wikipedia" in prompt, prompt
    fetch.assert_not_awaited()
    await ask("Ja?")
    await ask("Ja")
    fetch.assert_not_awaited()
    assert not log and not request.called


@pytest.mark.parametrize(
    "line",
    [
        "Such nach meinem Handy",
        "Such nach Fensterlicht",
        "Such nach meinem Passwort",
        "Such nach sensor.intern",
        "Such nach Wasser und schalte Fensterlicht ein",
        "Such nicht nach Blumen",
        "Such nach https://example.com",
        "Such nach dem Gerät von meiner Schwester",
    ],
)
async def test_search_is_not_a_bypass(installed, monkeypatch, line):
    rt, log, ask, request, fetch = await prepare(installed, monkeypatch)
    await ask(line)
    slot = session(installed).pending.get("type")
    assert slot not in {"public_research", "public_status", "public_choice"}, slot
    await ask("Ja")
    await ask("Ja")
    fetch.assert_not_awaited()
    assert not log


async def test_corrected_name_requires_both_decisions_again(installed, monkeypatch):
    rt, log, ask, request, fetch = await prepare(installed, monkeypatch, Rejected("research_empty"), PERSON)
    assert "öffentliche" in await ask("Recherchiere Nora Somemr")
    assert "Wikipedia" in await ask("ja")
    assert "korrigierten" in await ask("ja")
    assert "öffentliche" in await ask("Ich meinte Nora Sommer")
    assert "Wikipedia" in await ask("Ja")
    fetch.assert_awaited_once_with("nora somemr", "de")
    assert "curid=843" in await ask("Ja")
    answer = await ask(FOLLOW)
    assert "1983-08-11" in answer and "curid=843" in answer, answer
    assert [c.args for c in fetch.await_args_list] == [("nora somemr", "de"), ("nora sommer", "de")]
    assert not request.called and not log


@pytest.mark.parametrize(("day", "expected"), [(10, 42), (11, 43)])
async def test_age_from_confirmed_page_only(installed, monkeypatch, day, expected):
    rt, log, ask, request, fetch = await prepare(installed, monkeypatch, PERSON)
    monkeypatch.setattr(wiki, "now", lambda: datetime(2026, 8, day, 11))
    assert "curid=843" in await consent(ask, fetch)
    sess = session(installed)
    assert LEAD not in repr(sess.refs)
    reply = await ask(FOLLOW)
    assert all(
        v in reply for v in (str(expected) + " Jahre", NAME, "curid=843", "1983-08-11", f"2026-08-{day}")
    ), reply
    assert not sess.pending and not request.called and not log and fetch.await_count == 1


@pytest.mark.parametrize("event", ["other", "disable", "expire", "topic"])
async def test_no_age_after_dialog_change(installed, monkeypatch, event):
    rt, log, ask, request, fetch = await prepare(installed, monkeypatch, PERSON)
    await consent(ask, fetch)
    if event == "disable":
        rt.settings["research_enabled"] = False
    if event == "expire":
        sess = session(installed)
        stamp, data = sess.refs["public_article"]
        sess.refs["public_article"] = (stamp - 125, data)
    if event == "topic":
        await ask("Hallo")
    reply = await ask(FOLLOW, "elsewhere" if event == "other" else "chat14")
    assert all(v not in reply for v in (NAME, "curid=843", "1983", "Jahre alt")), reply
    await ask("Ja")
    assert fetch.await_count == 1 and not log


@pytest.mark.parametrize(
    "lead",
    [
        "Nora Sommer ist eine Autorin ohne bekanntes Geburtsdatum.",
        "Nora Sommer schrieb über Ina Herbst (* 11. August 1983).",
        "Nora Sommer (* 11. August 1983, † 12. April 2001) war eine Autorin.",
        "Nora Sommer (* 11. August 1983) schrieb über Ina Herbst (* 1. April 1951).",
        "Nora Sommer (* 31. Februar 1983) ist eine Autorin.",
        "Nora Sommer (* 11. August 2983) ist eine Autorin.",
    ],
)
async def test_ambiguous_lead_cannot_supply_an_age(installed, monkeypatch, lead):
    rt, log, ask, request, fetch = await prepare(installed, monkeypatch, (NAME, lead, 843))
    assert "curid=843" in await consent(ask, fetch)
    reply = await ask(FOLLOW)
    assert "Geburtsdatum" in reply and "Jahre alt" not in reply, reply
    assert fetch.await_count == 1 and not request.called and not log
