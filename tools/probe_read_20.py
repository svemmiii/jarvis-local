"""Stand 20, R23-01/03. Only synthetic homes, local HTTP and read-only topics.

Run via check_read_20.py. Default HTTP fixture. OlliteRT is opt-in and
requires the same isolated loopback environment as the original Gemma probe.
"""

import json
from importlib.metadata import version
from time import monotonic

import pytest
from aiohttp import web
from probe_gemma_09 import endpoint
from test_v012 import serve
from test_v022_interpreter import selection
from test_v022_unit_dialog import session
from test_v023_dialog import lit

# Expected routes and meanings are fixed before any response is requested.
# Vary the actual HA state between question and answer.
CASES = (
    ("state", "Verrätst du mir, ob sie überhaupt leuchtet?", "on"),
    ("state", "Ich wüsste gern, ob sie jetzt Licht abgibt.", "off"),
    ("state", "Verrätst du mir, ob sie momentan eingeschaltet ist?", "off"),
    ("brightness", "Verrätst du mir mal, mit welcher Leuchtkraft sie strahlt?", "on"),
    ("brightness", "Ich wüsste gerne, wie hell sie leuchtet.", "on"),
    ("brightness", "Kannst du kurz nachgucken, welche Helligkeit sie hat?", "on"),
    ("kelvin", "Kannst du kurz nachgucken, mit wie viel Kelvin sie strahlt?", "on"),
    ("kelvin", "Verrätst du mir, welche Farbtemperatur sie momentan hat?", "on"),
    ("kelvin", "Ich wüsste gern, welche Lichtfarbe sie hat.", "rgb"),
    ("local_state", "Leuchtet die eigenlich noch?", "off"),
    ("local_brightness", "Wie hel ist sie grade?", "on"),
    ("local_kelvin", "Und die Farbtempratur?", "on"),
    ("local_pair", "Wie hell leuchtet sie und wie viel Kelvin hat sie?", "on"),
    ("local_pair", "Welche Helligkeit hat sie und wie warm leuchtet sie?", "rgb"),
    ("local_ask", "Wieviel Prozent hat sie denn noch?", "on"),
    ("local_cancel", "Ach lass mal", "on"),
)


def propose(kind):
    if kind.startswith("local_"):
        return dict(intent="clarify", operation="ask", negation_scope="none")
    data = dict(intent="read", operation="state", negation_scope="none", target_refs=["previous"])
    if kind != "state":
        data.update(operation="level", metric=kind)
    return data


@pytest.mark.parametrize("i", range(len(CASES)), ids=[f"L{i + 1:02d}" for i in range(len(CASES))])
async def test_read_only(loopback_install, unused_tcp_port, i):
    kind, line, display = CASES[i]
    rt, eid, calls, ask = await lit(loopback_install)
    cfg = endpoint()
    remote = not kind.startswith("local_")
    posts = []
    runner = None
    if cfg:
        port, model = cfg
    else:
        port, model = unused_tcp_port, "fixture"

        async def health(_):
            return web.json_response({"status": "ok", "model": "fixture", "is_idle_unloaded": False})

        async def respond(request):
            body = await request.json()
            posts.append((request.headers.get("X-Request-ID"), body))
            return web.json_response(selection(propose(kind)))

        app = web.Application()
        app.router.add_get("/health", health)
        app.router.add_post("/v1/chat/completions", respond)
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
    row = dict(
        id=f"L{i + 1:02d}",
        kind=kind,
        mode="ollitert_endpoint" if cfg else "http_fixture",
        ha=version("homeassistant"),
        passed=False,
        display=display,
    )
    try:
        prompt = await ask("Machste das Fensterlicht doch mal aus?")
        row["initial_calls"] = len(calls)
        row["initial_models"] = rt.provider.calls
        assert "Fensterlicht" in prompt and "an oder aus" in prompt
        assert not calls and not rt.provider.calls and not rt.paid.calls
        assert "direction_target" in session(loopback_install).refs
        attrs = dict(
            rt.hass.states.get(eid).attributes,
            brightness=102,
            color_temp_kelvin=3120,
            color_mode="rgb" if display == "rgb" else "color_temp",
        )
        rt.hass.states.async_set(eid, "off" if display == "off" else "on", attrs)
        start = monotonic()
        answer = await ask(line)
        row["ms"] = round((monotonic() - start) * 1000, 2)
        trace = rt.traces[-1][1]
        for key in (
            "model_state",
            "load_path",
            "model_roles",
            "model_calls",
            "model_queue_ms",
            "api_ms",
            "http_status",
            "prompt_tokens",
            "completion_tokens",
            "interpreter_valid",
            "interpreter_intent",
            "interpreter_operation",
            "interpreter_error",
            "resolved_intent",
            "semantic_status",
            "error",
        ):
            if key in trace:
                row[key] = trace[key]
        assert trace["model_calls"] == int(remote)
        if remote:
            assert trace.get("model_roles") == ["interpreter"] and trace.get("http_status") == 200
            assert trace.get("interpreter_valid") is True
            assert trace.get("interpreter_intent") == "read"
            assert trace.get("interpreter_operation") == propose(kind)["operation"]
            if runner:
                assert len(posts) == 1 and posts[0][0] == trace["request_id"]
                body = posts[0][1]
                assert "tools" not in body and body["max_tokens"] == 128
                assert json.loads(body["messages"][-1]["content"]) == {
                    "utterance": line,
                    "targets": {"previous": ["light"]},
                    "allowed": {"read": ["state", "level"], "clarify": ["ask"]},
                }
                assert not any(
                    token in str(body)
                    for token in (eid, "Fensterlicht", "Salon", "3860", "3120", loopback_install[2].id)
                )
        else:
            assert not posts and not trace.get("model_roles")
        ss = session(loopback_install)
        assert not ss.pending and "direction_target" not in ss.refs
        assert "3860" not in answer and "80 %" not in answer and not calls
        role = kind.removeprefix("local_")
        if role == "ask":
            assert "?" in answer and "Helligkeit" in answer and "40 %" not in answer
        elif role == "cancel":
            assert "nichts geschaltet" in answer and "40 %" not in answer
        else:
            assert "Fensterlicht" in answer and ss.ids[0][0] == eid, answer
            if role == "state":
                assert ("ausgeschaltet" if display == "off" else "eingeschaltet") in answer
            if role in {"brightness", "pair"}:
                assert "40 %" in answer, answer
            if role in {"kelvin", "pair"}:
                if display == "rgb":
                    assert "3120" not in answer and "verfügbar" in answer, answer
                else:
                    assert "3120 Kelvin" in answer, answer
        row["live_match"] = True
        await ask("Ja")
        assert not calls and not rt.planner.tasks and not rt.db.jobs and not rt.journal.data["receipts"]
        assert not rt.paid.calls and rt.provider.calls == int(remote)
        row["passed"] = True
    finally:
        row.update(services=len(calls), paid=rt.paid.calls, requests=rt.provider.calls)
        print("READDIALOG20", json.dumps(row, ensure_ascii=False), flush=True)
        if runner:
            await runner.cleanup()
