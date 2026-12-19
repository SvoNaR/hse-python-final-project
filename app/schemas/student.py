from pydantic import BaseModel, Field


class StudentRecordCreate(BaseModel):
    surname: str = Field(..., max_length=64)
    name: str = Field(..., max_length=64)
    faculty: str
    course_name: str
    score: int = Field(..., ge=0, le=100)


class StudentRecordUpdate(BaseModel):
    surname: str | None = None
    name: str | None = None
    faculty: str | None = None
    course_name: str | None = None
    score: int | None = Field(default=None, ge=0, le=100)


class StudentRecordRead(BaseModel):
    id: int
    surname: str
    name: str
    faculty: str
    course_name: str
    score: int

    model_config = {"from_attributes": True}