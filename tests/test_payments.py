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


def test_patient_can_create_and_list_payments() -> None:
    client = TestClient(app)

    client.post(
        "/api/v1/auth/register",
        json={
            "email": "doctor-payments@example.com",
            "password": "StrongPass123!",
            "full_name": "Dr. Payments",
            "role": "doctor",
        },
    )
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "patient-payments@example.com",
            "password": "StrongPass123!",
            "full_name": "Pat Payments",
            "role": "patient",
        },
    )

    doctor_login = client.post(
        "/api/v1/auth/login",
        json={"email": "doctor-payments@example.com", "password": "StrongPass123!"},
    )
    doctor_token = doctor_login.json()["access_token"]

    slot_response = client.post(
        "/api/v1/availability/slots",
        json={
            "doctor_id": 2,
            "start_time": "2043-01-01T10:00:00",
            "end_time": "2043-01-01T10:30:00",
            "slot_type": "video",
        },
        headers={"Authorization": f"Bearer {doctor_token}"},
    )
    assert slot_response.status_code == 201

    patient_login = client.post(
        "/api/v1/auth/login",
        json={"email": "patient-payments@example.com", "password": "StrongPass123!"},
    )
    patient_token = patient_login.json()["access_token"]

    appointment_response = client.post(
        "/api/v1/appointments/",
        json={
            "doctor_id": 2,
            "slot_id": slot_response.json()["id"],
            "notes": "Payment visit",
            "idempotency_key": "payment-key",
        },
        headers={"Authorization": f"Bearer {patient_token}"},
    )
    assert appointment_response.status_code == 201

    payment_response = client.post(
        "/api/v1/payments/",
        json={
            "appointment_id": appointment_response.json()["id"],
            "amount_cents": 12500,
            "currency": "USD",
            "provider": "manual",
            "provider_reference": "pay_12345",
        },
        headers={"Authorization": f"Bearer {patient_token}"},
    )

    assert payment_response.status_code == 201
    assert payment_response.json()["status"] == "captured"

    listing = client.get(
        "/api/v1/payments/",
        headers={"Authorization": f"Bearer {patient_token}"},
    )
    assert listing.status_code == 200
    assert listing.json()[0]["amount_cents"] == 12500
