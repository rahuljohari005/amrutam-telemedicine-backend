from __future__ import annotations

import json
import logging
import threading
from collections import Counter

_REQUEST_COUNTERS: Counter[tuple[str, str, int]] = Counter()
_REQUEST_DURATIONS_MS: list[float] = []
_LOCK = threading.Lock()
_LOGGER = logging.getLogger("app.observability")


def record_http_request(method: str, path: str, status_code: int, duration_ms: float, request_id: str, trace_id: str) -> None:
    with _LOCK:
        _REQUEST_COUNTERS[(method, path, status_code)] += 1
        _REQUEST_DURATIONS_MS.append(duration_ms)

    _LOGGER.info(
        json.dumps(
            {
                "event": "http_request",
                "request_id": request_id,
                "trace_id": trace_id,
                "method": method,
                "path": path,
                "status_code": status_code,
                "duration_ms": round(duration_ms, 2),
            },
            separators=(",", ":"),
        )
    )


def render_metrics() -> str:
    with _LOCK:
        request_lines = [
            f'http_requests_total{{method="{method}",path="{path}",status="{status}"}} {count}'
            for (method, path, status), count in sorted(_REQUEST_COUNTERS.items())
        ]
        duration_total = sum(_REQUEST_DURATIONS_MS)
        duration_count = len(_REQUEST_DURATIONS_MS)

    lines = ["# TYPE http_requests_total counter", *request_lines]
    lines.append("# TYPE http_request_duration_ms_summary gauge")
    lines.append(f"http_request_duration_ms_sum {duration_total:.2f}")
    lines.append(f"http_request_duration_ms_count {duration_count}")
    return "\n".join(lines) + "\n"
