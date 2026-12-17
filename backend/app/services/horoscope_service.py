
from datetime import date

from app.services.astrology_service import get_zodiac_sign


HOROSCOPE_MESSAGES = [
    "День подходит для спокойного планирования и новых идей.",
    "Обрати внимание на общение: интересный разговор может вдохновить.",
    "Не бойся небольших перемен и пробуй новые подходы.",
    "Сегодня полезно сосредоточиться на личных целях.",
    "Найди время для отдыха и восстановления энергии.",
    "Хороший повод завершить начатые дела.",
    "Прислушайся к себе и не торопись с решениями.",
]


def get_horoscope(
    birth_date: date,
    selected_date: date,
) -> dict:
    zodiac_sign = get_zodiac_sign(birth_date)

    message_index = (
        selected_date.toordinal() + birth_date.month + birth_date.day
    ) % len(HOROSCOPE_MESSAGES)

    return {
        "date": selected_date,
        "zodiac_sign": zodiac_sign,
        "prediction": HOROSCOPE_MESSAGES[message_index],
        "entertainment_only": True,
    }
