
from datetime import date

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.profile import ProfileUpdate


def get_profile(user: User) -> User:
    return user


def update_profile(
    db: Session,
    user: User,
    data: ProfileUpdate,
) -> User:
    update_data = data.model_dump(exclude_unset=True)

    birth_date = update_data.get("birth_date")

    if birth_date is not None:
        if birth_date > date.today():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Дата рождения не может быть в будущем",
            )

        if birth_date.year < 1900:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Год рождения должен быть не раньше 1900",
            )

    if "interests" in update_data:
        interests = [
            interest.strip()
            for interest in update_data["interests"]
            if interest.strip()
        ]

        if len(interests) != len(set(interests)):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Интересы не должны повторяться",
            )

        update_data["interests"] = interests

    for field, value in update_data.items():
        setattr(user, field, value)

    db.commit()
    db.refresh(user)

    return user
