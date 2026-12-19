import csv
from pathlib import Path

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.student_record import StudentRecord


class StudentRepository:
    """INSERT/SELECT для таблицы оценок (дз 6)."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def add_record(self, row: StudentRecord) -> StudentRecord:
        self.session.add(row)
        await self.session.flush()
        return row

    async def load_from_csv(self, csv_path: Path) -> int:
        count = 0
        with csv_path.open(encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            for line in reader:
                rec = StudentRecord(
                    surname=line["Фамилия"].strip(),
                    name=line["Имя"].strip(),
                    faculty=line["Факультет"].strip(),
                    course_name=line["Курс"].strip(),
                    score=int(line["Оценка"]),
                )
                await self.add_record(rec)
                count += 1
        await self.session.commit()
        return count

    async def by_faculty(self, faculty: str) -> list[StudentRecord]:
        q = select(StudentRecord).where(StudentRecord.faculty == faculty)
        res = await self.session.execute(q)
        return list(res.scalars().all())

    async def unique_courses(self) -> list[str]:
        q = select(StudentRecord.course_name).distinct()
        res = await self.session.execute(q)
        return [row[0] for row in res.all()]

    async def weak_on_course(self, course: str, threshold: int = 30) -> list[StudentRecord]:
        q = (
            select(StudentRecord)
            .where(StudentRecord.course_name == course)
            .where(StudentRecord.score < threshold)
        )
        res = await self.session.execute(q)
        return list(res.scalars().all())

    async def avg_score_by_faculty(self, faculty: str) -> float | None:
        q = select(func.avg(StudentRecord.score)).where(
            StudentRecord.faculty == faculty
        )
        res = await self.session.execute(q)
        val = res.scalar()
        if val is None:
            return None
        return round(float(val), 2)

    async def delete_by_ids(self, ids: list[int]) -> int:
        if not ids:
            return 0
        q = delete(StudentRecord).where(StudentRecord.id.in_(ids))
        res = await self.session.execute(q)
        await self.session.commit()
        return res.rowcount or 0

    async def get(self, record_id: int) -> StudentRecord | None:
        return await self.session.get(StudentRecord, record_id)

    async def list_records(
        self, skip: int = 0, limit: int = 50, faculty: str | None = None
    ) -> list[StudentRecord]:
        q = select(StudentRecord).offset(skip).limit(limit)
        if faculty:
            q = q.where(StudentRecord.faculty == faculty)
        res = await self.session.execute(q)
        return list(res.scalars().all())

    async def update_record(
        self, record_id: int, **fields
    ) -> StudentRecord | None:
        obj = await self.get(record_id)
        if not obj:
            return None
        for key, val in fields.items():
            if val is not None:
                setattr(obj, key, val)
        await self.session.commit()
        await self.session.refresh(obj)
        return obj

    async def delete_one(self, record_id: int) -> bool:
        obj = await self.get(record_id)
        if not obj:
            return False
        await self.session.delete(obj)
        await self.session.commit()
        return True