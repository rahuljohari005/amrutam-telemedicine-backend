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


def test_appointment_listing_uses_cache_and_invalidates_on_write() -> None:
    client = TestClient(app)

    client.post(
        "/api/v1/auth/register",
        json={
            "email": "doctor-cache@example.com",
            "password": "StrongPass123!",
            "full_name": "Dr. Cache",
            "role": "doctor",
        },
    )
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "patient-cache@example.com",
            "password": "StrongPass123!",
            "full_name": "Pat Cache",
            "role": "patient",
        },
    )

    doctor_login = client.post(
        "/api/v1/auth/login",
        json={"email": "doctor-cache@example.com", "password": "StrongPass123!"},
    )
    doctor_token = doctor_login.json()["access_token"]
    doctor_id = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {doctor_token}"}).json()["id"]

    slot_one = client.post(
        "/api/v1/availability/slots",
        json={
            "doctor_id": doctor_id,
            "start_time": "2045-01-01T09:00:00",
            "end_time": "2045-01-01T09:30:00",
            "slot_type": "video",
        },
        headers={"Authorization": f"Bearer {doctor_token}"},
    )
    slot_two = client.post(
        "/api/v1/availability/slots",
        json={
            "doctor_id": doctor_id,
            "start_time": "2045-01-01T10:00:00",
            "end_time": "2045-01-01T10:30:00",
            "slot_type": "video",
        },
        headers={"Authorization": f"Bearer {doctor_token}"},
    )

    patient_login = client.post(
        "/api/v1/auth/login",
        json={"email": "patient-cache@example.com", "password": "StrongPass123!"},
    )
    patient_token = patient_login.json()["access_token"]

    first_appointment = client.post(
        "/api/v1/appointments/",
        json={
            "doctor_id": doctor_id,
            "slot_id": slot_one.json()["id"],
            "notes": "Cache visit",
            "idempotency_key": "cache-key-1",
        },
        headers={"Authorization": f"Bearer {patient_token}"},
    )
    assert first_appointment.status_code == 201

    first_list = client.get(
        "/api/v1/appointments/",
        headers={"Authorization": f"Bearer {patient_token}"},
    )
    second_list = client.get(
        "/api/v1/appointments/",
        headers={"Authorization": f"Bearer {patient_token}"},
    )
    assert first_list.headers["X-Cache"] == "MISS"
    assert second_list.headers["X-Cache"] == "HIT"
    assert len(second_list.json()) == 1

    second_appointment = client.post(
        "/api/v1/appointments/",
        json={
            "doctor_id": doctor_id,
            "slot_id": slot_two.json()["id"],
            "notes": "Second cache visit",
            "idempotency_key": "cache-key-2",
        },
        headers={"Authorization": f"Bearer {patient_token}"},
    )
    assert second_appointment.status_code == 201

    refreshed_list = client.get(
        "/api/v1/appointments/",
        headers={"Authorization": f"Bearer {patient_token}"},
    )
    assert refreshed_list.headers["X-Cache"] == "MISS"
    assert len(refreshed_list.json()) == 2
