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


def test_admin_analytics_summary_reports_core_counts() -> None:
    client = TestClient(app)

    admin_response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "admin-analytics@example.com",
            "password": "StrongPass123!",
            "full_name": "Admin Analytics",
            "role": "admin",
        },
    )
    assert admin_response.status_code == 201

    doctor_response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "doctor-analytics@example.com",
            "password": "StrongPass123!",
            "full_name": "Dr. Analytics",
            "role": "doctor",
        },
    )
    assert doctor_response.status_code == 201

    patient_response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "patient-analytics@example.com",
            "password": "StrongPass123!",
            "full_name": "Pat Analytics",
            "role": "patient",
        },
    )
    assert patient_response.status_code == 201

    admin_login = client.post(
        "/api/v1/auth/login",
        json={"email": "admin-analytics@example.com", "password": "StrongPass123!"},
    )
    admin_token = admin_login.json()["access_token"]

    doctor_login = client.post(
        "/api/v1/auth/login",
        json={"email": "doctor-analytics@example.com", "password": "StrongPass123!"},
    )
    doctor_token = doctor_login.json()["access_token"]

    slot_response = client.post(
        "/api/v1/availability/slots",
        json={
            "doctor_id": 2,
            "start_time": "2042-01-01T09:00:00",
            "end_time": "2042-01-01T09:30:00",
            "slot_type": "video",
        },
        headers={"Authorization": f"Bearer {doctor_token}"},
    )
    assert slot_response.status_code == 201

    patient_login = client.post(
        "/api/v1/auth/login",
        json={"email": "patient-analytics@example.com", "password": "StrongPass123!"},
    )
    patient_token = patient_login.json()["access_token"]

    appointment_response = client.post(
        "/api/v1/appointments/",
        json={
            "doctor_id": 2,
            "slot_id": slot_response.json()["id"],
            "notes": "Analytics visit",
            "idempotency_key": "analytics-key",
        },
        headers={"Authorization": f"Bearer {patient_token}"},
    )
    assert appointment_response.status_code == 201

    consultation_response = client.post(
        "/api/v1/consultations/",
        json={
            "appointment_id": appointment_response.json()["id"],
            "summary": "Analytics consultation",
            "status": "completed",
        },
        headers={"Authorization": f"Bearer {doctor_token}"},
    )
    assert consultation_response.status_code == 201

    prescription_response = client.post(
        f"/api/v1/consultations/{consultation_response.json()['id']}/prescriptions",
        json={
            "medication_name": "Ibuprofen",
            "dosage": "200mg",
            "frequency": "Once daily",
            "duration": "3 days",
            "instructions": "After meals",
        },
        headers={"Authorization": f"Bearer {doctor_token}"},
    )
    assert prescription_response.status_code == 201

    analytics_response = client.get(
        "/api/v1/admin/analytics/summary",
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    assert analytics_response.status_code == 200
    payload = analytics_response.json()
    assert payload["users"]["total"] == 3
    assert payload["users"]["doctors"] == 1
    assert payload["users"]["patients"] == 1
    assert payload["appointments"]["total"] == 1
    assert payload["consultations"]["total"] == 1
    assert payload["prescriptions"]["total"] == 1
