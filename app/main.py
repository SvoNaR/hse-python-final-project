from fastapi import FastAPI

from app.schemas.calculate import CalculateRequest, CalculateResponse
from app.services.async_math import run_parallel

app = FastAPI(
    title="stud-api",
    description="Смирнов Г.В., М261МБРАПС — дз 3 (async)",
    version="0.1.0",
)


@app.post("/calculate/", response_model=CalculateResponse)
async def calculate_squares(body: CalculateRequest):
  # квадраты считаем параллельно через gather
    results, total_time, parallel_faster = await run_parallel(
        body.numbers, body.delays
    )
    return CalculateResponse(
        results=results,
        total_time=total_time,
        parallel_faster_than_sequential=parallel_faster,
    )