from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.api.routes.auth import get_current_user
from app.core.cache import get_cached_value, invalidate_cache_prefix, set_cached_value
from app.core.database import get_db
from app.models.appointment import Appointment
from app.models.audit_log import AuditLog
from app.models.consultation import Consultation
from app.models.prescription import Prescription
from app.models.user import User
from app.schemas.consultation import ConsultationCreate, ConsultationOut, ConsultationUpdate
from app.schemas.prescription import PrescriptionCreate, PrescriptionOut

router = APIRouter(prefix="/consultations", tags=["consultations"])


@router.post(
    "/",
    response_model=ConsultationOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create consultation",
    description="Create a consultation record linked to an appointment.",
    responses={201: {"description": "Consultation created"}, 403: {"description": "Not authorized"}, 404: {"description": "Appointment not found"}},
)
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
    audit_log = AuditLog(
        actor_id=current_user.id,
        action="consultation_created",
        entity_type="consultation",
        entity_id=None,
        details="Consultation created",
    )
    db.add(consultation)
    db.add(audit_log)
    db.commit()
    db.refresh(consultation)
    invalidate_cache_prefix("consultations:list:")
    return ConsultationOut.model_validate(consultation)


@router.get(
    "/",
    response_model=list[ConsultationOut],
    status_code=status.HTTP_200_OK,
    summary="List consultations",
    description="List consultations for the authenticated user with optional search, filtering, and pagination.",
    responses={200: {"description": "Consultations returned"}},
)
def list_consultations(
    search: str | None = None,
    status_filter: str | None = Query(default=None, alias="status"),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[ConsultationOut] | JSONResponse:
    cache_key = f"consultations:list:{current_user.role}:{current_user.id}:{search}:{status_filter}:{limit}:{offset}"
    cached_consultations = get_cached_value(cache_key)
    if cached_consultations is not None:
        cached_response = JSONResponse(content=cached_consultations)
        cached_response.headers["X-Cache"] = "HIT"
        return cached_response

    query = db.query(Consultation)
    if current_user.role == "patient":
        query = query.filter(Consultation.patient_id == current_user.id)
    else:
        query = query.filter(Consultation.doctor_id == current_user.id)

    if search:
        search_term = f"%{search.lower()}%"
        query = query.filter(or_(Consultation.summary.ilike(search_term), Consultation.diagnosis.ilike(search_term)))
    if status_filter:
        query = query.filter(Consultation.status == status_filter)

    consultations = query.order_by(Consultation.created_at.desc()).offset(offset).limit(limit).all()
    payload = jsonable_encoder([ConsultationOut.model_validate(item) for item in consultations])
    set_cached_value(cache_key, payload)
    response = JSONResponse(content=payload)
    response.headers["X-Cache"] = "MISS"
    return response


@router.get(
    "/{consultation_id}",
    response_model=ConsultationOut,
    status_code=status.HTTP_200_OK,
    summary="Get consultation",
    description="Get consultation details by ID with role-based access checks.",
    responses={200: {"description": "Consultation returned"}, 403: {"description": "Not authorized"}, 404: {"description": "Consultation not found"}},
)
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


@router.patch(
    "/{consultation_id}",
    response_model=ConsultationOut,
    status_code=status.HTTP_200_OK,
    summary="Update consultation",
    description="Update consultation fields such as summary, diagnosis, or status.",
    responses={200: {"description": "Consultation updated"}, 403: {"description": "Not authorized"}, 404: {"description": "Consultation not found"}},
)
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

    audit_log = AuditLog(
        actor_id=current_user.id,
        action="consultation_updated",
        entity_type="consultation",
        entity_id=consultation.id,
        details=f"Updated consultation status to {consultation.status}",
    )
    db.add(audit_log)
    db.commit()
    db.refresh(consultation)
    invalidate_cache_prefix("consultations:list:")
    return ConsultationOut.model_validate(consultation)


@router.post(
    "/{consultation_id}/prescriptions",
    response_model=PrescriptionOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create consultation prescription",
    description="Create a prescription under a consultation.",
    responses={201: {"description": "Prescription created"}, 403: {"description": "Not authorized"}, 404: {"description": "Consultation not found"}},
)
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
