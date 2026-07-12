import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

os.environ.setdefault("DATABASE_URL", "sqlite:///./telemedicine-test.db")
os.environ.setdefault("SECRET_KEY", "test-secret-key")
os.environ.setdefault("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
os.environ.setdefault("REFRESH_TOKEN_EXPIRE_DAYS", "7")
os.environ.setdefault("TESTING", "true")
os.environ.setdefault("LOGIN_RATE_LIMIT_MAX", "2")
os.environ.setdefault("LOGIN_RATE_LIMIT_WINDOW_SECONDS", "60")

from fastapi.testclient import TestClient

from app.core.database import Base, engine
from app.main import app


def setup_function() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_security_headers_are_present() -> None:
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["Referrer-Policy"] == "strict-origin-when-cross-origin"


def test_login_rate_limit_blocks_repeated_failures() -> None:
    client = TestClient(app)

    client.post(
        "/api/v1/auth/register",
        json={
            "email": "security@example.com",
            "password": "StrongPass123!",
            "full_name": "Security User",
            "role": "patient",
        },
    )

    first = client.post("/api/v1/auth/login", json={"email": "security@example.com", "password": "wrong"})
    second = client.post("/api/v1/auth/login", json={"email": "security@example.com", "password": "wrong"})
    third = client.post("/api/v1/auth/login", json={"email": "security@example.com", "password": "wrong"})

    assert first.status_code == 401
    assert second.status_code == 401
    assert third.status_code == 429
