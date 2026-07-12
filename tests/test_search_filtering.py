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


def test_appointments_and_consultations_support_search_and_filters() -> None:
    client = TestClient(app)

    client.post(
        "/api/v1/auth/register",
        json={
            "email": "doctor-search@example.com",
            "password": "StrongPass123!",
            "full_name": "Dr. Search",
            "role": "doctor",
        },
    )
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "patient-search@example.com",
            "password": "StrongPass123!",
            "full_name": "Pat Search",
            "role": "patient",
        },
    )

    doctor_login = client.post(
        "/api/v1/auth/login",
        json={"email": "doctor-search@example.com", "password": "StrongPass123!"},
    )
    doctor_token = doctor_login.json()["access_token"]

    slot_one = client.post(
        "/api/v1/availability/slots",
        json={
            "doctor_id": 2,
            "start_time": "2041-01-01T09:00:00",
            "end_time": "2041-01-01T09:30:00",
            "slot_type": "video",
        },
        headers={"Authorization": f"Bearer {doctor_token}"},
    )
    slot_two = client.post(
        "/api/v1/availability/slots",
        json={
            "doctor_id": 2,
            "start_time": "2041-01-01T10:00:00",
            "end_time": "2041-01-01T10:30:00",
            "slot_type": "video",
        },
        headers={"Authorization": f"Bearer {doctor_token}"},
    )

    patient_login = client.post(
        "/api/v1/auth/login",
        json={"email": "patient-search@example.com", "password": "StrongPass123!"},
    )
    patient_token = patient_login.json()["access_token"]

    first_appointment = client.post(
        "/api/v1/appointments/",
        json={
            "doctor_id": 2,
            "slot_id": slot_one.json()["id"],
            "notes": "Chronic follow-up",
            "idempotency_key": "search-key-1",
        },
        headers={"Authorization": f"Bearer {patient_token}"},
    )
    client.post(
        "/api/v1/appointments/",
        json={
            "doctor_id": 2,
            "slot_id": slot_two.json()["id"],
            "notes": "Annual physical",
            "idempotency_key": "search-key-2",
        },
        headers={"Authorization": f"Bearer {patient_token}"},
    )

    doctor_consultation = client.post(
        "/api/v1/consultations/",
        json={
            "appointment_id": first_appointment.json()["id"],
            "summary": "Discussed chronic condition and medication plan.",
            "diagnosis": "Follow-up needed",
            "status": "completed",
        },
        headers={"Authorization": f"Bearer {doctor_token}"},
    )
    assert doctor_consultation.status_code == 201

    appointments_response = client.get(
        "/api/v1/appointments/",
        params={"search": "chronic", "status": "scheduled"},
        headers={"Authorization": f"Bearer {patient_token}"},
    )
    assert appointments_response.status_code == 200
    appointments = appointments_response.json()
    assert len(appointments) == 1
    assert appointments[0]["notes"] == "Chronic follow-up"

    consultations_response = client.get(
        "/api/v1/consultations/",
        params={"search": "medication", "status": "completed"},
        headers={"Authorization": f"Bearer {doctor_token}"},
    )
    assert consultations_response.status_code == 200
    consultations = consultations_response.json()
    assert len(consultations) == 1
    assert consultations[0]["summary"] == "Discussed chronic condition and medication plan."
