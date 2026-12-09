from secrets import compare_digest, token_urlsafe

from fastapi import HTTPException, Request
from fastapi.templating import Jinja2Templates

from settings import ROOT


def template_context(request: Request) -> dict:
    token = request.session.get("csrf_token")
    if token is None:
        token = token_urlsafe(32)
        request.session["csrf_token"] = token
    return {"csrf_token": token}


async def check_csrf(request: Request) -> None:
    if request.method != "POST":
        return
    token = request.session.get("csrf_token")
    provided = (await request.form()).get("csrf_token")
    if not token or not isinstance(provided, str) or not compare_digest(provided.encode(), token.encode()):
        raise HTTPException(403, "Форма устарела. Обновите страницу и повторите действие.")


templates = Jinja2Templates(directory=ROOT / "templates", context_processors=[template_context])
