from fastapi import APIRouter, Request, Depends, Form, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import or_
from pathlib import Path
from datetime import datetime

from app.database import get_db
from app.models import Post, User
from app.security import get_csrf_token, verify_csrf_token

router = APIRouter()

BASE_DIR = Path(__file__).resolve().parent.parent

templates = Jinja2Templates(
    directory=BASE_DIR / "templates"
)


# Check the currently logged-in user
def get_current_user(request: Request, db: Session):

    user_id = request.session.get("user_id")

    if not user_id:
        return None

    return db.get(User, user_id)

# HOME PAGE WITH PAGINATION
@router.get("/")
def home(
    request: Request,
    q: str = "",
    page: int = 1,
    db: Session = Depends(get_db)
):
    per_page = 6
    page = max(1, page)

    query = db.query(Post)

    if q.strip():
        query = query.filter(
            or_(
                Post.title.ilike(f"%{q}%"),
                Post.content.ilike(f"%{q}%")
            )
        )

    total_posts = query.count()

    total_pages = max(
        1,
        (total_posts + per_page - 1) // per_page
    )

    page = min(page, total_pages)

    posts = (
        query
        .order_by(Post.id.desc())
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "posts": posts,
            "q": q,
            "page": page,
            "total_pages": total_pages
        }
    )


# CREATE PAGE
@router.get("/posts/new")
def new_post(
    request: Request,
    db: Session = Depends(get_db)
):
    user = get_current_user(request, db)

    if not user:
        return RedirectResponse("/login", status_code=303)

    return templates.TemplateResponse(
        request=request,
        name="post_form.html",
        context={
            "post": None,
            "page_title": "Write a post",
            "csrf_token": get_csrf_token(request)
        }
    )


# CREATE POST
@router.post("/posts")
def create_post(
    request: Request,
    title: str = Form(...),
    content: str = Form(...),
    db: Session = Depends(get_db),
    csrf_token: str = Form(...)
):

    verify_csrf_token(request, csrf_token)
    
    user = get_current_user(request, db)

    if not user:
        return RedirectResponse("/login", status_code=303)

    if not title.strip() or not content.strip():
        raise HTTPException(
            status_code=400,
            detail="Title and content are required."
        )

    post = Post(
        title=title.strip(),
        content=content.strip(),
        author=user.username,
        created_at=datetime.now().strftime("%B %d, %Y"),
        user_id=user.id
    )

    db.add(post)
    db.commit()

    return RedirectResponse("/", status_code=303)

# USER DASHBOARD
@router.get("/dashboard")
def dashboard(
    request: Request,
    db: Session = Depends(get_db)
):
    user = get_current_user(request, db)

    if not user:
        return RedirectResponse("/login", status_code=303)

    posts = (
        db.query(Post)
        .filter(Post.user_id == user.id)
        .order_by(Post.id.desc())
        .all()
    )

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "posts": posts,
            "user": user
        }
    )

# VIEW SINGLE POST
@router.get("/posts/{post_id}")
def post_detail(
    request: Request,
    post_id: int,
    db: Session = Depends(get_db)
):
    post = db.get(Post, post_id)

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    return templates.TemplateResponse(
        request=request,
        name="detail.html",
        context={
            "post": post,
            "current_user": get_current_user(request, db)
        }
    )


# EDIT PAGE
@router.get("/posts/{post_id}/edit")
def edit_post(
    request: Request,
    post_id: int,
    db: Session = Depends(get_db),
):
    user = get_current_user(request, db)

    if not user:
        return RedirectResponse("/login", status_code=303)

    post = db.get(Post, post_id)

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    if post.user_id != user.id:
        raise HTTPException(
            status_code=403,
            detail="You cannot edit another user's post."
        )

    return templates.TemplateResponse(
        request=request,
        name="post_form.html",
        context={
            "post": post,
            "page_title": "Edit post",
            "csrf_token": get_csrf_token(request)
        }
    )


# UPDATE POST
@router.post("/posts/{post_id}/edit")
def update_post(
    request: Request,
    post_id: int,
    title: str = Form(...),
    content: str = Form(...),
    db: Session = Depends(get_db),
    csrf_token: str = Form()
):

    verify_csrf_token(request, csrf_token)
    
    user = get_current_user(request, db)

    if not user:
        return RedirectResponse("/login", status_code=303)

    post = db.get(Post, post_id)

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    if post.user_id != user.id:
        raise HTTPException(
            status_code=403,
            detail="You cannot edit another user's post."
        )

    if not title.strip() or not content.strip():
        raise HTTPException(
            status_code=400,
            detail="Title and content are required."
        )

    post.title = title.strip()
    post.content = content.strip()

    db.commit()

    return RedirectResponse(
        f"/posts/{post_id}",
        status_code=303
    )


# DELETE POST
@router.post("/posts/{post_id}/delete")
def delete_post(
    request: Request,
    post_id: int,
    db: Session = Depends(get_db),
    csrf_token: str = Form(...)
):

    verify_csrf_token(request, csrf_token)
    
    user = get_current_user(request, db)

    if not user:
        return RedirectResponse("/login", status_code=303)

    post = db.get(Post, post_id)

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    if post.user_id != user.id:
        raise HTTPException(
            status_code=403,
            detail="You cannot delete another user's post."
        )

    db.delete(post)
    db.commit()

    return RedirectResponse("/", status_code=303)
