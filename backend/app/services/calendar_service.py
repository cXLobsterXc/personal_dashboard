
from datetime import date, timedelta

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.habit import Habit
from app.models.habit_log import HabitLog
from app.schemas.calendar import (
    CalendarDayResponse,
    CalendarResponse,
)


def get_calendar(
    db: Session,
    user_id: int,
    start_date: date,
    end_date: date,
) -> CalendarResponse:
    if start_date > end_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Начальная дата не может быть позже конечной",
        )

    if (end_date - start_date).days > 366:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Период календаря не может превышать 366 дней",
        )

    habits_statement = select(Habit).where(
        Habit.user_id == user_id,
        Habit.is_active.is_(True),
    )

    habits = list(db.scalars(habits_statement).all())
    habit_ids = [habit.id for habit in habits]

    logs = []

    if habit_ids:
        logs_statement = select(HabitLog).where(
            HabitLog.habit_id.in_(habit_ids),
            HabitLog.log_date >= start_date,
            HabitLog.log_date <= end_date,
        )

        logs = list(db.scalars(logs_statement).all())

    logs_by_date: dict[date, list[HabitLog]] = {}

    for log in logs:
        logs_by_date.setdefault(log.log_date, []).append(log)

    days = []
    current_date = start_date
    total_habits = len(habits)

    while current_date <= end_date:
        day_logs = logs_by_date.get(current_date, [])

        completed_habits = sum(
            1 for log in day_logs if log.is_completed
        )

        completion_rate = (
            completed_habits / total_habits * 100
            if total_habits
            else 0.0
        )

        days.append(
            CalendarDayResponse(
                date=current_date,
                total_habits=total_habits,
                completed_habits=completed_habits,
                completion_rate=round(completion_rate, 1),
            )
        )

        current_date += timedelta(days=1)

    return CalendarResponse(
        start_date=start_date,
        end_date=end_date,
        days=days,
    )
