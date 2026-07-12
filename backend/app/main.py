from fastapi import FastAPI
from fastapi import Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
import time
import uuid

from app.api.routes.appointments import router as appointments_router
from app.api.routes.admin_analytics import router as admin_analytics_router
from app.api.routes.audit_logs import router as audit_logs_router
from app.api.routes.auth import router as auth_router
from app.api.routes.availability import router as availability_router
from app.api.routes.consultations import router as consultations_router
from app.api.routes.interactions import router as interactions_router
from app.api.routes.notifications import router as notifications_router
from app.api.routes.payments import router as payments_router
from app.api.routes.prescriptions import router as prescriptions_router
from app.core.cache import clear_cache
from app.core.config import get_settings
from app.core.database import init_db
from app.core.observability import record_http_request, render_metrics
from app.core.security.middleware import add_security_headers, enforce_login_rate_limit, record_login_failure
from app.core.tracing import current_trace_id, start_request_span

settings = get_settings()
_cors_origin_list = settings.cors_origins.split(",") if settings.cors_origins != "*" else ["*"]
_cors_allow_credentials = "*" not in _cors_origin_list

openapi_tags = [
    {"name": "auth", "description": "Authentication and token management."},
    {"name": "availability", "description": "Doctor availability slot management."},
    {"name": "appointments", "description": "Appointment booking and retrieval."},
    {"name": "consultations", "description": "Consultation lifecycle operations."},
    {"name": "prescriptions", "description": "Prescription creation and lookup."},
    {"name": "payments", "description": "Payment recording and listing."},
    {"name": "notifications", "description": "User notification inbox."},
    {"name": "audit-logs", "description": "Administrative audit log access."},
    {"name": "admin-analytics", "description": "Administrative usage analytics."},
    {"name": "interactions", "description": "Interaction logging flow."},
    {"name": "platform", "description": "Platform health and observability endpoints."},
]

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description=(
        "Production-grade backend for Amrutam's Telemedicine Platform supporting authentication, doctor "
        "availability, appointment booking, consultations, prescriptions, payments, audit logs, notifications, "
        "analytics, observability, and security."
    ),
    openapi_tags=openapi_tags,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origin_list,
    allow_credentials=_cors_allow_credentials,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api/v1")
app.include_router(availability_router, prefix="/api/v1")
app.include_router(appointments_router, prefix="/api/v1")
app.include_router(admin_analytics_router, prefix="/api/v1")
app.include_router(consultations_router, prefix="/api/v1")
app.include_router(notifications_router, prefix="/api/v1")
app.include_router(payments_router, prefix="/api/v1")
app.include_router(prescriptions_router, prefix="/api/v1")
app.include_router(audit_logs_router, prefix="/api/v1")
app.include_router(interactions_router, prefix="/api/v1")


@app.middleware("http")
async def security_middleware(request: Request, call_next) -> Response:
    request_id = uuid.uuid4().hex
    start_time = time.perf_counter()
    with start_request_span(f"{request.method} {request.url.path}") as span:
        trace_id = current_trace_id()
        if span is not None:
            span.set_attribute("http.method", request.method)
            span.set_attribute("http.route", request.url.path)

        rate_limit_response = enforce_login_rate_limit(request)
        if rate_limit_response is not None:
            rate_limit_response.headers["X-Request-Id"] = request_id
            rate_limit_response.headers["X-Trace-Id"] = trace_id
            add_security_headers(rate_limit_response, request.url.path)
            record_http_request(
                request.method,
                request.url.path,
                rate_limit_response.status_code,
                (time.perf_counter() - start_time) * 1000,
                request_id,
                trace_id,
            )
            if span is not None:
                span.set_attribute("http.status_code", rate_limit_response.status_code)
            return rate_limit_response

        response = await call_next(request)
        response.headers["X-Request-Id"] = request_id
        response.headers["X-Trace-Id"] = trace_id
        record_login_failure(request, response)
        add_security_headers(response, request.url.path)
        record_http_request(
            request.method,
            request.url.path,
            response.status_code,
            (time.perf_counter() - start_time) * 1000,
            request_id,
            trace_id,
        )
        if span is not None:
            span.set_attribute("http.status_code", response.status_code)
        return response


@app.on_event("startup")
def startup_event() -> None:
    clear_cache()
    init_db()


@app.get(
    "/health",
    status_code=200,
    summary="Health check",
    description="Liveness probe endpoint for service health.",
    tags=["platform"],
    responses={200: {"description": "Service is healthy"}},
)
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get(
    "/readyz",
    status_code=200,
    summary="Readiness check",
    description="Readiness probe endpoint indicating service readiness.",
    tags=["platform"],
    responses={200: {"description": "Service is ready"}},
)
def readiness() -> dict[str, str]:
    return {"status": "ready"}


@app.get(
    "/metrics",
    status_code=200,
    summary="Metrics endpoint",
    description="Prometheus-compatible metrics endpoint.",
    tags=["platform"],
    responses={200: {"description": "Metrics returned"}},
)
def metrics() -> Response:
    return Response(content=render_metrics(), media_type="text/plain; version=0.0.4")
