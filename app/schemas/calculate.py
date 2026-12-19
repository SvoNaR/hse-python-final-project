from pydantic import BaseModel, Field, field_validator


class CalculateRequest(BaseModel):
    """Запрос на расчёт квадратов с задержками."""

    numbers: list[float] = Field(..., min_length=1)
    delays: list[float] = Field(..., min_length=1)

    @field_validator("delays")
    @classmethod
    def delays_same_len(cls, v, info):
        numbers = info.data.get("numbers")
        if numbers is not None and len(v) != len(numbers):
            raise ValueError("списки numbers и delays должны быть одной длины")
        return v


class SquareItem(BaseModel):
    number: float
    square: float
    delay: float
    time: float


class CalculateResponse(BaseModel):
    results: list[SquareItem]
    total_time: float
    parallel_faster_than_sequential: bool