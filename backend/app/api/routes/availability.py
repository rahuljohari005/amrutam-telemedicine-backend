from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.routes.auth import get_current_user
from app.core.database import get_db
from app.models.availability_slot import AvailabilitySlot
from app.models.user import User
from app.schemas.availability import AvailabilitySlotCreate, AvailabilitySlotOut

router = APIRouter(prefix="/availability", tags=["availability"])


@router.post(
    "/slots",
    response_model=AvailabilitySlotOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create availability slot",
    description="Create a doctor availability slot for appointment booking.",
    responses={201: {"description": "Availability slot created"}, 403: {"description": "Only doctors can create slots"}},
)
def create_slot(
    payload: AvailabilitySlotCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> AvailabilitySlotOut:
    if current_user.role != "doctor":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only doctors can create availability")

    slot = AvailabilitySlot(
        doctor_id=payload.doctor_id,
        start_time=payload.start_time,
        end_time=payload.end_time,
        slot_type=payload.slot_type,
    )
    db.add(slot)
    db.commit()
    db.refresh(slot)
    return AvailabilitySlotOut.model_validate(slot)


@router.get(
    "/slots",
    response_model=list[AvailabilitySlotOut],
    status_code=status.HTTP_200_OK,
    summary="List available slots",
    description="List all currently available doctor slots.",
    responses={200: {"description": "Available slots returned"}},
)
def list_slots(db: Session = Depends(get_db)) -> list[AvailabilitySlotOut]:
    slots = db.query(AvailabilitySlot).filter(AvailabilitySlot.status == "available").all()
    return [AvailabilitySlotOut.model_validate(slot) for slot in slots]
