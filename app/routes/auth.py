from fastapi import APIRouter, Request, Depends, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from pwdlib import PasswordHash
from pathlib import Path

from app.database import get_db
from app.models import User


router = APIRouter()
password_hash = PasswordHash.recommended()

BASE_DIR = Path(__file__).resolve().parent.parent

templates = Jinja2Templates(
    directory=BASE_DIR / "templates"
)


# REGISTRATION PAGE
@router.get("/register")
def register_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="register.html",
        context={}
    )


# REGISTER USER
@router.post("/register")
def register(
    request: Request,
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    username = username.strip()
    email = email.strip().lower()

    if not username or not email or not password:
        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={"error": "All fields are required."},
            status_code=400
        )

    if len(password) < 8:
        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={"error": "Password must contain at least 8 characters."},
            status_code=400
        )

    existing_user = db.query(User).filter(
        (User.username == username) |
        (User.email == email)
    ).first()

    if existing_user:
        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={"error": "Username or email already exists."},
            status_code=400
        )

    user = User(
        username=username,
        email=email,
        hashed_password=password_hash.hash(password)
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    request.session.clear()
    request.session["user_id"] = user.id

    return RedirectResponse("/", status_code=303)


# LOGIN PAGE
@router.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={}
    )


# LOGIN USER
@router.post("/login")
def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.username == username.strip()
    ).first()

    if not user or not password_hash.verify(
        password,
        user.hashed_password
    ):
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={"error": "Invalid username or password."},
            status_code=400
        )

    request.session.clear()
    request.session["user_id"] = user.id

    return RedirectResponse("/", status_code=303)


# LOGOUT USER
@router.post("/logout")
def logout(request: Request):
    request.session.clear()

    return RedirectResponse("/", status_code=303)
