"""Pass an exclusive local socket to the real Home Assistant test server."""

import socket
from contextlib import contextmanager
from unittest.mock import patch


@contextmanager
def reserve_http(hass):
    """Keep the loopback address occupied from selection through HA startup.

    Both pinned HA versions require a nonzero configuration port. They bind
    before starting to serve. Only change the socket argument of that one
    create_server call. aiohttp, the HA protocol and authentication are real.
    """
    loop = hass.loop
    create = loop.create_server
    address = "127.0.0.1"
    reserved = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    handed_off = False
    try:
        reserved.bind((address, 0))
        number = reserved.getsockname()[1]

        async def create_server(protocol_factory, host=None, port=None, **options):
            nonlocal handed_off
            server = getattr(protocol_factory, "__self__", None)
            if (
                number != port
                or host not in ([address], (address,), address)
                or getattr(server, "hass", None) is not hass
            ):
                return await create(protocol_factory, host, port, **options)
            if handed_off or "sock" in options:
                raise RuntimeError("Unexpected second binding of the test HTTP server")
            listener = await create(protocol_factory, sock=reserved, **options)
            handed_off = True
            return listener

        with patch.object(loop, "create_server", create_server):
            yield {"server_host": address, "server_port": number}
        if not handed_off or hass.http.server_port != number:
            raise RuntimeError("Home Assistant did not take ownership of the reserved port")
    finally:
        if not handed_off:
            reserved.close()
