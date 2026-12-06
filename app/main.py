from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from app.database import engine, Base
from app import models

from app.routes.posts import router as posts_router
from app.routes.auth import router as auth_router

from pathlib import Path
import os


BASE_DIR = Path(__file__).resolve().parent


# Create database tables
Base.metadata.create_all(bind=engine)


# Database migration for existing posts
with engine.begin() as connection:

    columns = connection.exec_driver_sql(
        "PRAGMA table_info(posts)"
    ).fetchall()

    column_names = [column[1] for column in columns]

    if "user_id" not in column_names:
        connection.exec_driver_sql(
            "ALTER TABLE posts ADD COLUMN user_id INTEGER REFERENCES users(id)"
        )


# Initialize FastAPI
app = FastAPI(title="Simple Blog")


# Session configuration
app.add_middleware(
    SessionMiddleware,
    secret_key=os.environ.get(
        "BLOG_SECRET_KEY",
        "development-only-change-this-secret"
    ),
    same_site="lax",
    https_only=False
)


# Static files
app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static"
)


# Register routes
app.include_router(posts_router)
app.include_router(auth_router)
