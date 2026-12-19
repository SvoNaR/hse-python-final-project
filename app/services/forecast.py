from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.gradebook import PerformanceEntry, Student, StudyGroup


def subject_risk(entry: PerformanceEntry) -> bool:
    """Правило из ТЗ: если осталось lessons_left занятий, нужно набрать пропорцию."""
    done = entry.total_lessons - entry.lessons_left
    if done <= 0:
        return False
    # ожидаемый минимум к текущему моменту
    expected = (entry.pass_score / entry.total_lessons) * done
    return entry.current_score < expected


async def forecast_for_student(session: AsyncSession, student_id: int) -> dict:
    rows = await session.scalars(
        select(PerformanceEntry).where(PerformanceEntry.student_id == student_id)
    )
    risky = []
    for item in rows.all():
        if subject_risk(item):
            risky.append(item.subject)
    return {"student_id": student_id, "risk_subjects": risky}


async def students_at_risk(
    session: AsyncSession,
    faculty_name: str | None = None,
    course_year: int | None = None,
) -> list[dict]:
    q = (
        select(Student)
        .options(
            selectinload(Student.performances),
            selectinload(Student.group).selectinload(StudyGroup.faculty),
        )
    )
    res = await session.execute(q)
    out = []
    for st in res.scalars().all():
        if faculty_name and st.group.faculty.name != faculty_name:
            continue
        if course_year and st.group.course_year != course_year:
            continue
        bad = [p.subject for p in st.performances if subject_risk(p)]
        if bad:
            out.append(
                {
                    "student_id": st.id,
                    "full_name": f"{st.last_name} {st.first_name}",
                    "group": st.group.number,
                    "risk_subjects": bad,
                }
            )
    return out