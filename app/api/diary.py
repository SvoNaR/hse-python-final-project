from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps_auth import get_current_user, require_writer
from app.db.deps import get_session
from app.models.gradebook import Faculty, PerformanceEntry, Student, StudyGroup
from app.models.user import User
from app.schemas.gradebook import (
    FacultyCreate,
    FacultyRead,
    GroupCreate,
    GroupRead,
    PerformanceCreate,
    PerformanceRead,
    PerformanceUpdate,
    StudentCreate,
    StudentRead,
)
from app.services.cache import cached_get, cached_set
from app.services.forecast import forecast_for_student, students_at_risk

router = APIRouter(
    prefix="/diary",
    tags=["diary"],
    dependencies=[Depends(get_current_user)],
)


@router.get("/faculties/", response_model=list[FacultyRead])
async def list_faculties(session: AsyncSession = Depends(get_session)):
    key = "diary:faculties"
    cached = await cached_get(key)
    if cached:
        return cached
    rows = list((await session.scalars(select(Faculty))).all())
    data = [FacultyRead.model_validate(x).model_dump() for x in rows]
    await cached_set(key, data)
    return rows


@router.post("/faculties/", response_model=FacultyRead, status_code=201)
async def add_faculty(
    body: FacultyCreate,
    session: AsyncSession = Depends(get_session),
    _writer: User = Depends(require_writer),
):
    row = Faculty(name=body.name)
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return row


@router.get("/groups/", response_model=list[GroupRead])
async def list_groups(
    faculty_id: int | None = None,
    session: AsyncSession = Depends(get_session),
):
    q = select(StudyGroup)
    if faculty_id:
        q = q.where(StudyGroup.faculty_id == faculty_id)
    return list((await session.scalars(q)).all())


@router.post("/groups/", response_model=GroupRead, status_code=201)
async def add_group(
    body: GroupCreate,
    session: AsyncSession = Depends(get_session),
    _writer: User = Depends(require_writer),
):
    row = StudyGroup(**body.model_dump())
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return row


@router.get("/students/", response_model=list[StudentRead])
async def list_students(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    group_id: int | None = None,
    session: AsyncSession = Depends(get_session),
):
    q = select(Student).offset(skip).limit(limit)
    if group_id:
        q = q.where(Student.group_id == group_id)
    return list((await session.scalars(q)).all())


@router.post("/students/", response_model=StudentRead, status_code=201)
async def add_student(
    body: StudentCreate,
    session: AsyncSession = Depends(get_session),
    _writer: User = Depends(require_writer),
):
    row = Student(**body.model_dump())
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return row


@router.get("/performance/", response_model=list[PerformanceRead])
async def list_performance(
    student_id: int | None = None,
    session: AsyncSession = Depends(get_session),
):
    q = select(PerformanceEntry)
    if student_id:
        q = q.where(PerformanceEntry.student_id == student_id)
    return list((await session.scalars(q)).all())


@router.post("/performance/", response_model=PerformanceRead, status_code=201)
async def add_performance(
    body: PerformanceCreate,
    session: AsyncSession = Depends(get_session),
    _writer: User = Depends(require_writer),
):
    row = PerformanceEntry(**body.model_dump())
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return row


@router.patch("/performance/{entry_id}/", response_model=PerformanceRead)
async def patch_performance(
    entry_id: int,
    body: PerformanceUpdate,
    session: AsyncSession = Depends(get_session),
    _writer: User = Depends(require_writer),
):
    row = await session.get(PerformanceEntry, entry_id)
    if not row:
        raise HTTPException(404, "нет записи")
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(row, k, v)
    await session.commit()
    await session.refresh(row)
    return row


@router.get("/analytics/forecast/{student_id}/")
async def student_forecast(
    student_id: int, session: AsyncSession = Depends(get_session)
):
    st = await session.get(Student, student_id)
    if not st:
        raise HTTPException(404, "студент не найден")
    return await forecast_for_student(session, student_id)


@router.get("/analytics/at-risk/")
async def at_risk_list(
    faculty: str | None = None,
    course_year: int | None = None,
    session: AsyncSession = Depends(get_session),
):
    return await students_at_risk(session, faculty, course_year)