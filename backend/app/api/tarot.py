from datetime import date

from fastapi import APIRouter, Depends

from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.tarot import TarotResponse
from app.services.tarot_service import get_tarot_card


router = APIRouter(
    prefix="/tarot",
    tags=["Tarot"],
)


@router.get("/", response_model=TarotResponse)
def read_tarot_card(
    selected_date: date,
    current_user: User = Depends(get_current_user),
):
    return get_tarot_card(selected_date)