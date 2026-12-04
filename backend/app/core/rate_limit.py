"""
Configurable sliding-window authentication rate limiter and trusted-proxy IP resolver (P0-07).

Design & Limitations:
  - In-memory per-process limiter with bounded key capacity (LRU/oldest eviction)
    and automatic expiration cleanup. Suitable for single-worker dev/MVP runs;
    multi-worker production deployments must pair with Nginx ``limit_req_zone``
    or a shared store (tracked for FIN-06).
  - Proxy headers (``X-Forwarded-For``, ``X-Real-IP``) are honored ONLY when the
    immediate TCP peer (``request.client.host``) matches ``TRUSTED_PROXIES``.
"""

from __future__ import annotations

import hashlib
import ipaddress
import math
import os
import threading
import time
from collections import deque
from dataclasses import dataclass
from typing import Callable

from fastapi import Request

from .api_errors import AUTH_RATE_LIMITED, CodedHTTPException


def _read_positive_int(env_var: str, default: int) -> int:
    raw = os.getenv(env_var, "").strip()
    if not raw:
        return default
    try:
        val = int(raw)
        return val if val > 0 else default
    except ValueError:
        return default


def get_trusted_proxies() -> list[str]:
    """Read comma-separated trusted proxy IPs, CIDRs, or literal test host tokens."""
    raw = os.getenv("TRUSTED_PROXIES", "127.0.0.1,::1")
    return [item.strip() for item in raw.split(",") if item.strip()]


def _parse_ip(value: str) -> ipaddress.IPv4Address | ipaddress.IPv6Address | None:
    try:
        return ipaddress.ip_address(value.strip())
    except ValueError:
        return None


def _is_trusted_proxy_host(host: str, trusted_entries: list[str]) -> bool:
    if not host or not trusted_entries:
        return False
    ip_obj = _parse_ip(host)
    for entry in trusted_entries:
        if entry == host:
            return True
        if ip_obj is None:
            continue
        try:
            if "/" in entry:
                if ip_obj in ipaddress.ip_network(entry, strict=False):
                    return True
            else:
                if ip_obj == ipaddress.ip_address(entry):
                    return True
        except ValueError:
            continue
    return False


_INTERNAL_PROXY_NETWORKS = (
    ipaddress.ip_network("10.0.0.0/8"),
    ipaddress.ip_network("172.16.0.0/12"),
    ipaddress.ip_network("192.168.0.0/16"),
    ipaddress.ip_network("127.0.0.0/8"),
    ipaddress.ip_network("169.254.0.0/16"),
    ipaddress.ip_network("0.0.0.0/8"),
    ipaddress.ip_network("::1/128"),
    ipaddress.ip_network("fc00::/7"),
    ipaddress.ip_network("fe80::/10"),
)


