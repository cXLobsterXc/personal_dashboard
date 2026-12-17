from datetime import date, datetime

from pydantic import BaseModel, ConfigDict


class HabitLogCreate(BaseModel):
    habit_id: int
    log_date: date
    is_completed: bool = True


class HabitLogUpdate(BaseModel):
    is_completed: bool


class HabitLogResponse(BaseModel):
    id: int
    habit_id: int
    log_date: date
    is_completed: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)