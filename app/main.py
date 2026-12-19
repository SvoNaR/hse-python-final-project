from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI

from app.api.deps_auth import get_current_user
from app.api.appeals import router as appeals_router
from app.api.auth import router as auth_router
from app.api.grades import router as grades_router
from app.core.config import DEFAULT_CSV
from app.db.session import async_session, init_db
from app.schemas.calculate import CalculateRequest, CalculateResponse
from app.services.async_math import run_parallel
from app.services.student_repository import StudentRepository


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    # при первом старте подтянем csv, если таблица пустая
    async with async_session() as session:
        repo = StudentRepository(session)
        from sqlalchemy import func, select
        from app.models.student_record import StudentRecord  # noqa: F401
        from app.models.user import User  # noqa: F401

        cnt = await session.scalar(select(func.count()).select_from(StudentRecord))
        if not cnt and DEFAULT_CSV.exists():
            await repo.load_from_csv(DEFAULT_CSV)
    yield


app = FastAPI(
    title="stud-api",
    description="Смирнов Г.В., М261МБРАПС — дз 3–7",
    version="0.5.0",
    lifespan=lifespan,
)

app.include_router(auth_router)
app.include_router(appeals_router)
app.include_router(grades_router)


@app.post("/calculate/", response_model=CalculateResponse)
async def calculate_squares(
    body: CalculateRequest, _user=Depends(get_current_user)
):
    results, total_time, parallel_faster = await run_parallel(
        body.numbers, body.delays
    )
    return CalculateResponse(
        results=results,
        total_time=total_time,
        parallel_faster_than_sequential=parallel_faster,
    )