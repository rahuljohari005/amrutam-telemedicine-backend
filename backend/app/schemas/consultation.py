from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ConsultationCreate(BaseModel):
    appointment_id: int
    summary: str = Field(..., min_length=2)
    diagnosis: str | None = None
    status: str = "scheduled"


class ConsultationUpdate(BaseModel):
    summary: str | None = None
    diagnosis: str | None = None
    status: str | None = None


class ConsultationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    appointment_id: int
    doctor_id: int
    patient_id: int
    summary: str
    diagnosis: str | None = None
    status: str
    created_at: datetime
    updated_at: datetime
