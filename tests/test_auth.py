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


def test_register_login_and_refresh_flow() -> None:
    client = TestClient(app)

    register_response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "patient@example.com",
            "password": "StrongPass123!",
            "full_name": "Jane Patient",
            "role": "patient",
        },
    )
    assert register_response.status_code == 201

    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "patient@example.com", "password": "StrongPass123!"},
    )
    assert login_response.status_code == 200
    payload = login_response.json()
    assert payload["access_token"]
    assert payload["refresh_token"]

    me_response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {payload['access_token']}"},
    )
    assert me_response.status_code == 200
    assert me_response.json()["email"] == "patient@example.com"

    refresh_response = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": payload["refresh_token"]},
    )
    assert refresh_response.status_code == 200
    assert refresh_response.json()["access_token"]


def test_booking_is_idempotent() -> None:
    client = TestClient(app)

    doctor_register = client.post(
        "/api/v1/auth/register",
        json={
            "email": "doctor@example.com",
            "password": "StrongPass123!",
            "full_name": "Dr. House",
            "role": "doctor",
        },
    )
    assert doctor_register.status_code == 201

    patient_register = client.post(
        "/api/v1/auth/register",
        json={
            "email": "patient2@example.com",
            "password": "StrongPass123!",
            "full_name": "Bob Patient",
            "role": "patient",
        },
    )
    assert patient_register.status_code == 201

    doctor_login = client.post(
        "/api/v1/auth/login",
        json={"email": "doctor@example.com", "password": "StrongPass123!"},
    )
    doctor_token = doctor_login.json()["access_token"]

    slot_response = client.post(
        "/api/v1/availability/slots",
        json={
            "doctor_id": 2,
            "start_time": "2030-01-01T10:00:00",
            "end_time": "2030-01-01T10:30:00",
            "slot_type": "video",
        },
        headers={"Authorization": f"Bearer {doctor_token}"},
    )
    assert slot_response.status_code == 201

    patient_login = client.post(
        "/api/v1/auth/login",
        json={"email": "patient2@example.com", "password": "StrongPass123!"},
    )
    patient_token = patient_login.json()["access_token"]

    booking_payload = {
        "doctor_id": 2,
        "slot_id": slot_response.json()["id"],
        "notes": "Need follow-up",
        "idempotency_key": "same-key",
    }

    first_booking = client.post(
        "/api/v1/appointments/",
        json=booking_payload,
        headers={"Authorization": f"Bearer {patient_token}"},
    )
    assert first_booking.status_code == 201

    second_booking = client.post(
        "/api/v1/appointments/",
        json=booking_payload,
        headers={"Authorization": f"Bearer {patient_token}"},
    )
    assert second_booking.status_code == 200
    assert second_booking.json()["id"] == first_booking.json()["id"]


def test_consultation_creation_and_listing() -> None:
    client = TestClient(app)

    client.post(
        "/api/v1/auth/register",
        json={
            "email": "doctor2@example.com",
            "password": "StrongPass123!",
            "full_name": "Dr. Smith",
            "role": "doctor",
        },
    )
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "patient3@example.com",
            "password": "StrongPass123!",
            "full_name": "Pat Patient",
            "role": "patient",
        },
    )

    doctor_login = client.post(
        "/api/v1/auth/login",
        json={"email": "doctor2@example.com", "password": "StrongPass123!"},
    )
    doctor_token = doctor_login.json()["access_token"]

    slot_response = client.post(
        "/api/v1/availability/slots",
        json={
            "doctor_id": 2,
            "start_time": "2031-01-01T11:00:00",
            "end_time": "2031-01-01T11:30:00",
            "slot_type": "video",
        },
        headers={"Authorization": f"Bearer {doctor_token}"},
    )

    patient_login = client.post(
        "/api/v1/auth/login",
        json={"email": "patient3@example.com", "password": "StrongPass123!"},
    )
    patient_token = patient_login.json()["access_token"]

    appointment_response = client.post(
        "/api/v1/appointments/",
        json={
            "doctor_id": 2,
            "slot_id": slot_response.json()["id"],
            "notes": "Need consultation",
            "idempotency_key": "consult-key",
        },
        headers={"Authorization": f"Bearer {patient_token}"},
    )

    consultation_response = client.post(
        "/api/v1/consultations/",
        json={
            "appointment_id": appointment_response.json()["id"],
            "summary": "Patient requested follow-up on medication.",
            "diagnosis": "Routine follow-up",
            "status": "scheduled",
        },
        headers={"Authorization": f"Bearer {doctor_token}"},
    )

    assert consultation_response.status_code == 201
    listing = client.get(
        "/api/v1/consultations/",
        headers={"Authorization": f"Bearer {doctor_token}"},
    )
    assert listing.status_code == 200
    assert listing.json()[0]["appointment_id"] == appointment_response.json()["id"]


