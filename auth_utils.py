from hashlib import sha256
from secrets import compare_digest

from fastapi import Depends, HTTPException, Request
from pwdlib import PasswordHash
from sqlalchemy.orm import Session

import models
from database import get_db

password_hash = PasswordHash.recommended()


def verify_password(password: str, stored_hash: str) -> tuple[bool, str | None]:
    if len(stored_hash) == 64:
        valid = compare_digest(sha256(password.encode()).hexdigest(), stored_hash)
        return valid, password_hash.hash(password) if valid else None
    return password_hash.verify_and_update(password, stored_hash)


def get_current_user(request: Request, db: Session = Depends(get_db)):
    user_id = request.session.get("user_id")
    return db.get(models.User, user_id) if user_id else None


def login_required(user: models.User = Depends(get_current_user)):
    if not user:
        raise HTTPException(status_code=303, headers={"Location": "/login"})
    return user


def admin_required(user: models.User = Depends(login_required)):
    if not user.is_admin:
        raise HTTPException(status_code=403, detail="Требуются права администратора.")
    return user
