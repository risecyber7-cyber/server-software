import ipaddress
import socket
from urllib.parse import urlparse


def normalize_domain(domain: str) -> str:
    cleaned = domain.strip().lower()
    parsed = urlparse(cleaned if "://" in cleaned else f"https://{cleaned}")
    hostname = parsed.hostname
    if not hostname:
        raise ValueError("Invalid domain")
    return hostname


def is_safe_host(hostname: str) -> bool:
    try:
        infos = socket.getaddrinfo(hostname, None)
    except socket.gaierror:
        return False

    for info in infos:
        ip = info[4][0]
        addr = ipaddress.ip_address(ip)
        if (
            addr.is_private
            or addr.is_loopback
            or addr.is_link_local
            or addr.is_multicast
            or addr.is_unspecified
            or addr.is_reserved
        ):
            return False
    return True
