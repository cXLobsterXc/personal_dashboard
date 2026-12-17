from pydantic import BaseModel


class NewsFeedbackCreate(BaseModel):
    news_id: int
    is_interesting: bool


class NewsFeedbackResponse(BaseModel):
    news_id: int
    is_interesting: bool
    message: str