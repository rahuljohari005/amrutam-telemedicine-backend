from pydantic import BaseModel, Field


class InteractionCreate(BaseModel):
    doctor_name: str = Field(..., min_length=2)
    specialization: str = Field(..., min_length=2)
    hospital: str = Field(..., min_length=2)
    meeting_type: str = Field(..., min_length=2)
    meeting_date: str = Field(..., min_length=2)
    meeting_time: str = Field(..., min_length=2)
    discussion_topics: list[str] = Field(default_factory=list)
    products_discussed: list[str] = Field(default_factory=list)
    samples_distributed: list[str] = Field(default_factory=list)
    materials_shared: list[str] = Field(default_factory=list)
    doctor_sentiment: str = 'Neutral'
    outcome: str | None = None
    follow_up: str | None = None
    notes: str | None = None
    ai_summary: str | None = None


class InteractionRead(InteractionCreate):
    id: int
