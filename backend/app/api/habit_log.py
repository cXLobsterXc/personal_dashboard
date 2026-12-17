
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.database import get_db
from app.models.user import User
from app.schemas.habit_log import (
    HabitLogCreate,
    HabitLogResponse,
)
from app.services import habit_log_service


router = APIRouter(
    prefix="/habits",
    tags=["Habit Logs"],
)


@router.get(
    "/{habit_id}/logs",
    response_model=list[HabitLogResponse],
)
def get_habit_logs(
    habit_id: int,
    start_date: date = Query(...),
    end_date: date = Query(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return habit_log_service.get_habit_logs(
        db=db,
        habit_id=habit_id,
        user_id=current_user.id,
        start_date=start_date,
        end_date=end_date,
    )


@router.post(
    "/{habit_id}/logs",
    response_model=HabitLogResponse,
    status_code=status.HTTP_200_OK,
)
def create_or_update_habit_log(
    habit_id: int,
    data: HabitLogCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if data.habit_id != habit_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ID привычки в адресе и запросе не совпадают",
        )

    return habit_log_service.create_or_update_habit_log(
        db=db,
        habit_id=habit_id,
        user_id=current_user.id,
        log_date=data.log_date,
        is_completed=data.is_completed,
    )
