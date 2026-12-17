
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.auth import router as auth_router
from app.api.habit import router as habit_router
from app.api.habit_log import router as habit_log_router
from app.api.profile import router as profile_router
from app.api.calendar import router as calendar_router
from app.api.day import router as day_router
from app.api.horoscope import router as horoscope_router
from app.api.tarot import router as tarot_router
from app.api.dice import router as dice_router
from app.api.news import router as news_router
from app.api.news_feedback import router as news_feedback_router


app = FastAPI(
    title="Personal Dashboard API",
    description="Личный календарь, привычки и новости",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth_router)
app.include_router(profile_router)
app.include_router(habit_router)
app.include_router(habit_log_router)
app.include_router(calendar_router)
app.include_router(day_router)
app.include_router(horoscope_router)
app.include_router(tarot_router)
app.include_router(dice_router)
app.include_router(news_router)
app.include_router(news_feedback_router)


@app.get("/")
def root():
    return {
        "message": "Personal Dashboard API is running!"
    }


@app.get("/health")
def health():
    return {
        "status": "ok"
    }
