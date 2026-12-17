
from datetime import date

from pydantic import BaseModel


class DayMessageResponse(BaseModel):
    date: date
    message: str
    entertainment_only: bool
