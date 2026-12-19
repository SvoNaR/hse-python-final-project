import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(raw: str) -> str:
    # bcrypt сам обрежет слишком длинные пароли
    return pwd_context.hash(raw)


def verify_password(raw: str, stored: str) -> bool:
    # старые пользователи из дз9 могли остаться с sha256
    if len(stored) == 64 and all(c in "0123456789abcdef" for c in stored):
        salt = "stud_salt_v1"
        legacy = hashlib.sha256((salt + raw).encode()).hexdigest()
        return secrets.compare_digest(legacy, stored)
    return pwd_context.verify(raw, stored)


def new_token() -> str:
    return secrets.token_urlsafe(32)


def utc_now() -> datetime:
    return datetime.now(timezone.utc)