from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class AppointmentCreate(BaseModel):
    doctor_id: int
    slot_id: int
    notes: str | None = None
    idempotency_key: str = Field(..., min_length=1)


class AppointmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_id: int
    doctor_id: int
    slot_id: int
    status: str
    notes: str | None = None
    idempotency_key: str
    created_at: datetime
