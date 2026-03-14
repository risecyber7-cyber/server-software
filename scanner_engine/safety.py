import ipaddress
import socket
from urllib.parse import urlparse


def ensure_safe_target(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("Only http/https targets are allowed")
    hostname = parsed.hostname
    if not hostname:
        raise ValueError("Target URL missing hostname")

    infos = socket.getaddrinfo(hostname, None)
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if (
            ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_multicast
            or ip.is_unspecified
            or ip.is_reserved
        ):
            raise ValueError("Unsafe target resolved to private/internal address")
