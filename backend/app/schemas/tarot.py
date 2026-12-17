from datetime import date

from pydantic import BaseModel


class TarotResponse(BaseModel):
    date: date
    card: str
    meaning: str
    entertainment_only: bool