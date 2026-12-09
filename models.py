from datetime import date, datetime
from decimal import Decimal
from typing import List, Optional
from sqlalchemy import (
    Integer, String, Numeric,
    Text, ForeignKey, DateTime, Date, CheckConstraint, func
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import Boolean


class Students(DeclarativeBase):
    pass


class StudentCourse(Students):
    __tablename__ = "students_courses"

    student_id: Mapped[int] = mapped_column(ForeignKey("students.student_id"), primary_key=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.course_id"), primary_key=True)
    enrolled_at: Mapped[datetime] = mapped_column(DateTime, default=func.current_timestamp())


class Course(Students):
    __tablename__ = "courses"

    course_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=0.00)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    students: Mapped[List["Student"]] = relationship(
        secondary="students_courses", back_populates="courses"
    )


class Group(Students):
    __tablename__ = "groups"

    group_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)

    students: Mapped[List["Student"]] = relationship("Student", back_populates="group")


class Student(Students):
    __tablename__ = "students"

    student_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    group_id: Mapped[Optional[int]] = mapped_column(ForeignKey("groups.group_id", ondelete="SET NULL"), nullable=True)
    email: Mapped[str] = mapped_column(String(100), nullable=False)
    age: Mapped[int] = mapped_column(Integer, nullable=False)

    __table_args__ = (
        CheckConstraint("age >= 16", name="check_student_age"),
    )

    group: Mapped[Optional[Group]] = relationship("Group", back_populates="students")
    card: Mapped[Optional["StudentCard"]] = relationship("StudentCard", back_populates="student", cascade="all, delete-orphan")
    courses: Mapped[List[Course]] = relationship(secondary="students_courses", back_populates="students")


class StudentCard(Students):
    __tablename__ = "student_cards"

    card_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    card_number: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    issue_date: Mapped[date] = mapped_column(Date, default=date.today)
    student_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("students.student_id", ondelete="CASCADE"), unique=True, nullable=True
    )

    student: Mapped[Optional[Student]] = relationship("Student", back_populates="card")


class User(Students):
    __tablename__ = "users"
    user_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False)


if __name__ == "__main__":
    from database import engine

    Students.metadata.create_all(engine)
    print("Таблицы готовы.")
