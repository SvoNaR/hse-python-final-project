from pydantic import BaseModel, Field


class FacultyCreate(BaseModel):
    name: str = Field(..., max_length=64)


class FacultyRead(BaseModel):
    id: int
    name: str

    model_config = {"from_attributes": True}


class GroupCreate(BaseModel):
    number: str
    course_year: int = Field(ge=1, le=6)
    faculty_id: int


class GroupRead(BaseModel):
    id: int
    number: str
    course_year: int
    faculty_id: int

    model_config = {"from_attributes": True}


class StudentCreate(BaseModel):
    first_name: str
    last_name: str
    group_id: int


class StudentRead(BaseModel):
    id: int
    first_name: str
    last_name: str
    group_id: int

    model_config = {"from_attributes": True}


class PerformanceCreate(BaseModel):
    student_id: int
    subject: str
    current_score: int = Field(ge=0, le=200)
    pass_score: int = Field(default=100, ge=0, le=200)
    total_lessons: int = Field(default=10, ge=1)
    lessons_left: int = Field(default=10, ge=0)


class PerformanceRead(BaseModel):
    id: int
    student_id: int
    subject: str
    current_score: int
    pass_score: int
    total_lessons: int
    lessons_left: int

    model_config = {"from_attributes": True}


class PerformanceUpdate(BaseModel):
    current_score: int | None = Field(default=None, ge=0, le=200)
    pass_score: int | None = Field(default=None, ge=0, le=200)
    lessons_left: int | None = Field(default=None, ge=0)