def _is_non_public_ip(ip_obj: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    """Identify loopback, link-local, and RFC-1918/ULA proxy-internal hops (excluding RFC 5737 test nets)."""
    return any(ip_obj in net for net in _INTERNAL_PROXY_NETWORKS if ip_obj.version == net.version)


def extract_client_ip(request: Request) -> str:
    """
    Extract client IP safely.

    Untrusted peers cannot spoof ``X-Forwarded-For`` or ``X-Real-IP``.
    When ``request.client.host`` belongs to ``TRUSTED_PROXIES``, inspect
    ``X-Forwarded-For`` right-to-left (Nginx ``$proxy_add_x_forwarded_for``)
    skipping trusted/internal proxy hops to locate the client IP.
    """
    peer_host = request.client.host.strip() if request.client and request.client.host else "unknown"
    trusted = get_trusted_proxies()

    if not _is_trusted_proxy_host(peer_host, trusted):
        return peer_host[:45]

    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        parts = [p.strip() for p in forwarded.split(",") if p.strip()]
        first_valid_ip: str | None = None
        for candidate in reversed(parts):
            ip_obj = _parse_ip(candidate)
            if ip_obj is None:
                continue
            if first_valid_ip is None:
                first_valid_ip = candidate[:45]
            if _is_trusted_proxy_host(candidate, trusted) or _is_non_public_ip(ip_obj):
                continue
            return candidate[:45]
        if first_valid_ip is not None:
            return first_valid_ip

    real_ip = request.headers.get("X-Real-IP")
    if real_ip:
        candidate = real_ip.strip()
        if _parse_ip(candidate) is not None:
            return candidate[:45]

    return peer_host[:45]


def hash_rate_limit_identifier(value: str) -> str:
    """Hash PII/account keys before indexing in memory so raw emails never persist in buckets."""
    normalized = value.strip().lower().encode("utf-8")
    return hashlib.sha256(normalized).hexdigest()[:24]


@dataclass(frozen=True)
class RateLimitRule:
    bucket: str
    limit: int
    window_seconds: int


class SlidingWindowRateLimiter:
    """Thread-safe bounded sliding-window rate limiter with expiration pruning."""

    def __init__(
        self,
        *,
        max_keys: int = 10_000,
        clock: Callable[[], float] | None = None,
    ) -> None:
        self.max_keys = max(1, max_keys)
        self._clock = clock or time.monotonic
        self._lock = threading.Lock()
        self._entries: dict[tuple[str, str], tuple[deque[float], int]] = {}

    def reset(self) -> None:
        with self._lock:
            self._entries.clear()

    def active_key_count(self) -> int:
        with self._lock:
            return len(self._entries)

    def cleanup_expired(self, now: float | None = None) -> int:
        """Purge expired sliding-window buckets and return the count removed."""
        current = self._clock() if now is None else now
        removed = 0
        with self._lock:
            removed = self._prune_locked(current)
        return removed

    def _prune_locked(self, now: float) -> int:
        stale_keys: list[tuple[str, str]] = []
        for composite_key, (timestamps, window_seconds) in self._entries.items():
            cutoff = now - window_seconds
            while timestamps and timestamps[0] <= cutoff:
                timestamps.popleft()
            if not timestamps:
                stale_keys.append(composite_key)
        for composite_key in stale_keys:
            del self._entries[composite_key]
        return len(stale_keys)

    def _evict_if_full_locked(self, incoming_key: tuple[str, str]) -> None:
        if incoming_key in self._entries or len(self._entries) < self.max_keys:
            return
        # Evict the entry whose latest timestamp is oldest
        while len(self._entries) >= self.max_keys:
            oldest_key = min(
                self._entries.keys(),
                key=lambda k: self._entries[k][0][-1] if self._entries[k][0] else -1.0,
            )
            del self._entries[oldest_key]

    def check_and_record(
        self,
        bucket: str,
        key: str,
        limit: int,
        window_seconds: int,
    ) -> tuple[bool, int]:
        """
        Check whether ``(bucket, key)`` stays within ``limit`` requests in ``window_seconds``.
        Returns ``(allowed, retry_after_seconds)``.
        """
        if limit <= 0 or window_seconds <= 0:
            return True, 0

        now = self._clock()
        composite_key = (bucket, key)
        with self._lock:
            self._prune_locked(now)
            existing = self._entries.get(composite_key)
            if existing is None:
                self._evict_if_full_locked(composite_key)
                timestamps: deque[float] = deque()
                self._entries[composite_key] = (timestamps, window_seconds)
            else:
                timestamps, _ = existing
                self._entries[composite_key] = (timestamps, window_seconds)

            cutoff = now - window_seconds
            while timestamps and timestamps[0] <= cutoff:
                timestamps.popleft()

            if len(timestamps) >= limit:
                retry_after = max(1, math.ceil(window_seconds - (now - timestamps[0])))
                return False, retry_after

            timestamps.append(now)
            return True, 0


auth_rate_limiter = SlidingWindowRateLimiter()


def get_auth_rate_limit_rules() -> dict[str, RateLimitRule]:
    """Return active auth rate-limit rules, reading configurable env overrides."""
    return {
        "login_ip": RateLimitRule(
            "login_ip",
            _read_positive_int("RATE_LIMIT_LOGIN_MAX", 10),
            _read_positive_int("RATE_LIMIT_LOGIN_WINDOW", 60),
        ),
        "register_ip": RateLimitRule(
            "register_ip",
            _read_positive_int("RATE_LIMIT_REGISTER_MAX", 5),
            _read_positive_int("RATE_LIMIT_REGISTER_WINDOW", 600),
        ),
        "forgot_password_ip": RateLimitRule(
            "forgot_password_ip",
            _read_positive_int("RATE_LIMIT_FORGOT_IP_MAX", 5),
            _read_positive_int("RATE_LIMIT_FORGOT_IP_WINDOW", 600),
        ),
        "forgot_password_account": RateLimitRule(
            "forgot_password_account",
            _read_positive_int("RATE_LIMIT_FORGOT_ACCOUNT_MAX", 3),
            _read_positive_int("RATE_LIMIT_FORGOT_ACCOUNT_WINDOW", 900),
        ),
        "reset_password_ip": RateLimitRule(
            "reset_password_ip",
            _read_positive_int("RATE_LIMIT_RESET_MAX", 5),
            _read_positive_int("RATE_LIMIT_RESET_WINDOW", 600),
        ),
        "change_password_request_user": RateLimitRule(
            "change_password_request_user",
            _read_positive_int("RATE_LIMIT_CHANGE_PWD_REQ_MAX", 5),
            _read_positive_int("RATE_LIMIT_CHANGE_PWD_REQ_WINDOW", 600),
        ),
        "change_password_confirm_ip": RateLimitRule(
            "change_password_confirm_ip",
            _read_positive_int("RATE_LIMIT_CHANGE_PWD_CONFIRM_MAX", 10),
            _read_positive_int("RATE_LIMIT_CHANGE_PWD_CONFIRM_WINDOW", 600),
        ),
    }


def enforce_rate_limit(
    rule_name: str,
    key: str,
    limiter: SlidingWindowRateLimiter | None = None,
) -> None:
    """Enforce a named auth rate-limit rule and raise HTTP 429 + Retry-After when exceeded."""
    active_limiter = limiter or auth_rate_limiter
    rule = get_auth_rate_limit_rules()[rule_name]
    allowed, retry_after = active_limiter.check_and_record(
        bucket=rule.bucket,
        key=key,
        limit=rule.limit,
        window_seconds=rule.window_seconds,
    )
    if not allowed:
        raise CodedHTTPException(
            status_code=429,
            detail="Too many authentication requests. Please try again later.",
            code=AUTH_RATE_LIMITED,
            headers={"Retry-After": str(retry_after)},
        )
