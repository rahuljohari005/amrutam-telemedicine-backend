from __future__ import annotations

import json
import os
import threading
import time
from typing import Any

try:
    import redis
except Exception:  # noqa: BLE001
    redis = None

_CACHE: dict[str, tuple[float, Any]] = {}
_LOCK = threading.Lock()

_REDIS_URL = os.getenv("REDIS_URL")
_REDIS_CLIENT = None
if redis is not None and _REDIS_URL:
    try:
        _REDIS_CLIENT = redis.Redis.from_url(_REDIS_URL, decode_responses=True)
        _REDIS_CLIENT.ping()
    except Exception:  # noqa: BLE001
        _REDIS_CLIENT = None


def cache_ttl_seconds() -> int:
    return int(os.getenv("CACHE_TTL_SECONDS", "30"))


def clear_cache() -> None:
    if _REDIS_CLIENT is not None:
        for key in _REDIS_CLIENT.scan_iter("cache:*"):
            _REDIS_CLIENT.delete(key)
        return

    with _LOCK:
        _CACHE.clear()


def get_cached_value(key: str) -> Any | None:
    if _REDIS_CLIENT is not None:
        value = _REDIS_CLIENT.get(f"cache:{key}")
        if value is None:
            return None
        return json.loads(value)

    now = time.monotonic()
    with _LOCK:
        entry = _CACHE.get(key)
        if not entry:
            return None
        expires_at, value = entry
        if expires_at <= now:
            _CACHE.pop(key, None)
            return None
        return value


def set_cached_value(key: str, value: Any) -> None:
    if _REDIS_CLIENT is not None:
        _REDIS_CLIENT.setex(f"cache:{key}", cache_ttl_seconds(), json.dumps(value))
        return

    expires_at = time.monotonic() + cache_ttl_seconds()
    with _LOCK:
        _CACHE[key] = (expires_at, value)


def invalidate_cache_prefix(prefix: str) -> None:
    if _REDIS_CLIENT is not None:
        for key in _REDIS_CLIENT.scan_iter(f"cache:{prefix}*"):
            _REDIS_CLIENT.delete(key)
        return

    with _LOCK:
        for key in list(_CACHE):
            if key.startswith(prefix):
                _CACHE.pop(key, None)
