from sqlalchemy import JSON, Column, DateTime, Integer, String, Text
from sqlalchemy.sql import func
from app.core.database import Base


class Interaction(Base):
    __tablename__ = 'interactions'

    id = Column(Integer, primary_key=True, index=True)
    doctor_name = Column(String(255), nullable=False)
    specialization = Column(String(255), nullable=False)
    hospital = Column(String(255), nullable=False)
    meeting_type = Column(String(255), nullable=False)
    meeting_date = Column(String(50), nullable=False)
    meeting_time = Column(String(50), nullable=False)
    discussion_topics = Column(JSON, default=list)
    products_discussed = Column(JSON, default=list)
    samples_distributed = Column(JSON, default=list)
    materials_shared = Column(JSON, default=list)
    doctor_sentiment = Column(String(50), nullable=False)
    outcome = Column(Text, nullable=True)
    follow_up = Column(Text, nullable=True)
    notes = Column(Text, nullable=True)
    ai_summary = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
