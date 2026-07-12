from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.interaction import InteractionCreate, InteractionRead
from app.services.interaction_service import InteractionService

router = APIRouter(prefix='/interactions', tags=['interactions'])


def get_interaction_service(db: Session = Depends(get_db)) -> InteractionService:
    return InteractionService(db)


@router.post(
    '/',
    response_model=InteractionRead,
    status_code=201,
    summary='Create interaction',
    description='Create a telemedicine interaction record.',
    responses={201: {'description': 'Interaction created'}},
)
def create_interaction(payload: InteractionCreate, service: InteractionService = Depends(get_interaction_service)) -> InteractionRead:
    return service.create(payload)


@router.get(
    '/',
    response_model=list[InteractionRead],
    status_code=200,
    summary='List interactions',
    description='List telemedicine interaction records in reverse chronological order.',
    responses={200: {'description': 'Interactions returned'}},
)
def list_interactions(service: InteractionService = Depends(get_interaction_service)) -> list[InteractionRead]:
    return service.list()
