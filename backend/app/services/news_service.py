
from calendar import timegm
from datetime import datetime, timezone

import feedparser

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.news import News
from app.models.news_feedback import NewsFeedback
from app.models.user import User


RSS_URL = "https://feeds.bbci.co.uk/russian/rss.xml"

INTEREST_KEYWORDS = {
    "smm": [
        "smm",
        "маркетинг",
        "социальные сети",
        "соцсети",
        "продвижение",
        "контент",
        "реклама",
        "instagram",
        "блогер",
    ],
    "съемка": [
        "съемка",
        "съёмка",
        "фотография",
        "фотограф",
        "фото",
        "видео",
        "видеосъемка",
        "камера",
        "кино",
    ],
    "здоровье": [
        "здоровье",
        "медицина",
        "медицинский",
        "врач",
        "болезнь",
        "питание",
        "спорт",
        "психология",
        "здравоохранение",
    ],
    "фотографии": [
        "фото",
        "фотография",
        "фотограф",
        "съемка",
        "съёмка",
        "камера",
    ],
    "медицина": [
        "медицина",
        "медицинский",
        "здоровье",
        "врач",
        "болезнь",
        "лечение",
        "пациент",
        "здравоохранение",
    ],
}


def fetch_news(db: Session) -> list[News]:
    feed = feedparser.parse(RSS_URL)

    if feed.bozo and not feed.entries:
        raise RuntimeError(
            "Не удалось получить новости из RSS-источника"
        )

    saved_news = []
    seen_urls = set()

    for entry in feed.entries[:30]:
        url = entry.get("link")

        if not url:
            continue

        if url in seen_urls:
            continue

        seen_urls.add(url)

        existing_news = db.scalar(
            select(News).where(News.url == url)
        )

        if existing_news:
            saved_news.append(existing_news)
            continue

        published_at = None

        if entry.get("published_parsed"):
            published_at = datetime.fromtimestamp(
                timegm(entry.published_parsed),
                tz=timezone.utc,
            )

        news = News(
            title=entry.get("title", "Без названия"),
            description=entry.get("summary"),
            source="BBC News Русская служба",
            url=url,
            published_at=published_at,
        )

        db.add(news)
        saved_news.append(news)

    try:
        db.commit()

    except Exception:
        db.rollback()
        raise

    for news in saved_news:
        db.refresh(news)

    return saved_news


def get_personalized_news(
    db: Session,
    user: User,
) -> list[dict]:
    news_list = list(
        db.scalars(
            select(News).order_by(
                News.published_at.desc().nullslast(),
                News.id.desc(),
            )
        ).all()
    )

    feedbacks = list(
        db.scalars(
            select(NewsFeedback).where(
                NewsFeedback.user_id == user.id
            )
        ).all()
    )

    feedback_map = {
        item.news_id: item.is_interesting
        for item in feedbacks
    }

    interests = [
        interest.lower().strip()
        for interest in (user.interests or [])
    ]

    result = []

    for news in news_list:
        score = 0
        reasons = []

        text = (
            f"{news.title} {news.description or ''}"
        ).lower()

        for interest in interests:
            keywords = INTEREST_KEYWORDS.get(
                interest,
                [interest],
            )

            if any(keyword in text for keyword in keywords):
                score += 5
                reasons.append(
                    f"Совпадение с интересом: {interest}"
                )

        if news.id in feedback_map:
            if feedback_map[news.id]:
                score += 3
                reasons.append(
                    "Ранее вы отмечали похожую новость как интересную"
                )
            else:
                score -= 5
                reasons.append(
                    "Вы ранее отмечали эту новость как неинтересную"
                )

        result.append({
            "id": news.id,
            "title": news.title,
            "description": news.description,
            "source": news.source,
            "url": news.url,
            "published_at": news.published_at,
            "reason": (
                "; ".join(reasons)
                if reasons
                else "Новая новость из выбранного источника"
            ),
            "score": score,
        })

    result.sort(
        key=lambda item: (
            item["score"],
            item["published_at"].timestamp()
            if item["published_at"] else 0,
        ),
        reverse=True,
    )

    return result
