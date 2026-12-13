"""X18. Replayed consent and alternate titles cannot silently expand public egress."""

import pytest
from test_v021_devices import dialogue

from custom_components.friday_local import encyclopedia as wiki
from custom_components.friday_local.model import Rejected


async def test_empty_retry_is_not_consent(installed, monkeypatch):
    h, entry, user = installed
    rt = entry.runtime_data
    rt.settings.update(research_enabled=True, diagnostic_trace=True)
    ask = dialogue(installed)
    sent = []

    async def lookup(term, lang):
        sent.append((term, lang))
        if len(sent) == 1:
            raise Rejected("research_empty")
        return (
            "Testtitel",
            "Ein erster vollständiger Satz. Eine zweite Aussage. " + "Unvollständig " * 100,
            83,
        )

    monkeypatch.setattr(wiki, "lookup", lookup)
    assert "öffentliche" in await ask("Recherchiere Ada Lovalace")
    assert "Wikipedia" in await ask("Ja")
    assert not sent
    assert "korrigierten" in await ask("Ja")
    assert "öffentliche" in await ask("Und was ist mit Ada Lovelace?")
    assert "ada lovelace" in (await ask("ja")).lower()
    assert sent == [("ada lovalace", "de")]
    line = await ask("ja")
    assert "curid=83" in line and "zweite Aussage." in line and "Unvollständig" not in line, line
    await ask("ja")
    assert sent == [("ada lovalace", "de"), ("ada lovelace", "de")]
    assert not rt.provider.calls


async def test_science_and_private_retry(installed, monkeypatch):
    rt = installed[1].runtime_data
    rt.settings.update(research_enabled=True)
    sent = []

    async def lookup(term, lang):
        sent.append((term, lang))
        raise Rejected("research_empty")

    monkeypatch.setattr(wiki, "lookup", lookup)
    ask = dialogue(installed)
    line = await ask("Recherchiere die Entstehung von Gewittern")
    assert "Wikipedia" in line and "gewitter" in line.lower() and not sent, line
    await ask("Nein")
    await ask("Ja")
    assert not sent
    for private in ["Und was ist mit meinem Handy?", "sensor.batterie", "mein Passwort"]:
        await ask("Recherchiere eine unbekannte Sache")
        await ask("ja")
        await ask("ja")
        n = len(sent)
        await ask(private)
        await ask("ja")
        await ask("ja")
        assert len(sent) == n
    assert len(sent) == 3
    assert not rt.provider.calls


def test_full_sentences_and_no_raw_truncation():
    ok = "Jeder Satz steht für sich."
    assert wiki.complete_sentences(ok + " Danach folgt ein Rest ohne Ende", 60) == ok
    assert wiki.complete_sentences(ok + " Weitere Gedanken ...", 100) == ok
    for example in ("x" * 300 + ".", "Kein Abschluss ...", "Ohne Ende"):
        with pytest.raises(Rejected, match="research_extract"):
            wiki.complete_sentences(example, 100)


async def test_response_body_limits_and_redirects():
    import aiohttp
    from aiohttp import web

    page = {"ns": 0, "pageid": 15, "title": "Wolke"}
    responses = {
        "redirect": (web.Response(status=302, headers={"Location": "/unexpected"}), "http"),
        "type": (web.Response(text="response"), "format"),
        "payload": (web.Response(body=b"{", content_type="application/json"), "format"),
        "encoding": (
            web.Response(body=b"{}", content_type="application/json", headers={"Content-Encoding": "gzip"}),
            "encoding",
        ),
        "nested": (web.json_response({"query": {"pages": {}}}), "format"),
        "array": (web.json_response([page]), "format"),
        "many": (web.json_response({"query": {"pages": [page] * 6}}), "limit"),
        "large": (web.json_response({"query": {"pages": [{**page, "extract": "z" * 262145}]}}), "limit"),
        "excluded": (
            web.json_response(
                {
                    "query": {
                        "pages": [
                            {**page, "pageid": True},
                            {**page, "ns": 1},
                            {**page, "title": "<HTML>"},
                            {**page, "missing": True},
                            page,
                        ]
                    }
                }
            ),
            None,
        ),
    }
    received = []

    async def endpoint(request):
        key = request.match_info["key"]
        received.append(key)
        return responses[key][0]

    app = web.Application()
    app.router.add_get("/{key}", endpoint)
    runner = web.AppRunner(app)
    await runner.setup()
    try:
        site = web.TCPSite(runner, "127.0.0.1", 0)
        await site.start()
        url = f"http://127.0.0.1:{runner.addresses[0][1]}/"
        async with aiohttp.ClientSession(auto_decompress=False) as session:
            for name, (_, reason) in responses.items():
                if reason:
                    with pytest.raises(Rejected, match="research_" + reason):
                        await wiki.api(session, url + name)
                else:
                    assert await wiki.api(session, url + name) == [page]
        assert received == list(responses)
    finally:
        await runner.cleanup()


