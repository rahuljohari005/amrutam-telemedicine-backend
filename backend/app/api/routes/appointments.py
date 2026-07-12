from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.api.routes.auth import get_current_user
from app.core.cache import get_cached_value, invalidate_cache_prefix, set_cached_value
from app.core.database import get_db
from app.models.appointment import Appointment
from app.models.audit_log import AuditLog
from app.models.availability_slot import AvailabilitySlot
from app.models.notification import Notification
from app.models.user import User
from app.schemas.appointment import AppointmentCreate, AppointmentOut

router = APIRouter(prefix="/appointments", tags=["appointments"])


@router.get(
    "/",
    response_model=list[AppointmentOut],
    status_code=status.HTTP_200_OK,
    summary="List appointments",
    description="List appointments for the authenticated user with optional search, filtering, and pagination.",
    responses={200: {"description": "Appointments returned"}, 403: {"description": "Not authorized"}},
)
def list_appointments(
    search: str | None = None,
    status_filter: str | None = Query(default=None, alias="status"),
    doctor_id: int | None = None,
    patient_id: int | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[AppointmentOut] | JSONResponse:
    cache_key = f"appointments:list:{current_user.role}:{current_user.id}:{search}:{status_filter}:{doctor_id}:{patient_id}:{limit}:{offset}"
    cached_appointments = get_cached_value(cache_key)
    if cached_appointments is not None:
        cached_response = JSONResponse(content=cached_appointments)
        cached_response.headers["X-Cache"] = "HIT"
        return cached_response

    query = db.query(Appointment)

    if current_user.role == "patient":
        query = query.filter(Appointment.patient_id == current_user.id)
    elif current_user.role == "doctor":
        query = query.filter(Appointment.doctor_id == current_user.id)
    elif current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")

    if search:
        search_term = f"%{search.lower()}%"
        query = query.filter(or_(Appointment.notes.ilike(search_term), Appointment.idempotency_key.ilike(search_term)))
    if status_filter:
        query = query.filter(Appointment.status == status_filter)
    if doctor_id is not None:
        query = query.filter(Appointment.doctor_id == doctor_id)
    if patient_id is not None:
        query = query.filter(Appointment.patient_id == patient_id)

    appointments = query.order_by(Appointment.created_at.desc()).offset(offset).limit(limit).all()
    payload = jsonable_encoder([AppointmentOut.model_validate(item) for item in appointments])
    set_cached_value(cache_key, payload)
    response = JSONResponse(content=payload)
    response.headers["X-Cache"] = "MISS"
    return response


@router.post(
    "/",
    response_model=AppointmentOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create appointment",
    description="Book an appointment using an idempotency key and an available slot.",
    responses={201: {"description": "Appointment created"}, 200: {"description": "Idempotent replay returned existing appointment"}, 400: {"description": "Invalid slot-doctor combination"}, 403: {"description": "Only patients can book"}, 409: {"description": "Selected slot unavailable"}},
)
def create_appointment(
    payload: AppointmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> AppointmentOut | JSONResponse:
    if current_user.role != "patient":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only patients can book appointments")

    existing = (
        db.query(Appointment)
        .filter(Appointment.idempotency_key == payload.idempotency_key)
        .filter(Appointment.patient_id == current_user.id)
        .first()
    )
    if existing and existing.notes == payload.notes and str(existing.doctor_id) == str(payload.doctor_id):
        response_payload = AppointmentOut.model_validate(existing)
        return JSONResponse(
            content=jsonable_encoder(response_payload),
            status_code=status.HTTP_200_OK,
        )

    slot = db.query(AvailabilitySlot).filter(AvailabilitySlot.id == payload.slot_id).first()
    if not slot or slot.status != "available":
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Selected slot is unavailable")
    if slot.doctor_id != payload.doctor_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Slot does not belong to selected doctor")

    updated_rows = (
        db.query(AvailabilitySlot)
        .filter(
            AvailabilitySlot.id == payload.slot_id,
            AvailabilitySlot.doctor_id == payload.doctor_id,
            AvailabilitySlot.status == "available",
        )
        .update({AvailabilitySlot.status: "booked"}, synchronize_session=False)
    )
    if updated_rows == 0:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Selected slot is unavailable")

    appointment = Appointment(
        patient_id=current_user.id,
        doctor_id=slot.doctor_id,
        slot_id=payload.slot_id,
        notes=payload.notes,
        idempotency_key=payload.idempotency_key,
    )
    audit_log = AuditLog(
        actor_id=current_user.id,
        action="appointment_created",
        entity_type="appointment",
        entity_id=None,
        details=f"Appointment booked for doctor {payload.doctor_id}",
    )
    patient_notification = Notification(
        user_id=current_user.id,
        type="appointment_booked",
        title="Appointment booked",
        message="Your appointment has been booked successfully.",
    )
    doctor_notification = Notification(
        user_id=payload.doctor_id,
        type="appointment_booked",
        title="New appointment booked",
        message=f"A new appointment was booked for slot {payload.slot_id}.",
    )
    db.add(appointment)
    db.add(audit_log)
    db.add(patient_notification)
    db.add(doctor_notification)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        existing_after_race = (
            db.query(Appointment)
            .filter(Appointment.idempotency_key == payload.idempotency_key)
            .filter(Appointment.patient_id == current_user.id)
            .first()
        )
        if existing_after_race:
            response_payload = AppointmentOut.model_validate(existing_after_race)
            return JSONResponse(
                content=jsonable_encoder(response_payload),
                status_code=status.HTTP_200_OK,
            )
        raise
    db.refresh(appointment)
    invalidate_cache_prefix("appointments:list:")
    return AppointmentOut.model_validate(appointment)
