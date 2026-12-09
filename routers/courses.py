from decimal import Decimal
from typing import Optional
from fastapi import APIRouter, Request, Depends, Form
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session, selectinload
from sqlalchemy.exc import IntegrityError
import models
from database import get_db
from auth_utils import login_required, admin_required
from views import check_csrf, templates

router = APIRouter(prefix="/courses", dependencies=[Depends(check_csrf)])

@router.get("")
def courses_list(request: Request, error: Optional[str] = None, user: models.User = Depends(login_required), db: Session = Depends(get_db)):
    courses = db.query(models.Course).options(selectinload(models.Course.students)).order_by(models.Course.name).all()
    students = db.query(models.Student).order_by(models.Student.name).all() if user.is_admin else []
    return templates.TemplateResponse(request, "courses.html", {
        "user": user, "courses": courses, "students": students, "error": error, "active_tab": "courses"
    })

@router.post("/add")
def add_course(
    name: str = Form(min_length=1, max_length=20),
    price: Decimal = Form(Decimal("0.00"), ge=0, max_digits=10, decimal_places=2),
    description: Optional[str] = Form(None, max_length=1000),
    user: models.User = Depends(admin_required),
    db: Session = Depends(get_db)
):
    try:
        db.add(models.Course(name=name, price=price, description=description))
        db.commit()
    except IntegrityError:
        db.rollback()
        return RedirectResponse(url="/courses?error=Такой+курс+уже+есть", status_code=303)
    return RedirectResponse(url="/courses", status_code=303)

@router.post("/enroll")
def enroll_student(student_id: int = Form(...), course_id: int = Form(...), user: models.User = Depends(admin_required), db: Session = Depends(get_db)):
    student = db.query(models.Student).filter(models.Student.student_id == student_id).first()
    course = db.query(models.Course).filter(models.Course.course_id == course_id).first()
    if student and course and course not in student.courses:
        student.courses.append(course)
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            return RedirectResponse(url="/courses?error=Не+удалось+записать+студента", status_code=303)
    return RedirectResponse(url="/courses", status_code=303)

@router.post("/{course_id}/delete")
def delete_course(course_id: int, user: models.User = Depends(admin_required), db: Session = Depends(get_db)):
    course = db.query(models.Course).filter(models.Course.course_id == course_id).first()
    if course:
        db.delete(course)
        db.commit()
    return RedirectResponse(url="/courses", status_code=303)

@router.get("/{course_id}/edit")
def edit_course_page(course_id: int, request: Request, user: models.User = Depends(admin_required), db: Session = Depends(get_db)):
    course = db.query(models.Course).filter(models.Course.course_id == course_id).first()
    if not course:
        return RedirectResponse(url="/courses?error=Курс+не+найден", status_code=303)
    return templates.TemplateResponse(request, "edit_course.html", {
        "user": user, "course": course, "active_tab": "courses"
    })

@router.post("/{course_id}/edit")
def edit_course(
    course_id: int,
    name: str = Form(min_length=1, max_length=20),
    price: Decimal = Form(Decimal("0.00"), ge=0, max_digits=10, decimal_places=2),
    description: Optional[str] = Form(None, max_length=1000),
    user: models.User = Depends(admin_required),
    db: Session = Depends(get_db)
):
    course = db.query(models.Course).filter(models.Course.course_id == course_id).first()
    if course:
        try:
            course.name = name
            course.price = price
            course.description = description
            db.commit()
        except IntegrityError:
            db.rollback()
            return RedirectResponse(url="/courses?error=Курс+с+таким+названием+уже+есть", status_code=303)
    return RedirectResponse(url="/courses", status_code=303)
