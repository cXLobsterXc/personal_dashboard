import base64
import hashlib
import hmac
import secrets

from datetime import datetime, timedelta, timezone

from jose import jwt

from app.core.config import settings


# Количество итераций для защиты пароля
PASSWORD_ITERATIONS = 600_000


def hash_password(password: str) -> str:
    """Создаёт безопасный хеш пароля."""

    salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PASSWORD_ITERATIONS,
    )

    salt_encoded = base64.b64encode(salt).decode("utf-8")
    hash_encoded = base64.b64encode(password_hash).decode("utf-8")

    return (
        f"pbkdf2_sha256${PASSWORD_ITERATIONS}"
        f"${salt_encoded}${hash_encoded}"
    )


def verify_password(
    plain_password: str,
    hashed_password: str,
) -> bool:
    """Проверяет соответствие пароля сохранённому хешу."""

    try:
        algorithm, iterations, salt_encoded, hash_encoded = (
            hashed_password.split("$")
        )

        if algorithm != "pbkdf2_sha256":
            return False

        salt = base64.b64decode(salt_encoded)
        expected_hash = base64.b64decode(hash_encoded)

        actual_hash = hashlib.pbkdf2_hmac(
            "sha256",
            plain_password.encode("utf-8"),
            salt,
            int(iterations),
        )

        return hmac.compare_digest(
            actual_hash,
            expected_hash,
        )

    except (ValueError, TypeError):
        return False


def create_access_token(
    user_id: int,
) -> str:
    """Создаёт JWT-токен пользователя."""

    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "exp": expires_at,
    }

    return jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )


def decode_access_token(token: str) -> dict:
    """Проверяет JWT-токен и возвращает его данные."""

    return jwt.decode(
        token,
        settings.SECRET_KEY,
        algorithms=[settings.ALGORITHM],
    )