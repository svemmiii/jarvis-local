"""Observe the model path on the same recorded, synthetic conversations as the local lab."""

import json

import probe_dialogs_23 as dialogs
import pytest
from aiohttp import web
from probe_families_16 import scripted
from probe_gemma_09 import endpoint
from test_v012 import serve


class Observer:
    """No answer key, scoring, real household or paid provider in this process."""

    def __init__(self, cfg, port):
        self.live = bool(cfg)
        self.port, self.model = cfg or (port, "fixture")
        self.posts = []

    async def health(self, _):
        return web.json_response({"status": "ok", "model": self.model, "is_idle_unloaded": False})

    async def completion(self, request):
        body = await request.json()
        # This server deliberately knows no correct answers. Never log the body.
        text = json.dumps(body, ensure_ascii=False).casefold()
        self.posts.append(
            {
                # Fixed, artificial markers, never actual personal data.
                "old_note_value": "birne" in text or "lavendel" in text,
                "old_phone_value": "quarz" in text or "basalt" in text,
                "tools": any(k in body for k in ("tools", "functions", "tool_choice")),
                "blocked": any(k in text for k in ("switch.hidden", "nachtlicht")),
            }
        )
        return web.json_response(scripted("route_only", body, False))

    def configure(self, rt):
        rt.settings.update(
            local_url=f"http://127.0.0.1:{self.port}/v1",
            local_model=self.model,
            local_token="",
            paid_model="",
            paid_token="",
            auto_model=True,
            research_enabled=False,
            warm_timeout=30,
            cold_timeout=45,
        )

    def annotate(self, row, trace):
        row.update(
            roles=trace.get("model_roles", []),
            http_status=trace.get("http_status"),
            mapping=trace.get("mapping"),
            result=trace.get("result"),
            fixture_posts=None if self.live else list(self.posts),
        )
        self.posts.clear()


@pytest.mark.parametrize("sequence", dialogs.only_inputs())
async def test_paths(loopback_install, unused_tcp_port, sequence):
    probe = Observer(endpoint(), unused_tcp_port)
    runner = None
    if not probe.live:
        app = web.Application()
        app.router.add_get("/health", probe.health)
        app.router.add_post("/v1/chat/completions", probe.completion)
        runner = await serve(probe.port, app)
    try:
        await dialogs.record_dialog(loopback_install, sequence, model_observer=probe)
    finally:
        if runner is not None:
            await runner.cleanup()
