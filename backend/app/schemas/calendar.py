
from datetime import date

from pydantic import BaseModel


class CalendarDayResponse(BaseModel):
    date: date
    total_habits: int
    completed_habits: int
    completion_rate: float


class CalendarResponse(BaseModel):
    start_date: date
    end_date: date
    days: list[CalendarDayResponse]
