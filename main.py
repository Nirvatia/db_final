from os import environ

from fastapi import FastAPI, Request
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from routers import auth, courses, groups, students
from settings import ROOT, required_setting
from views import templates

app = FastAPI(title="Учебный портал")
app.add_middleware(
    SessionMiddleware,
    secret_key=required_setting("SESSION_SECRET"),
    https_only=environ.get("COOKIE_SECURE", "false").lower() == "true",
)
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")
app.include_router(auth.router)
app.include_router(students.router)
app.include_router(groups.router)
app.include_router(courses.router)


FORM_FIELDS = {
    "name": "Проверьте название или имя.",
    "email": "Введите корректный email.",
    "age": "Укажите возраст от 16 лет.",
    "group_id": "Выберите группу из списка.",
    "price": "Укажите цену от 0 до 99 999 999,99 с точностью до копеек.",
    "description": "Сократите описание до 1000 символов.",
    "username": "Укажите логин длиной до 50 символов.",
    "password": "Проверьте длину пароля.",
    "student_id": "Выберите студента из списка.",
    "course_id": "Выберите курс из списка.",
}


@app.exception_handler(RequestValidationError)
async def form_validation_error(request: Request, exc: RequestValidationError):
    if request.method != "POST":
        return await request_validation_exception_handler(request, exc)

    path = request.url.path
    section = path.split("/")[1]
    if path.endswith("/edit") or section in {"login", "register"}:
        back_url = path
    else:
        back_url = "/" + section if section in {"groups", "courses"} else "/"
    fields = dict.fromkeys(
        FORM_FIELDS.get(error["loc"][-1], "Проверьте обязательные поля.")
        for error in exc.errors()
    )
    return templates.TemplateResponse(
        request, "form_error.html", {"fields": fields, "back_url": back_url}, status_code=422
    )
