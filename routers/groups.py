from typing import Optional
from fastapi import APIRouter, Request, Depends, Form
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session, selectinload
from sqlalchemy.exc import IntegrityError
import models
from database import get_db
from auth_utils import login_required, admin_required
from views import check_csrf, templates

router = APIRouter(prefix="/groups", dependencies=[Depends(check_csrf)])

@router.get("")
def groups_list(request: Request, error: Optional[str] = None, user: models.User = Depends(login_required), db: Session = Depends(get_db)):
    groups = db.query(models.Group).options(selectinload(models.Group.students)).order_by(models.Group.name).all()
    return templates.TemplateResponse(request, "groups.html", {
        "user": user, "groups": groups, "error": error, "active_tab": "groups"
    })

@router.post("/add")
def add_group(name: str = Form(min_length=1, max_length=50), user: models.User = Depends(admin_required), db: Session = Depends(get_db)):
    try:
        db.add(models.Group(name=name))
        db.commit()
    except IntegrityError:
        db.rollback()
        return RedirectResponse(url="/groups?error=Группа+уже+существует", status_code=303)
    return RedirectResponse(url="/groups", status_code=303)

@router.post("/{group_id}/delete")
def delete_group(group_id: int, user: models.User = Depends(admin_required), db: Session = Depends(get_db)):
    group = db.query(models.Group).filter(models.Group.group_id == group_id).first()
    if group:
        db.delete(group)
        db.commit()
    return RedirectResponse(url="/groups", status_code=303)

@router.get("/{group_id}/edit")
def edit_group_page(group_id: int, request: Request, user: models.User = Depends(admin_required), db: Session = Depends(get_db)):
    group = db.query(models.Group).filter(models.Group.group_id == group_id).first()
    if not group:
        return RedirectResponse(url="/groups?error=Группа+не+найдена", status_code=303)
    return templates.TemplateResponse(request, "edit_group.html", {
        "user": user, "group": group, "active_tab": "groups"
    })

@router.post("/{group_id}/edit")
def edit_group(group_id: int, name: str = Form(min_length=1, max_length=50), user: models.User = Depends(admin_required), db: Session = Depends(get_db)):
    group = db.query(models.Group).filter(models.Group.group_id == group_id).first()
    if group:
        try:
            group.name = name
            db.commit()
        except IntegrityError:
            db.rollback()
            return RedirectResponse(url="/groups?error=Группа+с+таким+названием+уже+существует", status_code=303)
    return RedirectResponse(url="/groups", status_code=303)

