from pydantic import BaseModel


class DiceResponse(BaseModel):
    result: int
    message: str