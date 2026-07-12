from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.api.routes.auth import get_current_user
from app.core.database import get_db
from app.models.appointment import Appointment
from app.models.availability_slot import AvailabilitySlot
from app.models.user import User
from app.schemas.appointment import AppointmentCreate, AppointmentOut

router = APIRouter(prefix="/appointments", tags=["appointments"])


@router.post("/", response_model=AppointmentOut, status_code=status.HTTP_201_CREATED)
def create_appointment(
    payload: AppointmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> AppointmentOut:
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

    appointment = Appointment(
        patient_id=current_user.id,
        doctor_id=payload.doctor_id,
        slot_id=payload.slot_id,
        notes=payload.notes,
        idempotency_key=payload.idempotency_key,
    )
    slot.status = "booked"
    db.add(appointment)
    db.add(slot)
    db.commit()
    db.refresh(appointment)
    return AppointmentOut.model_validate(appointment)
