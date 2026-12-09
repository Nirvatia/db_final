from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from auth_utils import password_hash, verify_password
from database import get_db
from models import User
from views import check_csrf, templates

router = APIRouter(dependencies=[Depends(check_csrf)])


@router.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse(request, "login.html")


@router.post("/login")
def login(
    request: Request,
    username: str = Form(max_length=50),
    password: str = Form(max_length=256),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter_by(username=username.strip()).first()
    if user:
        valid, replacement = verify_password(password, user.password_hash)
    else:
        password_hash.hash(password)
        valid, replacement = False, None

    if not valid:
        return templates.TemplateResponse(request, "login.html", {"error": "Неверный логин или пароль."}, status_code=400)

    if replacement:
        user.password_hash = replacement
        db.commit()

    request.session.clear()
    request.session["user_id"] = user.user_id
    return RedirectResponse("/", status_code=303)


@router.get("/register")
def register_page(request: Request):
    return templates.TemplateResponse(request, "register.html")


@router.post("/register")
def register(
    request: Request,
    username: str = Form(max_length=50),
    password: str = Form(min_length=8, max_length=256),
    db: Session = Depends(get_db),
):
    username = username.strip()
    if not username:
        return templates.TemplateResponse(request, "register.html", {"error": "Укажите логин."}, status_code=400)

    user = User(username=username, password_hash=password_hash.hash(password), is_admin=False)
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return templates.TemplateResponse(request, "register.html", {"error": "Логин уже занят."}, status_code=409)

    request.session.clear()
    request.session["user_id"] = user.user_id
    return RedirectResponse("/", status_code=303)


@router.post("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/login", status_code=303)
