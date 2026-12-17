
from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.database import get_db
from app.models.user import User
from app.schemas.calendar import CalendarResponse
from app.services.calendar_service import get_calendar


router = APIRouter(
    prefix="/calendar",
    tags=["Calendar"],
)


@router.get("/", response_model=CalendarResponse)
def read_calendar(
    start_date: date,
    end_date: date,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_calendar(
        db=db,
        user_id=current_user.id,
        start_date=start_date,
        end_date=end_date,
    )
