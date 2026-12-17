from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.database import get_db
from app.models.user import User
from app.schemas.news import NewsResponse
from app.services.news_service import (
    fetch_news,
    get_personalized_news,
)


router = APIRouter(
    prefix="/news",
    tags=["News"],
)


@router.get("/", response_model=list[NewsResponse])
def read_news(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        fetch_news(db)

        return get_personalized_news(
            db=db,
            user=current_user,
        )

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "Источник новостей временно недоступен. "
                "Попробуйте позже."
            ),
        )