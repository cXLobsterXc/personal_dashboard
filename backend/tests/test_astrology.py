
from datetime import date

from app.services.astrology_service import (
    calculate_age,
    get_zodiac_sign,
)


def test_calculate_age():
    birth_date = date(2000, 5, 15)

    age = calculate_age(birth_date)

    assert age >= 26


def test_get_zodiac_sign_aries():
    birth_date = date(2000, 3, 25)

    assert get_zodiac_sign(birth_date) == "Овен"


def test_get_zodiac_sign_taurus():
    birth_date = date(2000, 5, 15)

    assert get_zodiac_sign(birth_date) == "Телец"


def test_get_zodiac_sign_capricorn():
    birth_date = date(2000, 1, 10)

    assert get_zodiac_sign(birth_date) == "Козерог"
