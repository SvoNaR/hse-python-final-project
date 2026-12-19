import re
from datetime import date, datetime
from enum import Enum
from pathlib import Path

from pydantic import BaseModel, EmailStr, Field, field_validator


CYRILLIC_NAME = re.compile(r"^[А-ЯЁ][а-яё]+$")
PHONE_RE = re.compile(r"^\+7\d{10}$")


class AppealReason(str, Enum):
    NO_NETWORK = "нет доступа к сети"
    PHONE_BROKEN = "не работает телефон"
    NO_MAIL = "не приходят письма"


class SubscriberAppeal(BaseModel):
    """Обращение абонента (задача 3** — несколько причин)."""

    surname: str = Field(..., description="Фамилия")
    name: str = Field(..., description="Имя")
    birth_date: date
    phone: str
    email: EmailStr
    reasons: list[AppealReason] = Field(..., min_length=1)
    problem_detected_at: datetime

    @field_validator("surname", "name")
    @classmethod
    def cyrillic_capitalized(cls, v: str) -> str:
        v = v.strip()
        if not CYRILLIC_NAME.match(v):
            raise ValueError(
                "нужна кириллица с заглавной буквы, без цифр и спецсимволов"
            )
        return v

    @field_validator("phone")
    @classmethod
    def phone_format(cls, v: str) -> str:
        cleaned = v.replace(" ", "").replace("-", "")
        if not PHONE_RE.match(cleaned):
            raise ValueError("телефон в формате +7XXXXXXXXXX")
        return cleaned

    def to_storage_dict(self) -> dict:
        data = self.model_dump(mode="json")
        data["reasons"] = [r.value for r in self.reasons]
        return data


def default_storage_dir() -> Path:
    base = Path(__file__).resolve().parents[2] / "data" / "appeals"
    base.mkdir(parents=True, exist_ok=True)
    return base