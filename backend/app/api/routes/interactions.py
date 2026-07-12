from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.interaction import InteractionCreate, InteractionRead
from app.services.interaction_service import InteractionService

router = APIRouter(prefix='/interactions', tags=['interactions'])


def get_interaction_service(db: Session = Depends(get_db)) -> InteractionService:
    return InteractionService(db)


@router.post('/', response_model=InteractionRead)
def create_interaction(payload: InteractionCreate, service: InteractionService = Depends(get_interaction_service)) -> InteractionRead:
    return service.create(payload)


@router.get('/', response_model=list[InteractionRead])
def list_interactions(service: InteractionService = Depends(get_interaction_service)) -> list[InteractionRead]:
    return service.list()
