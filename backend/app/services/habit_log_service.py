from datetime import date

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.habit_log import HabitLog
from app.repositories import habit_log_repository
from app.services import habit_service


def get_habit_logs(
    db: Session,
    habit_id: int,
    user_id: int,
    start_date: date,
    end_date: date,
) -> list[HabitLog]:
    if start_date > end_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Начальная дата не может быть позже конечной",
        )

    habit_service.get_habit(db, habit_id, user_id)

    return habit_log_repository.get_habit_logs(
        db,
        habit_id,
        start_date,
        end_date,
    )


def create_or_update_habit_log(
    db: Session,
    habit_id: int,
    user_id: int,
    log_date: date,
    is_completed: bool,
) -> HabitLog:
    habit_service.get_habit(db, habit_id, user_id)

    existing_log = habit_log_repository.get_habit_log(
        db,
        habit_id,
        log_date,
    )

    if existing_log is not None:
        return habit_log_repository.update_habit_log(
            db,
            existing_log,
            is_completed,
        )

    return habit_log_repository.create_habit_log(
        db,
        habit_id,
        log_date,
        is_completed,
    )