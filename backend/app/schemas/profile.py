
from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class ProfileUpdate(BaseModel):
    birth_date: date | None = None

    interests: list[str] = Field(
        default_factory=list,
        max_length=20,
    )


class ProfileResponse(BaseModel):
    id: int
    email: str
    birth_date: date | None
    interests: list[str]
    age: int | None = None
    zodiac_sign: str | None = None

    model_config = ConfigDict(from_attributes=True)
