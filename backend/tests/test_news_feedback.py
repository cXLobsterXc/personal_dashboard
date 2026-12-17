from datetime import datetime, timezone

from app.models.news import News
from app.models.user import User
from app.services.news_feedback_service import (
    save_feedback,
    get_personalization_stats,
    reset_personalization,
)


def create_test_user(db_session):
    user = User(
        email="test@example.com",
        hashed_password="test_password",
    )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    return user


def test_save_and_get_personalization_stats(db_session):
    user = create_test_user(db_session)

    news = News(
        title="Тестовая новость",
        description="Описание тестовой новости",
        source="Test",
        url="https://example.com/test-news",
        published_at=datetime.now(timezone.utc),
    )

    db_session.add(news)
    db_session.commit()
    db_session.refresh(news)

    save_feedback(
        db=db_session,
        user_id=user.id,
        news_id=news.id,
        is_interesting=True,
    )

    stats = get_personalization_stats(
        db=db_session,
        user_id=user.id,
    )

    assert stats["total_feedback"] == 1
    assert stats["interesting"] == 1
    assert stats["not_interesting"] == 0


def test_reset_personalization(db_session):
    user = create_test_user(db_session)

    news = News(
        title="Новость для сброса",
        description="Тест",
        source="Test",
        url="https://example.com/reset-news",
    )

    db_session.add(news)
    db_session.commit()
    db_session.refresh(news)

    save_feedback(
        db=db_session,
        user_id=user.id,
        news_id=news.id,
        is_interesting=True,
    )

    reset_personalization(
        db=db_session,
        user_id=user.id,
    )

    stats = get_personalization_stats(
        db=db_session,
        user_id=user.id,
    )

    assert stats["total_feedback"] == 0
    assert db_session.get(News, news.id) is not None