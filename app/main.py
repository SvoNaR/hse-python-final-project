from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI

from app.api.appeals import router as appeals_router
from app.api.auth import router as auth_router
from app.api.diary import router as diary_router
from app.api.deps_auth import get_current_user
from app.api.grades import router as grades_router
from app.core.config import DEFAULT_CSV
from app.db.session import async_session, init_db
from app.models import gradebook as _gradebook  # noqa: F401
from app.models import refresh_token as _refresh  # noqa: F401
from app.models.student_record import StudentRecord  # noqa: F401
from app.models.user import User  # noqa: F401
from app.schemas.calculate import CalculateRequest, CalculateResponse
from app.services.async_math import run_parallel
from app.services.gradebook_seed import seed_from_csv
from app.services.student_repository import StudentRepository


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    async with async_session() as session:
        from sqlalchemy import func, select

        cnt = await session.scalar(select(func.count()).select_from(StudentRecord))
        if not cnt and DEFAULT_CSV.exists():
            repo = StudentRepository(session)
            await repo.load_from_csv(DEFAULT_CSV)
        await seed_from_csv(session)
    yield


app = FastAPI(
    title="gradebook-api",
    description=(
        "Электронный дневник успеваемости. "
        "Смирнов Григорий Витальевич, М261МБРАПС — итоговый проект 2026"
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(auth_router)
app.include_router(diary_router)
app.include_router(appeals_router)
app.include_router(grades_router)


@app.get("/health/")
async def healthcheck():
    return {"status": "ok"}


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