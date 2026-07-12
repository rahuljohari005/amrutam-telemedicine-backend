import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

os.environ.setdefault("DATABASE_URL", "sqlite:///./telemedicine-test.db")
os.environ.setdefault("SECRET_KEY", "test-secret-key")
os.environ.setdefault("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
os.environ.setdefault("REFRESH_TOKEN_EXPIRE_DAYS", "7")
os.environ.setdefault("TESTING", "true")

from fastapi.testclient import TestClient

from app.core.database import Base, engine
from app.main import app


def setup_function() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_health_endpoint_emits_trace_headers_and_metrics() -> None:
    client = TestClient(app)

    health_response = client.get("/health")
    metrics_response = client.get("/metrics")

    assert health_response.status_code == 200
    assert health_response.headers["X-Request-Id"]
    assert health_response.headers["X-Trace-Id"]
    assert metrics_response.status_code == 200
    assert "http_requests_total" in metrics_response.text


def test_health_request_is_logged_as_json(caplog) -> None:
    client = TestClient(app)

    with caplog.at_level("INFO", logger="app.observability"):
        client.get("/health")

    assert any('"event":"http_request"' in record.message for record in caplog.records)
