from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.news import News
from app.models.news_feedback import NewsFeedback


def save_feedback(
    db: Session,
    user_id: int,
    news_id: int,
    is_interesting: bool,
) -> NewsFeedback:
    news = db.scalar(
        select(News).where(News.id == news_id)
    )

    if news is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Новость не найдена",
        )

    feedback = db.scalar(
        select(NewsFeedback).where(
            NewsFeedback.user_id == user_id,
            NewsFeedback.news_id == news_id,
        )
    )

    if feedback is None:
        feedback = NewsFeedback(
            user_id=user_id,
            news_id=news_id,
            is_interesting=is_interesting,
        )
        db.add(feedback)
    else:
        feedback.is_interesting = is_interesting

    db.commit()
    db.refresh(feedback)

    return feedback


def get_personalization_stats(
    db: Session,
    user_id: int,
) -> dict:
    feedbacks = list(
        db.scalars(
            select(NewsFeedback).where(
                NewsFeedback.user_id == user_id
            )
        ).all()
    )

    interesting = sum(
        1 for item in feedbacks if item.is_interesting
    )

    not_interesting = sum(
        1 for item in feedbacks if not item.is_interesting
    )

    return {
        "total_feedback": len(feedbacks),
        "interesting": interesting,
        "not_interesting": not_interesting,
    }


def reset_personalization(
    db: Session,
    user_id: int,
) -> None:
    feedbacks = db.scalars(
        select(NewsFeedback).where(
            NewsFeedback.user_id == user_id
        )
    ).all()

    for feedback in feedbacks:
        db.delete(feedback)

    db.commit()