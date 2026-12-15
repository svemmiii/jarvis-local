"""Check the real HA port through setup, startup and fixture teardown paths."""

import asyncio
import errno
import socket
from types import SimpleNamespace

import pytest
from lab_socket import reserve_http


def assert_exclusive(address):
    # Reproduce the competing worker before start_serving. It must not be
    # able to bind even when its socket allows address reuse.
    with socket.socket() as other:
        other.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        with pytest.raises(OSError) as exc:
            other.bind(address)
        assert exc.value.errno == errno.EADDRINUSE


async def test_bound_before_start(installed):
    hass, _, _ = installed
    address = ("127.0.0.1", hass.http.server_port)
    assert hass.config.api.port == address[1] > 0
    assert_exclusive(address)
    await hass.async_start()
    assert_exclusive(address)
    async with asyncio.timeout(5):
        _, writer = await asyncio.open_connection(*address)
        writer.close()
        await writer.wait_closed()


async def test_interrupted_setup_releases_socket_and_restores_loop():
    loop = asyncio.get_running_loop()
    previous = loop.create_server
    with pytest.raises(asyncio.CancelledError):
        with reserve_http(SimpleNamespace(loop=loop)) as config:
            address = (config["server_host"], config["server_port"])
            assert_exclusive(address)
            # Other local servers must still work during HA startup.
            other = await loop.create_server(asyncio.Protocol, host=address[0], port=0)
            try:
                assert other.sockets[0].getsockname()[1] != address[1]
            finally:
                other.close()
                await other.wait_closed()
            raise asyncio.CancelledError
    assert loop.create_server == previous
    with socket.socket() as probe:
        probe.bind(address)


async def test_no_silent_fallback_to_unreserved_port():
    loop = asyncio.get_running_loop()
    previous = loop.create_server
    with pytest.raises(RuntimeError, match="ownership"):
        with reserve_http(SimpleNamespace(loop=loop)):
            pass
    assert loop.create_server == previous