async def test_disambiguation_canonical_resolution_and_missing_detail(monkeypatch):
    from unittest.mock import AsyncMock

    page = {"pageid": 25, "title": "Wolke"}
    query = AsyncMock(side_effect=[[page], [{**page, "extract": "Eine Wolke."}]])
    monkeypatch.setattr(wiki, "api", query)
    assert (await wiki.retrieve(None, "", "wolke"))[0] == "Wolke"
    assert query.await_args.kwargs["pageids"] == "25"
    for detail, suffix in (
        ([], "extract"),
        ([dict(page, pageprops={"disambiguation": ""})], "disambiguation"),
        ([dict(page, extract="ü" * 6200)], "limit"),
    ):
        query.side_effect = [[page], detail]
        with pytest.raises(Rejected, match="research_" + suffix):
            await wiki.retrieve(None, "", "wolke")
    query.side_effect = [[dict(page, title="Wolke A"), dict(page, title="Wolke B")]]
    with pytest.raises(wiki.Ambiguous) as caught:
        await wiki.retrieve(None, "", "wolke")
    assert caught.value.titles == ["Wolke A", "Wolke B"]


async def test_public_choice_rechecks_consent_and_revocation(installed, monkeypatch):
    from unittest.mock import AsyncMock

    from test_v022_personal import household

    from custom_components.friday_local.context import Session

    rt, actor, *_ = await household(installed)
    rt.settings.update(research_enabled=True)
    msg, sess = rt.messages("de"), Session()
    lookup = AsyncMock(
        side_effect=[
            wiki.Ambiguous(["Ceres Planet", "Ceres Stadt"]),
            ("Ceres Planet", "Ein Himmelskörper.", 19),
        ]
    )
    monkeypatch.setattr(wiki, "lookup", lookup)

    async def step(s, p):
        return await wiki.handle(rt, actor, msg, sess, s, s, p)

    assert (await step("research ceres", {})).ask
    assert (await step("ja", sess.pending)).ask
    p = sess.pending
    assert p["type"] == "public_choice" and lookup.await_count == 1 and not rt.web_active
    for index in ("0", "3", "11"):
        with pytest.raises(Rejected, match="research_unclear"):
            await step(index, p)
    with pytest.raises(Rejected, match="research_expired"):
        await step("1", {**p, "expires": 0})
    with pytest.raises(Rejected, match="research_private"):
        await step("1", {**p, "titles": ["mein konto"]})
    assert (await step("1", p)).ask
    assert sess.pending["term"] == "ceres planet" and lookup.await_count == 1
    rt.settings.update(research_enabled=False)
    with pytest.raises(Rejected, match="research_expired"):
        await step("ja", sess.pending)
    assert lookup.await_count == 1 and not rt.web_active


async def test_transport_failures_are_distinct_and_no_retry(monkeypatch):
    from unittest.mock import AsyncMock

    import aiohttp

    fn = AsyncMock()
    monkeypatch.setattr(wiki, "retrieve", fn)
    for problem, reason in (
        (aiohttp.ClientConnectorDNSError(None, OSError("fail")), "dns"),
        (aiohttp.ClientSSLError(None, OSError("fail")), "tls"),
        (TimeoutError(), "timeout"),
        (OSError(), "offline"),
        (ValueError(), "format"),
    ):
        fn.reset_mock()
        fn.side_effect = problem
        with pytest.raises(Rejected, match="research_" + reason):
            await wiki.lookup("wolken", "de")
        assert fn.await_count == 1
        assert fn.await_args.args[1] == "https://de.wikipedia.org/w/api.php"


@pytest.mark.parametrize(
    ("text", "concept"),
    [
        ("find the wikipedia article on galaxies", "galaxy"),
        ("schlag die entstehung von sternen auf wikipedia nach", "stern"),
        ("suche bei wikipedia nach der physik der kondensation", "kondensation"),
        ("koenntest du auf wikipedia nach wolken suchen", "wolke"),
        ("recherchiere wie kometen entstehen", "komet"),
        ("recherchiere die entstehung von meinem handy", None),
        ("suche eine adresse bei wikipedia nach", None),
        ("search wikipedia for stars and my home", None),
        ("schalte den stern ein", None),
        ("zeige mir eine wolke", None),
    ],
)
def test_complete_science_frame(text, concept):
    assert wiki.scientific_request(text) == concept


async def test_consent_after_inflection_and_cancellation(installed, monkeypatch):
    from unittest.mock import AsyncMock

    rt = installed[1].runtime_data
    rt.settings.update(research_enabled=True)
    ask = dialogue(installed)
    send = AsyncMock(return_value=("Planet", "Das ist ein Himmelskörper.", 84))
    monkeypatch.setattr(wiki, "lookup", send)
    for question in (
        "Finde bei Wikipedia etwas über Galaxien",
        "Recherchiere die Bildung von Wolken",
    ):
        assert "Wikipedia" in await ask(question)
        await ask("Nein")
        await ask("Ja")
    assert "planet" in (await ask("Schlag bei Wikipedia nach, wie Planeten entstehen")).lower()
    send.assert_not_awaited()
    assert "curid=84" in await ask("Ja")
    send.assert_awaited_once_with("planet", "de")
