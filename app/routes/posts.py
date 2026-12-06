from fastapi import APIRouter, Request, Depends, Form, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from sqlalchemy.orm import Session
from sqlalchemy import or_

from datetime import datetime
from pathlib import Path

from app.database import get_db
from app.models import Post


router = APIRouter()

BASE_DIR = Path(__file__).resolve().parent.parent

templates = Jinja2Templates(
    directory=BASE_DIR / "templates"
)


# HOME PAGE: Display all posts
@router.get("/")
def home(
    request: Request,
    q: str = "",
    db: Session = Depends(get_db)
):
    query = db.query(Post)

    if q.strip():
        query = query.filter(
            or_(
                Post.title.ilike(f"%{q}%"),
                Post.content.ilike(f"%{q}%")
            )
        )

    posts = query.order_by(Post.id.desc()).all()

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "posts": posts,
            "q": q
        }
    )


# CREATE PAGE
@router.get("/posts/new")
def new_post(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="post_form.html",
        context={
            "post": None,
            "page_title": "Write a post"
        }
    )


# CREATE POST
@router.post("/posts")
def create_post(
    title: str = Form(...),
    content: str = Form(...),
    author: str = Form("Admin"),
    db: Session = Depends(get_db)
):

    if not title.strip() or not content.strip():
        raise HTTPException(
            status_code=400,
            detail="Title and content are required."
        )

    post = Post(
        title=title.strip(),
        content=content.strip(),
        author=author.strip() or "Admin",
        created_at=datetime.now().strftime("%B %d, %Y")
    )

    db.add(post)
    db.commit()

    return RedirectResponse("/", status_code=303)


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
        context={"post": post}
    )


# EDIT PAGE
@router.get("/posts/{post_id}/edit")
def edit_post(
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
        name="post_form.html",
        context={
            "post": post,
            "page_title": "Edit post"
        }
    )


# UPDATE POST
@router.post("/posts/{post_id}/edit")
def update_post(
    post_id: int,
    title: str = Form(...),
    content: str = Form(...),
    author: str = Form("Admin"),
    db: Session = Depends(get_db)
):

    post = db.get(Post, post_id)

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    if not title.strip() or not content.strip():
        raise HTTPException(
            status_code=400,
            detail="Title and content are required."
        )

    post.title = title.strip()
    post.content = content.strip()
    post.author = author.strip() or "Admin"

    db.commit()

    return RedirectResponse(
        f"/posts/{post_id}",
        status_code=303
    )


# DELETE POST
@router.post("/posts/{post_id}/delete")
def delete_post(
    post_id: int,
    db: Session = Depends(get_db)
):

    post = db.get(Post, post_id)

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    db.delete(post)
    db.commit()

    return RedirectResponse("/", status_code=303)
