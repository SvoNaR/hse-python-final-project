from pathlib import Path

from app.db.session import async_session
from app.services.student_repository import StudentRepository


async def job_load_csv(csv_path: str) -> None:
    path = Path(csv_path)
    async with async_session() as session:
        repo = StudentRepository(session)
        await repo.load_from_csv(path)


async def job_delete_ids(ids: list[int]) -> None:
    async with async_session() as session:
        repo = StudentRepository(session)
        await repo.delete_by_ids(ids)