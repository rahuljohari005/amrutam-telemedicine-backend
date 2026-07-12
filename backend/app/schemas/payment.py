from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PaymentCreate(BaseModel):
    appointment_id: int
    amount_cents: int = Field(..., ge=1)
    currency: str = Field(default="USD", min_length=3, max_length=3)
    provider: str = Field(default="manual", min_length=2)
    provider_reference: str | None = None
    receipt_url: str | None = None


class PaymentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    appointment_id: int
    patient_id: int
    doctor_id: int
    amount_cents: int
    currency: str
    provider: str
    provider_reference: str | None = None
    status: str
    receipt_url: str | None = None
    created_at: datetime
    updated_at: datetime
