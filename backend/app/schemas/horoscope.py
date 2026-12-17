from datetime import date

from pydantic import BaseModel


class HoroscopeResponse(BaseModel):
    date: date
    zodiac_sign: str
    prediction: str
    entertainment_only: bool