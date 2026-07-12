from __future__ import annotations

import os
import threading
import time

from starlette.requests import Request
from starlette.responses import Response

_FAILED_LOGIN_ATTEMPTS: dict[str, list[float]] = {}
_LOCK = threading.Lock()


def _clean_attempts(attempts: list[float], window_seconds: int, now: float) -> list[float]:
    return [timestamp for timestamp in attempts if now - timestamp <= window_seconds]


def enforce_login_rate_limit(request: Request) -> Response | None:
    if request.url.path != "/api/v1/auth/login" or request.method != "POST":
        return None

    max_attempts = int(os.getenv("LOGIN_RATE_LIMIT_MAX", "5"))
    window_seconds = int(os.getenv("LOGIN_RATE_LIMIT_WINDOW_SECONDS", "60"))
    client_ip = request.client.host if request.client else "unknown"
    now = time.monotonic()

    with _LOCK:
        attempts = _FAILED_LOGIN_ATTEMPTS.get(client_ip, [])
        attempts = _clean_attempts(attempts, window_seconds, now)
        _FAILED_LOGIN_ATTEMPTS[client_ip] = attempts
        if len(attempts) >= max_attempts:
            return Response(content='{"detail":"Too many login attempts"}', status_code=429, media_type="application/json")

    return None


def record_login_failure(request: Request, response: Response) -> None:
    if request.url.path != "/api/v1/auth/login" or request.method != "POST" or response.status_code != 401:
        return

    window_seconds = int(os.getenv("LOGIN_RATE_LIMIT_WINDOW_SECONDS", "60"))
    client_ip = request.client.host if request.client else "unknown"
    now = time.monotonic()

    with _LOCK:
        attempts = _FAILED_LOGIN_ATTEMPTS.get(client_ip, [])
        attempts = _clean_attempts(attempts, window_seconds, now)
        attempts.append(now)
        _FAILED_LOGIN_ATTEMPTS[client_ip] = attempts


def _build_csp(request_path: str) -> str:
    strict_csp = (
        "default-src 'self'; "
        "base-uri 'self'; "
        "frame-ancestors 'none'; "
        "object-src 'none'; "
        "img-src 'self'; "
        "script-src 'self'; "
        "style-src 'self'; "
        "font-src 'self'; "
        "connect-src 'self'"
    )

    if request_path.startswith("/docs") or request_path.startswith("/redoc"):
        # FastAPI docs pages rely on jsdelivr CDN assets and inline bootstrap snippets.
        return (
            "default-src 'self'; "
            "base-uri 'self'; "
            "frame-ancestors 'none'; "
            "object-src 'none'; "
            "img-src 'self' data: https://fastapi.tiangolo.com; "
            "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
            "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
            "font-src 'self' https://cdn.jsdelivr.net; "
            "connect-src 'self'"
        )

    return strict_csp


def add_security_headers(response: Response, request_path: str) -> None:
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
    response.headers["Content-Security-Policy"] = _build_csp(request_path)
    response.headers["Cache-Control"] = "no-store"
