from datetime import datetime

from pydantic import BaseModel, ConfigDict


class NewsResponse(BaseModel):
    id: int
    title: str
    description: str | None
    source: str
    url: str
    published_at: datetime | None
    reason: str | None = None

    model_config = ConfigDict(from_attributes=True)