
from datetime import date

from app.models.user import User
from app.schemas.profile import ProfileUpdate
from app.services.profile_service import (
    get_profile,
    update_profile,
)


def test_get_profile():
    user = User(
        id=1,
        email="test@example.com",
        hashed_password="test-hash",
        birth_date=date(2000, 5, 15),
        interests=["спорт", "технологии"],
        is_active=True,
    )

    result = get_profile(user)

    assert result.email == "test@example.com"
    assert result.birth_date == date(2000, 5, 15)
    assert result.interests == ["спорт", "технологии"]


def test_update_profile(db_session):
    user = User(
        email="profile-test@example.com",
        hashed_password="test-hash",
        interests=[],
    )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    data = ProfileUpdate(
        birth_date=date(2000, 5, 15),
        interests=["спорт", "технологии"],
    )

    result = update_profile(
        db_session,
        user,
        data,
    )

    assert result.birth_date == date(2000, 5, 15)
    assert result.interests == ["спорт", "технологии"]
