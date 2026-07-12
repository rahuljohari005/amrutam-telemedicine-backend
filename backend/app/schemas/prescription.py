from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PrescriptionCreate(BaseModel):
    medication_name: str = Field(..., min_length=2)
    dosage: str = Field(..., min_length=1)
    frequency: str = Field(..., min_length=1)
    duration: str = Field(..., min_length=1)
    instructions: str | None = None


class PrescriptionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    consultation_id: int
    doctor_id: int
    patient_id: int
    medication_name: str
    dosage: str
    frequency: str
    duration: str
    instructions: str | None = None
    created_at: datetime
    updated_at: datetime
