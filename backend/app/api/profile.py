
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.database import get_db
from app.models.user import User
from app.schemas.profile import ProfileUpdate, ProfileResponse
from app.services import profile_service
from app.services.astrology_service import (
    calculate_age,
    get_zodiac_sign,
)


router = APIRouter(
    prefix="/profile",
    tags=["Profile"],
)


def serialize_profile(user: User) -> dict:
    return {
        "id": user.id,
        "email": user.email,
        "birth_date": user.birth_date,
        "interests": user.interests,
        "age": (
            calculate_age(user.birth_date)
            if user.birth_date else None
        ),
        "zodiac_sign": (
            get_zodiac_sign(user.birth_date)
            if user.birth_date else None
        ),
    }


@router.get("/", response_model=ProfileResponse)
def get_profile(
    current_user: User = Depends(get_current_user),
):
    user = profile_service.get_profile(current_user)
    return serialize_profile(user)


@router.patch("/", response_model=ProfileResponse)
def update_profile(
    data: ProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user = profile_service.update_profile(
        db,
        current_user,
        data,
    )

    return serialize_profile(user)
