from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps_auth import get_current_user, require_writer
from app.models.user import User
from app.db.deps import get_session
from app.models.student_record import StudentRecord
from app.schemas.student import (
    StudentRecordCreate,
    StudentRecordRead,
    StudentRecordUpdate,
)
from app.services.background_jobs import job_delete_ids, job_load_csv
from app.services.cache import cached_get, cached_set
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
    payload: StudentRecordCreate,
    repository: StudentRepository = Depends(repo),
    _w: User = Depends(require_writer),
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
    key = f"grades:list:{skip}:{limit}:{faculty}"
    hit = await cached_get(key)
    if hit is not None:
        return hit
    data = await repository.list_records(skip=skip, limit=limit, faculty=faculty)
    payload = [StudentRecordRead.model_validate(x).model_dump() for x in data]
    await cached_set(key, payload)
    return data


@router.get("/courses/", response_model=list[str])
async def list_courses(repository: StudentRepository = Depends(repo)):
    key = "grades:courses"
    hit = await cached_get(key)
    if hit is not None:
        return hit
    data = await repository.unique_courses()
    await cached_set(key, data)
    return data


@router.get("/faculty/{faculty}/average/")
async def faculty_average(faculty: str, repository: StudentRepository = Depends(repo)):
    key = f"grades:avg:{faculty}"
    hit = await cached_get(key)
    if hit is not None:
        return hit
    avg = await repository.avg_score_by_faculty(faculty)
    if avg is None:
        raise HTTPException(404, "нет данных по факультету")
    result = {"faculty": faculty, "average": avg}
    await cached_set(key, result)
    return result


class CsvImportBody(BaseModel):
    csv_path: str


class DeleteListBody(BaseModel):
    ids: list[int]


@router.post("/tasks/import-csv/", status_code=202)
async def import_csv_background(
    body: CsvImportBody,
    bg: BackgroundTasks,
):
    bg.add_task(job_load_csv, body.csv_path)
    return {"detail": "импорт запущен в фоне"}


@router.post("/tasks/delete-list/", status_code=202)
async def delete_list_background(body: DeleteListBody, bg: BackgroundTasks):
    bg.add_task(job_delete_ids, body.ids)
    return {"detail": "удаление поставлено в очередь"}


@router.get("/{record_id}/", response_model=StudentRecordRead)
async def get_grade(record_id: int, repository: StudentRepository = Depends(repo)):
    key = f"grades:one:{record_id}"
    hit = await cached_get(key)
    if hit is not None:
        return hit
    row = await repository.get(record_id)
    if not row:
        raise HTTPException(404, "запись не найдена")
    await cached_set(key, StudentRecordRead.model_validate(row).model_dump())
    return row


@router.patch("/{record_id}/", response_model=StudentRecordRead)
async def update_grade(
    record_id: int,
    payload: StudentRecordUpdate,
    repository: StudentRepository = Depends(repo),
    _w: User = Depends(require_writer),
):
    updated = await repository.update_record(
        record_id, **payload.model_dump(exclude_unset=True)
    )
    if not updated:
        raise HTTPException(404, "запись не найдена")
    return updated


@router.delete("/{record_id}/", status_code=204)
async def delete_grade(
    record_id: int,
    repository: StudentRepository = Depends(repo),
    _w: User = Depends(require_writer),
):
    ok = await repository.delete_one(record_id)
    if not ok:
        raise HTTPException(404, "запись не найдена")