import asyncio
import time

from app.schemas.calculate import SquareItem


async def square_with_delay(number: float, delay: float) -> tuple[SquareItem, float]:
    """Считает квадрат числа после паузы delay (сек)."""
    started = time.perf_counter()
    if delay > 0:
        await asyncio.sleep(delay)
    elapsed = time.perf_counter() - started
    item = SquareItem(
        number=number,
        square=number * number,
        delay=delay,
        time=round(elapsed, 2),
    )
    return item, elapsed


async def run_parallel(numbers: list[float], delays: list[float]):
    tasks = [
        square_with_delay(n, d) for n, d in zip(numbers, delays)
    ]
    t0 = time.perf_counter()
    packed = await asyncio.gather(*tasks)
    total = time.perf_counter() - t0
    items = [p[0] for p in packed]
    seq_est = sum(d for d in delays)
    faster = total < seq_est - 0.05
    return items, round(total, 2), faster