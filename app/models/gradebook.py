from sqlalchemy import ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Faculty(Base):
    __tablename__ = "faculties"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(64), unique=True, index=True)

    groups: Mapped[list["StudyGroup"]] = relationship(back_populates="faculty")


class StudyGroup(Base):
    __tablename__ = "study_groups"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    number: Mapped[str] = mapped_column(String(16), nullable=False)
    course_year: Mapped[int] = mapped_column(Integer, default=1)
    faculty_id: Mapped[int] = mapped_column(ForeignKey("faculties.id"))

    faculty: Mapped[Faculty] = relationship(back_populates="groups")
    students: Mapped[list["Student"]] = relationship(back_populates="group")


class Student(Base):
    __tablename__ = "students"
    __table_args__ = (UniqueConstraint("last_name", "first_name", "group_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    first_name: Mapped[str] = mapped_column(String(64))
    last_name: Mapped[str] = mapped_column(String(64))
    group_id: Mapped[int] = mapped_column(ForeignKey("study_groups.id"))

    group: Mapped[StudyGroup] = relationship(back_populates="students")
    performances: Mapped[list["PerformanceEntry"]] = relationship(
        back_populates="student"
    )


class PerformanceEntry(Base):
    """Успеваемость по одной дисциплине (таблица из ТЗ итогового проекта)."""

    __tablename__ = "performance_entries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"), index=True)
    subject: Mapped[str] = mapped_column(String(128))
    current_score: Mapped[int] = mapped_column(Integer, default=0)
    pass_score: Mapped[int] = mapped_column(Integer, default=60)
    total_lessons: Mapped[int] = mapped_column(Integer, default=10)
    lessons_left: Mapped[int] = mapped_column(Integer, default=10)

    student: Mapped[Student] = relationship(back_populates="performances")