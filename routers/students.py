import uuid
from typing import Optional
from fastapi import APIRouter, Request, Depends, Form
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session, selectinload
from sqlalchemy.exc import IntegrityError
import models
from database import get_db
from auth_utils import login_required, admin_required
from views import check_csrf, templates

router = APIRouter(dependencies=[Depends(check_csrf)])


@router.get("/")
def students_list(
        request: Request,
        group_id: Optional[str] = None,
        error: Optional[str] = None,
        user: models.User = Depends(login_required),
        db: Session = Depends(get_db)
):
    query = db.query(models.Student).options(
        selectinload(models.Student.group),
        selectinload(models.Student.card),
        selectinload(models.Student.courses),
    ).order_by(models.Student.name)
    selected_group = int(group_id) if group_id and group_id.isascii() and group_id.isdecimal() and len(group_id) <= 10 else None
    if selected_group:
        query = query.filter(models.Student.group_id == selected_group)

    students = query.all()
    groups = db.query(models.Group).order_by(models.Group.name).all()
    return templates.TemplateResponse(request, "students.html", {
        "user": user,
        "students": students,
        "groups": groups,
        "selected_group": selected_group,
        "error": error,
        "active_tab": "students"
    })

@router.post("/students/add")
def add_student(
        name: str = Form(min_length=1, max_length=100),
        email: str = Form(max_length=100, pattern=r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'),
        age: int = Form(ge=16, le=2147483647),
        group_id: Optional[str] = Form(None, pattern=r'^[0-9]{0,10}$'),
        user: models.User = Depends(admin_required),
        db: Session = Depends(get_db)
):
    g_id = int(group_id) if group_id else None
    try:
        db.add(models.Student(name=name, email=email, age=age, group_id=g_id))
        db.commit()
    except IntegrityError:
        db.rollback()
        return RedirectResponse(url="/?error=Ошибка+БД:+проверьте+возраст+(>=16)+и+Email", status_code=303)
    return RedirectResponse(url="/", status_code=303)

@router.post("/students/{student_id}/issue-card")
def issue_card(student_id: int, user: models.User = Depends(admin_required), db: Session = Depends(get_db)):
    student = db.query(models.Student).filter(models.Student.student_id == student_id).first()
    if student and not student.card:
        card_num = f"ST-{uuid.uuid4().hex[:8].upper()}"
        db.add(models.StudentCard(card_number=card_num, student_id=student.student_id))
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            return RedirectResponse(url="/?error=Не+удалось+выдать+студенческий+билет", status_code=303)
    return RedirectResponse(url="/", status_code=303)

@router.post("/students/{student_id}/delete")
def delete_student(student_id: int, user: models.User = Depends(admin_required), db: Session = Depends(get_db)):
    student = db.query(models.Student).filter(models.Student.student_id == student_id).first()
    if student:
        db.delete(student)
        db.commit()
    return RedirectResponse(url="/", status_code=303)

@router.get("/students/{student_id}/edit")
def edit_student_page(
    student_id: int,
    request: Request,
    user: models.User = Depends(admin_required),
    db: Session = Depends(get_db)
):
    student = db.query(models.Student).filter(models.Student.student_id == student_id).first()
    if not student:
        return RedirectResponse(url="/?error=Студент+не+найден", status_code=303)
    groups = db.query(models.Group).order_by(models.Group.name).all()
    return templates.TemplateResponse(request, "edit_student.html", {
        "user": user,
        "student": student,
        "groups": groups,
        "active_tab": "students"
    })

@router.post("/students/{student_id}/edit")
def edit_student(
    student_id: int,
    name: str = Form(min_length=1, max_length=100),
    email: str = Form(max_length=100, pattern=r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'),
    age: int = Form(ge=16, le=2147483647),
    group_id: Optional[str] = Form(None, pattern=r'^[0-9]{0,10}$'),
    user: models.User = Depends(admin_required),
    db: Session = Depends(get_db)
):
    student = db.query(models.Student).filter(models.Student.student_id == student_id).first()
    if student:
        try:
            student.name = name
            student.email = email
            student.age = age
            student.group_id = int(group_id) if group_id else None
            db.commit()
        except IntegrityError:
            db.rollback()
            return RedirectResponse(url="/?error=Ошибка+БД+при+обновлении:+проверьте+возраст+(>=16)+и+Email", status_code=303)
    return RedirectResponse(url="/", status_code=303)
