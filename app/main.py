from fastapi import FastAPI

from app.api.appeals import router as appeals_router
from app.schemas.calculate import CalculateRequest, CalculateResponse
from app.services.async_math import run_parallel

app = FastAPI(
    title="stud-api",
    description="Смирнов Г.В., М261МБРАПС — дз 3–4",
    version="0.2.0",
)

app.include_router(appeals_router)


@app.post("/calculate/", response_model=CalculateResponse)
async def calculate_squares(body: CalculateRequest):
    results, total_time, parallel_faster = await run_parallel(
        body.numbers, body.delays
    )
    return CalculateResponse(
        results=results,
        total_time=total_time,
        parallel_faster_than_sequential=parallel_faster,
    )