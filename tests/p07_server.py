"""Loopback-only model fixture shared by both server placements in the extended P07 run."""

import asyncio
import json
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from time import process_time

from aiohttp import test_utils, web

ANSWER = "Die Antwort des Prüfservers."


def application():
    app = web.Application()
    payloads = []

    async def slow_model(request):
        payloads.append(await request.json())
        await asyncio.sleep(0.075)
        text = json.dumps({"intent": "answer", "text": ANSWER})
        return web.json_response({"choices": [{"message": {"content": text}}]})

    async def drain(request):
        result = web.json_response({"bodies": payloads, "cpu": process_time()})
        payloads.clear()
        return result

    app.router.add_post("/v1/chat/completions", slow_model)
    app.router.add_get("/observations", drain)
    return app


async def serve():
    async with test_utils.TestServer(application(), host="127.0.0.1") as server:
        print(server.make_url("/"), flush=True)
        await asyncio.Event().wait()


@asynccontextmanager
async def model_server(split):
    if not split:
        async with test_utils.TestServer(application(), host="127.0.0.1") as server:
            yield str(server.make_url("/"))
        return
    child = await asyncio.create_subprocess_exec(
        sys.executable, str(Path(__file__).resolve()), stdout=asyncio.subprocess.PIPE
    )
    try:
        url = (await asyncio.wait_for(child.stdout.readline(), 15)).decode().strip()
        assert url.startswith("http://127.0.0.1:")
        yield url
    finally:
        if child.returncode is None:
            child.terminate()
        try:
            await asyncio.wait_for(child.wait(), 4)
        except TimeoutError:
            child.kill()
            await child.wait()


if __name__ == "__main__":
    asyncio.run(serve())
