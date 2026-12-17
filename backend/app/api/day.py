
from datetime import date

from fastapi import APIRouter, Depends
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.day import DayMessageResponse
from app.services.day_service import get_day_message


router = APIRouter(
    prefix="/day",
    tags=["Day"],
)


@router.get("/", response_model=DayMessageResponse)
def read_day(
    selected_date: date,
    current_user: User = Depends(get_current_user),
):
    return get_day_message(selected_date)
