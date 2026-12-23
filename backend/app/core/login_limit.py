import ipaddress
from threading import Lock
from time import monotonic

"""Limit of failed logins per client, kept in memory: the backend is one process."""

MAX_ATTEMPTS = 5
WINDOW_SECONDS = 15 * 60

# Client -> (number of attempts, end of the window).
_attempts: dict[str, tuple[int, float]] = {}
_lock = Lock()


def client_key(forwarded_for: str | None, peer: str | None) -> str:
    """Identify a client from the address written by the nearest proxy.

    That is the last one of X-Forwarded-For: a client can forge the others, and
    all of them when no reverse proxy stands in front of the frontend.
    """
    address = (forwarded_for or "").rpartition(",")[2].strip() or peer or ""
    try:
        ip = ipaddress.ip_address(address)
    except ValueError:
        return address
    if ip.version == 4:
        return str(ip)
    if ip.ipv4_mapped:
        return str(ip.ipv4_mapped)
    # One client usually controls a whole /64.
    return str(ipaddress.ip_network((int(ip), 64), strict=False))


def register_attempt(client: str) -> int:
    """Count an attempt. Return the seconds to wait, or 0 when it is allowed.

    Called before the password is checked, so that simultaneous requests cannot
    exceed the limit.
    """
    now = monotonic()
    with _lock:
        for key in [k for k, (_, end) in _attempts.items() if end <= now]:
            del _attempts[key]
        count, end = _attempts.get(client, (0, now + WINDOW_SECONDS))
        if count >= MAX_ATTEMPTS:
            return int(end - now) + 1
        _attempts[client] = (count + 1, end)
        return 0


def clear_attempts(client: str) -> None:
    """Forget the failures of a client that has just logged in."""
    with _lock:
        _attempts.pop(client, None)


def reset() -> None:
    """Forget every client."""
    with _lock:
        _attempts.clear()
