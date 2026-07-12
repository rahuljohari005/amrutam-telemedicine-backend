from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class AvailabilitySlotCreate(BaseModel):
    doctor_id: int
    start_time: datetime
    end_time: datetime
    slot_type: str = "video"


class AvailabilitySlotOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    doctor_id: int
    start_time: datetime
    end_time: datetime
    slot_type: str
    status: str
