
from datetime import date


DAY_MESSAGES = [
    "Сегодня хороший день, чтобы начать что-то новое.",
    "Не торопись. Маленькие шаги тоже ведут к цели.",
    "Удели время себе и тому, что приносит радость.",
    "Попробуй сегодня сделать то, что давно откладывал.",
    "Сосредоточься на главном и не забывай отдыхать.",
    "Сегодня подходящий момент для небольших перемен.",
    "Замечай приятные мелочи — из них складывается день.",
]


def get_day_message(selected_date: date) -> dict:
    message_index = (
        selected_date.toordinal() % len(DAY_MESSAGES)
    )

    return {
        "date": selected_date,
        "message": DAY_MESSAGES[message_index],
        "entertainment_only": True,
    }
