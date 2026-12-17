from fastapi import APIRouter, Depends

from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.dice import DiceResponse
from app.services.dice_service import roll_dice


router = APIRouter(
    prefix="/dice",
    tags=["Dice"],
)


@router.post("/roll", response_model=DiceResponse)
def read_dice_result(
    current_user: User = Depends(get_current_user),
):
    return roll_dice()