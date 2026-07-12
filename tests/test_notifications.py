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


def test_appointment_booking_creates_doctor_notification() -> None:
    client = TestClient(app)

    client.post(
        "/api/v1/auth/register",
        json={
            "email": "doctor-notify@example.com",
            "password": "StrongPass123!",
            "full_name": "Dr. Notify",
            "role": "doctor",
        },
    )
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "patient-notify@example.com",
            "password": "StrongPass123!",
            "full_name": "Pat Notify",
            "role": "patient",
        },
    )

    doctor_login = client.post(
        "/api/v1/auth/login",
        json={"email": "doctor-notify@example.com", "password": "StrongPass123!"},
    )
    doctor_token = doctor_login.json()["access_token"]
    doctor_profile = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {doctor_token}"},
    )
    doctor_id = doctor_profile.json()["id"]

    slot_response = client.post(
        "/api/v1/availability/slots",
        json={
            "doctor_id": doctor_id,
            "start_time": "2044-01-01T11:00:00",
            "end_time": "2044-01-01T11:30:00",
            "slot_type": "video",
        },
        headers={"Authorization": f"Bearer {doctor_token}"},
    )
    assert slot_response.status_code == 201

    patient_login = client.post(
        "/api/v1/auth/login",
        json={"email": "patient-notify@example.com", "password": "StrongPass123!"},
    )
    patient_token = patient_login.json()["access_token"]
    client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {patient_token}"},
    )

    appointment_response = client.post(
        "/api/v1/appointments/",
        json={
            "doctor_id": doctor_id,
            "slot_id": slot_response.json()["id"],
            "notes": "Notification visit",
            "idempotency_key": "notify-key",
        },
        headers={"Authorization": f"Bearer {patient_token}"},
    )
    assert appointment_response.status_code == 201

    notifications_response = client.get(
        "/api/v1/notifications/",
        headers={"Authorization": f"Bearer {doctor_token}"},
    )

    assert notifications_response.status_code == 200
    assert notifications_response.json()[0]["type"] == "appointment_booked"
