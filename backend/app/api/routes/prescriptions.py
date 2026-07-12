from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.api.routes.auth import get_current_user
from app.core.database import get_db
from app.models.consultation import Consultation
from app.models.prescription import Prescription
from app.models.user import User
from app.schemas.prescription import PrescriptionCreate, PrescriptionOut

router = APIRouter(prefix="/prescriptions", tags=["prescriptions"])


@router.post(
    "/",
    response_model=PrescriptionOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create prescription",
    description="Create a prescription for a consultation.",
    responses={201: {"description": "Prescription created"}, 403: {"description": "Not authorized"}, 404: {"description": "Consultation not found"}},
)
def create_prescription(
    payload: PrescriptionCreate,
    consultation_id: int | None = None,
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


@router.get(
    "/",
    response_model=list[PrescriptionOut],
    status_code=status.HTTP_200_OK,
    summary="List prescriptions",
    description="List prescriptions visible to the authenticated user with optional filters.",
    responses={200: {"description": "Prescriptions returned"}},
)
def list_prescriptions(
    search: str | None = None,
    doctor_id: int | None = None,
    patient_id: int | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[PrescriptionOut]:
    query = db.query(Prescription)
    if current_user.role == "patient":
        query = query.filter(Prescription.patient_id == current_user.id)
    elif current_user.role in {"doctor", "admin"}:
        if current_user.role == "doctor":
            query = query.filter(Prescription.doctor_id == current_user.id)
    else:
        return []

    if search:
        search_term = f"%{search.lower()}%"
        query = query.filter(
            or_(
                Prescription.medication_name.ilike(search_term),
                Prescription.instructions.ilike(search_term),
            )
        )
    if doctor_id is not None:
        query = query.filter(Prescription.doctor_id == doctor_id)
    if patient_id is not None:
        query = query.filter(Prescription.patient_id == patient_id)

    prescriptions = query.order_by(Prescription.created_at.desc()).offset(offset).limit(limit).all()
    return [PrescriptionOut.model_validate(item) for item in prescriptions]
