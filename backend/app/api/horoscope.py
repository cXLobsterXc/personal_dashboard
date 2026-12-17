from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.horoscope import HoroscopeResponse
from app.services.horoscope_service import get_horoscope


router = APIRouter(
    prefix="/horoscope",
    tags=["Horoscope"],
)


@router.get("/", response_model=HoroscopeResponse)
def read_horoscope(
    selected_date: date,
    current_user: User = Depends(get_current_user),
):
    if current_user.birth_date is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Сначала укажите дату рождения в профиле",
        )

    return get_horoscope(
        birth_date=current_user.birth_date,
        selected_date=selected_date,
    )