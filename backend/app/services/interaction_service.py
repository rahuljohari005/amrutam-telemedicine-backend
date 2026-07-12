from sqlalchemy.orm import Session
from app.models.interaction import Interaction
from app.schemas.interaction import InteractionCreate, InteractionRead


class InteractionService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, payload: InteractionCreate) -> InteractionRead:
        record = Interaction(**payload.model_dump())
        self.db.add(record)
        self.db.commit()
        self.db.refresh(record)
        return InteractionRead.model_validate(record)

    def list(self) -> list[InteractionRead]:
        records = self.db.query(Interaction).order_by(Interaction.created_at.desc()).all()
        return [InteractionRead.model_validate(record) for record in records]
