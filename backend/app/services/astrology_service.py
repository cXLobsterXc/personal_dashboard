
from datetime import date


ZODIAC_BOUNDARIES = [
    ((1, 20), "Водолей"),
    ((2, 19), "Рыбы"),
    ((3, 21), "Овен"),
    ((4, 20), "Телец"),
    ((5, 21), "Близнецы"),
    ((6, 21), "Рак"),
    ((7, 23), "Лев"),
    ((8, 23), "Дева"),
    ((9, 23), "Весы"),
    ((10, 23), "Скорпион"),
    ((11, 22), "Стрелец"),
    ((12, 22), "Козерог"),
]


def calculate_age(birth_date: date) -> int:
    today = date.today()

    age = today.year - birth_date.year

    if (today.month, today.day) < (
        birth_date.month,
        birth_date.day,
    ):
        age -= 1

    return age


def get_zodiac_sign(birth_date: date) -> str:
    current_date = (birth_date.month, birth_date.day)

    for boundary, sign in reversed(ZODIAC_BOUNDARIES):
        if current_date >= boundary:
            return sign

    return "Козерог"
