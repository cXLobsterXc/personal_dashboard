from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.habit import Habit
from app.repositories import habit_repository


def get_habits(db: Session, user_id: int) -> list[Habit]:
    return habit_repository.get_user_habits(db, user_id)


def get_habit(
    db: Session,
    habit_id: int,
    user_id: int,
) -> Habit:
    habit = habit_repository.get_habit_by_id(
        db,
        habit_id,
        user_id,
    )

    if habit is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Привычка не найдена",
        )

    return habit


def create_habit(
    db: Session,
    user_id: int,
    title: str,
    description: str | None,
) -> Habit:
    return habit_repository.create_habit(
        db,
        user_id,
        title,
        description,
    )


def update_habit(
    db: Session,
    habit_id: int,
    user_id: int,
    data: dict,
) -> Habit:
    habit = get_habit(db, habit_id, user_id)

    return habit_repository.update_habit(
        db,
        habit,
        data,
    )


def delete_habit(
    db: Session,
    habit_id: int,
    user_id: int,
) -> None:
    habit = get_habit(db, habit_id, user_id)
    habit_repository.delete_habit(db, habit)