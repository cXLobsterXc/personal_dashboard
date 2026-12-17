from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.database import get_db
from app.models.user import User
from app.schemas.news_feedback import (
    NewsFeedbackCreate,
    NewsFeedbackResponse,
)
from app.services.news_feedback_service import (
    save_feedback,
    get_personalization_stats,
    reset_personalization,
)


router = APIRouter(
    prefix="/news",
    tags=["News Personalization"],
)


@router.post("/feedback", response_model=NewsFeedbackResponse)
def create_feedback(
    data: NewsFeedbackCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    feedback = save_feedback(
        db=db,
        user_id=current_user.id,
        news_id=data.news_id,
        is_interesting=data.is_interesting,
    )

    return {
        "news_id": feedback.news_id,
        "is_interesting": feedback.is_interesting,
        "message": (
            "Спасибо! Учтём ваше мнение при подборе новостей."
        ),
    }


@router.get("/personalization")
def read_personalization_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_personalization_stats(
        db=db,
        user_id=current_user.id,
    )


@router.delete("/personalization")
def clear_personalization(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    reset_personalization(
        db=db,
        user_id=current_user.id,
    )

    return {
        "message": "История персонализации сброшена."
    }