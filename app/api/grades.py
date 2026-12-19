from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps_auth import get_current_user
from app.db.deps import get_session
from app.models.user import User
from app.models.student_record import StudentRecord
from app.schemas.student import (
    StudentRecordCreate,
    StudentRecordRead,
    StudentRecordUpdate,
)
from app.services.student_repository import StudentRepository

router = APIRouter(
    prefix="/grades",
    tags=["grades"],
    dependencies=[Depends(get_current_user)],
)


def repo(session: AsyncSession = Depends(get_session)) -> StudentRepository:
    return StudentRepository(session)


@router.post("/", response_model=StudentRecordRead, status_code=201)
async def create_grade(
    payload: StudentRecordCreate, repository: StudentRepository = Depends(repo)
):
    row = StudentRecord(**payload.model_dump())
    await repository.add_record(row)
    await repository.session.commit()
    await repository.session.refresh(row)
    return row


@router.get("/", response_model=list[StudentRecordRead])
async def list_grades(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    faculty: str | None = None,
    repository: StudentRepository = Depends(repo),
):
    return await repository.list_records(skip=skip, limit=limit, faculty=faculty)


@router.get("/courses/", response_model=list[str])
async def list_courses(repository: StudentRepository = Depends(repo)):
    return await repository.unique_courses()


@router.get("/faculty/{faculty}/average/")
async def faculty_average(faculty: str, repository: StudentRepository = Depends(repo)):
    avg = await repository.avg_score_by_faculty(faculty)
    if avg is None:
        raise HTTPException(404, "нет данных по факультету")
    return {"faculty": faculty, "average": avg}


@router.get("/{record_id}/", response_model=StudentRecordRead)
async def get_grade(record_id: int, repository: StudentRepository = Depends(repo)):
    row = await repository.get(record_id)
    if not row:
        raise HTTPException(404, "запись не найдена")
    return row


@router.patch("/{record_id}/", response_model=StudentRecordRead)
async def update_grade(
    record_id: int,
    payload: StudentRecordUpdate,
    repository: StudentRepository = Depends(repo),
):
    updated = await repository.update_record(
        record_id, **payload.model_dump(exclude_unset=True)
    )
    if not updated:
        raise HTTPException(404, "запись не найдена")
    return updated


@router.delete("/{record_id}/", status_code=204)
async def delete_grade(record_id: int, repository: StudentRepository = Depends(repo)):
    ok = await repository.delete_one(record_id)
    if not ok:
        raise HTTPException(404, "запись не найдена")