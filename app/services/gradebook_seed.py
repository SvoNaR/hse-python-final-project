import csv
from pathlib import Path

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import DEFAULT_CSV
from app.models.gradebook import Faculty, PerformanceEntry, Student, StudyGroup


async def seed_from_csv(session: AsyncSession, csv_path: Path | None = None) -> None:
    """Перенос students.csv в нормализованные таблицы (один раз)."""
    path = csv_path or DEFAULT_CSV
    if not path.exists():
        return
    already = await session.scalar(select(func.count()).select_from(Student))
    if already:
        return

    group_cache: dict[tuple[str, str], StudyGroup] = {}

    with path.open(encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for line in reader:
            faculty_name = line["Факультет"].strip()
            fac = await session.scalar(
                select(Faculty).where(Faculty.name == faculty_name)
            )
            if not fac:
                fac = Faculty(name=faculty_name)
                session.add(fac)
                await session.flush()

            gkey = (faculty_name, "М261")  # группу в csv нет — ставлю условную
            if gkey not in group_cache:
                grp = StudyGroup(number=gkey[1], course_year=2, faculty_id=fac.id)
                session.add(grp)
                await session.flush()
                group_cache[gkey] = grp
            grp = group_cache[gkey]

            first = line["Имя"].strip()
            last = line["Фамилия"].strip()
            st = await session.scalar(
                select(Student).where(
                    Student.first_name == first,
                    Student.last_name == last,
                    Student.group_id == grp.id,
                )
            )
            if not st:
                st = Student(first_name=first, last_name=last, group_id=grp.id)
                session.add(st)
                await session.flush()

            score = int(line["Оценка"])
            subject = line["Курс"].strip()
            perf = PerformanceEntry(
                student_id=st.id,
                subject=subject,
                current_score=score,
                pass_score=100,
                total_lessons=10,
                lessons_left=max(0, 10 - 5),  # условно половина семестра прошла
            )
            session.add(perf)

    await session.commit()