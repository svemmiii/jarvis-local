"""Room-scoped German reads, loopback-only model evaluation on synthetic HA data."""

import json
from importlib.metadata import version
from time import monotonic

import pytest
from aiohttp import web
from probe_gemma_09 import endpoint
from test_v012 import serve
from test_v022_interpreter import selection
from test_v022_unit_dialog import session
from test_v023_group_context import ANY, COUNT, LIST, document, home

# Each case has an independent expected speech fragment, an excluded name and
# an expected interpretation. No LLM-generated success criteria.
CASES = (
    (LIST, "list", "light", "on", "Violett", "Nebel"),
    (COUNT, "count", "light", "on", "eingeschaltet", "Nebel"),
    (ANY, "any", "light", "on", "eingeschaltet", "Rosenrot"),
    ("Sag mir kurz welche Lichter im Studio jetzt aus sind", "list", "light", "off", "Mond", "Nebel"),
    (
        "Ich wüsste gern wie viele Fenster im Büro gerade offen sind",
        "count",
        "window",
        "open",
        "offen",
        "Fenster rechts",
    ),
    (
        "Kannst du herausfinden ob im Studio noch Lüfter laufen",
        "any",
        "fan",
        "on",
        "eingeschaltet",
        "Brise",
    ),
    (
        "Im Büro wüsste ich gerne welche Fenster geschlossen sind",
        "list",
        "window",
        "closed",
        "Fenster links",
        "Fenster rechts",
    ),
    (
        "Kannst du mir mal sagen welche Fenster im Büro offen stehen",
        "list",
        "window",
        "open",
        "Fenster rechts",
        "Fenster links",
    ),
    ("Welche Lampen sind im Studio an?", "local", "light", "on", "Nebel", "Mond"),
    ("Wie viele Fenster im Büro sind offen?", "local", "window", "open", "offen", "Fenster rechts"),
    ("Kannst du das Fensterlicht amachen?", "local", "light", "on", "nichts geschaltet", "Violett"),
    ("Machste das Violett doch mal aus?", "local", "light", "on", "nichts geschaltet", "Nebel"),
)


@pytest.mark.parametrize("index", range(len(CASES)), ids=[f"A{i + 1:02d}" for i in range(len(CASES))])
async def test_area(loopback_install, unused_tcp_port, index):
    from test_household import create

    line, op, kind, state, expected, hidden = CASES[index]
    cfg = endpoint()
    rt, key, calls, ask = await home(loopback_install)
    create(rt.hass, "light", "extra", "Fensterlicht", "Labor", value="on")
    await rt.catalog.rebuild()
    runner = None
    posts = []
    if cfg:
        port, model = cfg
    else:
        port, model = unused_tcp_port, "fixture"

        async def health(_):
            return web.json_response({"status": "ok", "model": model, "is_idle_unloaded": False})

        async def reply(request):
            body = await request.json()
            posts.append(body)
            return web.json_response(selection(document(op, kind, state)))

        app = web.Application()
        app.router.add_get("/health", health)
        app.router.add_post("/v1/chat/completions", reply)
        runner = await serve(port, app)
    rt.settings.update(
        local_url=f"http://127.0.0.1:{port}/v1",
        local_model=model,
        local_token="",
        paid_model="",
        paid_token="",
        diagnostic_trace=True,
        auto_model=True,
        warm_timeout=30,
        cold_timeout=45,
    )
    row = {
        "id": f"A{index + 1:02d}",
        "ha": version("homeassistant"),
        "mode": "ollitert_endpoint" if cfg else "http_fixture",
        "expected": op,
        "passed": False,
    }
    start = monotonic()
    try:
        answer = await ask(line)
        trace = rt.traces[-1][1]
        for field in (
            "http_status",
            "model_calls",
            "model_roles",
            "interpreter_valid",
            "interpreter_intent",
            "interpreter_operation",
            "interpreter_error",
            "api_ms",
            "model_queue_ms",
            "model_state",
            "semantic_status",
        ):
            if field in trace:
                row[field] = trace[field]
        assert not calls and not rt.planner.tasks and not rt.db.jobs and not rt.paid.calls
        assert not session(loopback_install).pending
        assert expected in answer and hidden not in answer, answer
        if op == "local":
            assert trace["model_calls"] == 0 and not posts
        else:
            assert trace["model_calls"] == 1 and trace["model_roles"] == ["interpreter"]
            assert trace["interpreter_valid"] and trace["interpreter_intent"] == "aggregate"
            assert trace["interpreter_operation"] == op and trace["http_status"] == 200
            if runner:
                assert len(posts) == 1 and "tools" not in posts[0] and posts[0]["max_tokens"] == 128
                data = json.loads(posts[0]["messages"][-1]["content"])
                assert set(data) == {"utterance", "allowed"} and set(data["allowed"]) == {
                    "aggregate",
                    "clarify",
                }
                assert "raum" in data["utterance"] and not any(
                    w in str(posts).lower()
                    for w in ("wohnzimmer", "studio", "buero", "kueche", key, "violett", "nebel")
                )
        row["passed"] = True
    finally:
        row["ms"] = round(1000 * (monotonic() - start), 1)
        print("GROUP12CASE", json.dumps(row, ensure_ascii=False))
        if runner:
            await runner.cleanup()
