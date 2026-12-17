from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.habit_log import HabitLog


def get_habit_logs(
    db: Session,
    habit_id: int,
    start_date: date,
    end_date: date,
) -> list[HabitLog]:
    statement = (
        select(HabitLog)
        .where(
            HabitLog.habit_id == habit_id,
            HabitLog.log_date >= start_date,
            HabitLog.log_date <= end_date,
        )
        .order_by(HabitLog.log_date)
    )

    return list(db.scalars(statement).all())


def get_habit_log(
    db: Session,
    habit_id: int,
    log_date: date,
) -> HabitLog | None:
    statement = select(HabitLog).where(
        HabitLog.habit_id == habit_id,
        HabitLog.log_date == log_date,
    )

    return db.scalar(statement)


def create_habit_log(
    db: Session,
    habit_id: int,
    log_date: date,
    is_completed: bool,
) -> HabitLog:
    habit_log = HabitLog(
        habit_id=habit_id,
        log_date=log_date,
        is_completed=is_completed,
    )

    db.add(habit_log)
    db.commit()
    db.refresh(habit_log)

    return habit_log


def update_habit_log(
    db: Session,
    habit_log: HabitLog,
    is_completed: bool,
) -> HabitLog:
    habit_log.is_completed = is_completed

    db.commit()
    db.refresh(habit_log)

    return habit_log