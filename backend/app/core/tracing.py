from __future__ import annotations

import os
import uuid
from contextlib import nullcontext

try:
    from opentelemetry import trace
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
except Exception:  # noqa: BLE001
    trace = None
    TracerProvider = None
    BatchSpanProcessor = None
    ConsoleSpanExporter = None

_TRACER = None


def _ensure_tracer():
    global _TRACER
    if _TRACER is not None:
        return _TRACER

    if trace is None or TracerProvider is None:
        _TRACER = False
        return _TRACER

    provider = TracerProvider()
    if os.getenv("OTEL_EXPORT_CONSOLE", "false").lower() == "true" and ConsoleSpanExporter is not None:
        provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))
    trace.set_tracer_provider(provider)
    _TRACER = trace.get_tracer("telemedicine-backend")
    return _TRACER


def start_request_span(span_name: str):
    tracer = _ensure_tracer()
    if not tracer:
        return nullcontext(None)
    return tracer.start_as_current_span(span_name)


def current_trace_id() -> str:
    tracer = _ensure_tracer()
    if not tracer:
        return uuid.uuid4().hex

    span = trace.get_current_span()
    span_context = span.get_span_context()
    if span_context and span_context.trace_id:
        return format(span_context.trace_id, "032x")
    return uuid.uuid4().hex
