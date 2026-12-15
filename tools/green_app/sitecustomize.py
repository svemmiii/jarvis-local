"""Restrict the Python test processes to local fixtures. Never installed into host HA."""

import ipaddress
import socket
import sys


def local(name):
    if isinstance(name, bytes):
        name = name.decode("ascii", "replace")
    if name in (None, "localhost", "localhost.", "ip6-localhost"):
        return True
    try:
        addr = ipaddress.ip_address(name)
        return (getattr(addr, "ipv4_mapped", None) or addr).is_loopback
    except ValueError:
        return False


def only_loopback(event, args):
    if event == "socket.connect" or event in {"socket.sendto", "socket.sendmsg", "socket.bind"}:
        sock = args[0]
        address = args[-1]
        if sock.family not in {socket.AF_INET, socket.AF_INET6} or address is None:
            return
        if not isinstance(address, tuple) or not local(address[0]):
            raise PermissionError("FRIDAY lab only permits loopback sockets")
    elif event in {"socket.getaddrinfo", "socket.gethostbyname", "socket.gethostbyaddr"}:
        if not local(args[0]):
            raise PermissionError("External lookups are disabled in the FRIDAY lab")


sys.addaudithook(only_loopback)
sys.friday_lab_loopback = True
