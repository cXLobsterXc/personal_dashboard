from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.habit import Habit


def get_user_habits(db: Session, user_id: int) -> list[Habit]:
    statement = (
        select(Habit)
        .where(Habit.user_id == user_id)
        .order_by(Habit.created_at.desc())
    )

    return list(db.scalars(statement).all())


def get_habit_by_id(
    db: Session,
    habit_id: int,
    user_id: int,
) -> Habit | None:
    statement = select(Habit).where(
        Habit.id == habit_id,
        Habit.user_id == user_id,
    )

    return db.scalar(statement)


def create_habit(
    db: Session,
    user_id: int,
    title: str,
    description: str | None,
) -> Habit:
    habit = Habit(
        user_id=user_id,
        title=title,
        description=description,
    )

    db.add(habit)
    db.commit()
    db.refresh(habit)

    return habit


def update_habit(
    db: Session,
    habit: Habit,
    data: dict,
) -> Habit:
    for field, value in data.items():
        setattr(habit, field, value)

    db.commit()
    db.refresh(habit)

    return habit


def delete_habit(db: Session, habit: Habit) -> None:
    db.delete(habit)
    db.commit()