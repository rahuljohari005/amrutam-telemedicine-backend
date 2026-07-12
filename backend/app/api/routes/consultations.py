from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.routes.auth import get_current_user
from app.core.database import get_db
from app.models.appointment import Appointment
from app.models.consultation import Consultation
from app.models.prescription import Prescription
from app.models.user import User
from app.schemas.consultation import ConsultationCreate, ConsultationOut, ConsultationUpdate
from app.schemas.prescription import PrescriptionCreate, PrescriptionOut

router = APIRouter(prefix="/consultations", tags=["consultations"])


@router.post("/", response_model=ConsultationOut, status_code=status.HTTP_201_CREATED)
def create_consultation(
    payload: ConsultationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ConsultationOut:
    if current_user.role not in {"doctor", "admin"}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only doctors can create consultations")

    appointment = db.query(Appointment).filter(Appointment.id == payload.appointment_id).first()
    if not appointment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Appointment not found")

    consultation = Consultation(
        appointment_id=payload.appointment_id,
        doctor_id=current_user.id,
        patient_id=appointment.patient_id,
        summary=payload.summary,
        diagnosis=payload.diagnosis,
        status=payload.status,
    )
    db.add(consultation)
    db.commit()
    db.refresh(consultation)
    return ConsultationOut.model_validate(consultation)


@router.get("/", response_model=list[ConsultationOut])
def list_consultations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[ConsultationOut]:
    if current_user.role == "patient":
        consultations = db.query(Consultation).filter(Consultation.patient_id == current_user.id).all()
    else:
        consultations = db.query(Consultation).filter(Consultation.doctor_id == current_user.id).all()
    return [ConsultationOut.model_validate(item) for item in consultations]


@router.get("/{consultation_id}", response_model=ConsultationOut)
def get_consultation(
    consultation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ConsultationOut:
    consultation = db.query(Consultation).filter(Consultation.id == consultation_id).first()
    if not consultation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Consultation not found")

    if current_user.role == "patient" and consultation.patient_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")
    if current_user.role not in {"doctor", "admin"}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")
    if current_user.role == "doctor" and consultation.doctor_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")

    return ConsultationOut.model_validate(consultation)


@router.patch("/{consultation_id}", response_model=ConsultationOut)
def update_consultation(
    consultation_id: int,
    payload: ConsultationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ConsultationOut:
    if current_user.role not in {"doctor", "admin"}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only doctors can update consultations")

    consultation = db.query(Consultation).filter(Consultation.id == consultation_id).first()
    if not consultation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Consultation not found")

    if current_user.role == "doctor" and consultation.doctor_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(consultation, field, value)

    db.commit()
    db.refresh(consultation)
    return ConsultationOut.model_validate(consultation)


@router.post("/{consultation_id}/prescriptions", response_model=PrescriptionOut, status_code=status.HTTP_201_CREATED)
def create_consultation_prescription(
    consultation_id: int,
    payload: PrescriptionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> PrescriptionOut:
    if current_user.role not in {"doctor", "admin"}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only doctors can create prescriptions")

    consultation = db.query(Consultation).filter(Consultation.id == consultation_id).first()
    if not consultation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Consultation not found")
    if current_user.role == "doctor" and consultation.doctor_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")

    prescription = Prescription(
        consultation_id=consultation.id,
        doctor_id=current_user.id,
        patient_id=consultation.patient_id,
        medication_name=payload.medication_name,
        dosage=payload.dosage,
        frequency=payload.frequency,
        duration=payload.duration,
        instructions=payload.instructions,
    )
    db.add(prescription)
    db.commit()
    db.refresh(prescription)
    return PrescriptionOut.model_validate(prescription)