def test_consultation_lifecycle_updates_status_and_retrieval() -> None:
    client = TestClient(app)

    client.post(
        "/api/v1/auth/register",
        json={
            "email": "doctor3@example.com",
            "password": "StrongPass123!",
            "full_name": "Dr. Lee",
            "role": "doctor",
        },
    )
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "patient4@example.com",
            "password": "StrongPass123!",
            "full_name": "Dana Patient",
            "role": "patient",
        },
    )

    doctor_login = client.post(
        "/api/v1/auth/login",
        json={"email": "doctor3@example.com", "password": "StrongPass123!"},
    )
    doctor_token = doctor_login.json()["access_token"]

    slot_response = client.post(
        "/api/v1/availability/slots",
        json={
            "doctor_id": 2,
            "start_time": "2032-01-01T09:00:00",
            "end_time": "2032-01-01T09:30:00",
            "slot_type": "video",
        },
        headers={"Authorization": f"Bearer {doctor_token}"},
    )

    patient_login = client.post(
        "/api/v1/auth/login",
        json={"email": "patient4@example.com", "password": "StrongPass123!"},
    )
    patient_token = patient_login.json()["access_token"]

    appointment_response = client.post(
        "/api/v1/appointments/",
        json={
            "doctor_id": 2,
            "slot_id": slot_response.json()["id"],
            "notes": "Lifecycle follow-up",
            "idempotency_key": "lifecycle-key",
        },
        headers={"Authorization": f"Bearer {patient_token}"},
    )

    consultation_response = client.post(
        "/api/v1/consultations/",
        json={
            "appointment_id": appointment_response.json()["id"],
            "summary": "Initial consultation created.",
            "status": "scheduled",
        },
        headers={"Authorization": f"Bearer {doctor_token}"},
    )
    consultation_id = consultation_response.json()["id"]

    fetch_response = client.get(
        f"/api/v1/consultations/{consultation_id}",
        headers={"Authorization": f"Bearer {doctor_token}"},
    )
    assert fetch_response.status_code == 200
    assert fetch_response.json()["status"] == "scheduled"

    update_response = client.patch(
        f"/api/v1/consultations/{consultation_id}",
        json={"status": "completed", "summary": "Consultation completed successfully."},
        headers={"Authorization": f"Bearer {doctor_token}"},
    )
    assert update_response.status_code == 200
    assert update_response.json()["status"] == "completed"
    assert update_response.json()["summary"] == "Consultation completed successfully."


def test_prescription_creation_and_listing() -> None:
    client = TestClient(app)

    client.post(
        "/api/v1/auth/register",
        json={
            "email": "doctor4@example.com",
            "password": "StrongPass123!",
            "full_name": "Dr. Patel",
            "role": "doctor",
        },
    )
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "patient5@example.com",
            "password": "StrongPass123!",
            "full_name": "Eli Patient",
            "role": "patient",
        },
    )

    doctor_login = client.post(
        "/api/v1/auth/login",
        json={"email": "doctor4@example.com", "password": "StrongPass123!"},
    )
    doctor_token = doctor_login.json()["access_token"]

    slot_response = client.post(
        "/api/v1/availability/slots",
        json={
            "doctor_id": 2,
            "start_time": "2033-01-01T08:00:00",
            "end_time": "2033-01-01T08:30:00",
            "slot_type": "video",
        },
        headers={"Authorization": f"Bearer {doctor_token}"},
    )

    patient_login = client.post(
        "/api/v1/auth/login",
        json={"email": "patient5@example.com", "password": "StrongPass123!"},
    )
    patient_token = patient_login.json()["access_token"]

    appointment_response = client.post(
        "/api/v1/appointments/",
        json={
            "doctor_id": 2,
            "slot_id": slot_response.json()["id"],
            "notes": "Prescription follow-up",
            "idempotency_key": "prescription-key",
        },
        headers={"Authorization": f"Bearer {patient_token}"},
    )

    consultation_response = client.post(
        "/api/v1/consultations/",
        json={
            "appointment_id": appointment_response.json()["id"],
            "summary": "Patient needs medication review.",
            "status": "completed",
        },
        headers={"Authorization": f"Bearer {doctor_token}"},
    )
    consultation_id = consultation_response.json()["id"]

    prescription_response = client.post(
        f"/api/v1/consultations/{consultation_id}/prescriptions",
        json={
            "medication_name": "Amoxicillin",
            "dosage": "500mg",
            "frequency": "Twice daily",
            "duration": "7 days",
            "instructions": "Take with food",
        },
        headers={"Authorization": f"Bearer {doctor_token}"},
    )

    assert prescription_response.status_code == 201
    assert prescription_response.json()["medication_name"] == "Amoxicillin"

    listing = client.get(
        "/api/v1/prescriptions/",
        headers={"Authorization": f"Bearer {patient_token}"},
    )
    assert listing.status_code == 200
    assert listing.json()[0]["medication_name"] == "Amoxicillin"
