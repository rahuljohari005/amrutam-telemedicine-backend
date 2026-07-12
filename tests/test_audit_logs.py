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


def test_admin_can_list_audit_logs_for_appointments() -> None:
    client = TestClient(app)

    admin_response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "admin@example.com",
            "password": "StrongPass123!",
            "full_name": "Admin User",
            "role": "admin",
        },
    )
    assert admin_response.status_code == 201

    doctor_response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "doctor-audit@example.com",
            "password": "StrongPass123!",
            "full_name": "Dr. Audit",
            "role": "doctor",
        },
    )
    assert doctor_response.status_code == 201

    patient_response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "patient-audit@example.com",
            "password": "StrongPass123!",
            "full_name": "Pat Audit",
            "role": "patient",
        },
    )
    assert patient_response.status_code == 201

    admin_login = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "StrongPass123!"},
    )
    admin_token = admin_login.json()["access_token"]

    doctor_login = client.post(
        "/api/v1/auth/login",
        json={"email": "doctor-audit@example.com", "password": "StrongPass123!"},
    )
    doctor_token = doctor_login.json()["access_token"]

    slot_response = client.post(
        "/api/v1/availability/slots",
        json={
            "doctor_id": 2,
            "start_time": "2040-01-01T10:00:00",
            "end_time": "2040-01-01T10:30:00",
            "slot_type": "video",
        },
        headers={"Authorization": f"Bearer {doctor_token}"},
    )
    assert slot_response.status_code == 201

    patient_login = client.post(
        "/api/v1/auth/login",
        json={"email": "patient-audit@example.com", "password": "StrongPass123!"},
    )
    patient_token = patient_login.json()["access_token"]

    appointment_response = client.post(
        "/api/v1/appointments/",
        json={
            "doctor_id": 2,
            "slot_id": slot_response.json()["id"],
            "notes": "Audit trail test",
            "idempotency_key": "audit-key",
        },
        headers={"Authorization": f"Bearer {patient_token}"},
    )
    assert appointment_response.status_code == 201

    logs_response = client.get(
        "/api/v1/audit-logs/",
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    assert logs_response.status_code == 200
    assert any(
        item["action"] == "appointment_created" and item["entity_type"] == "appointment"
        for item in logs_response.json()
    )
