from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from starlette.middleware.sessions import SessionMiddleware

from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from pathlib import Path
import os

from app.database import engine, Base
from app import models
from app.limiter import limiter

from app.routes.posts import router as posts_router
from app.routes.auth import router as auth_router


BASE_DIR = Path(__file__).resolve().parent


# Create database tables
Base.metadata.create_all(bind=engine)


# Database migration for existing posts
if engine.dialect.name == "sqlite":
    with engine.begin() as connection:
        columns = connection.exec_driver_sql(
            "PRAGMA table_info(posts)"
        ).fetchall()

        column_names = [column[1] for column in columns]

        if "user_id" not in column_names:
            connection.exec_driver_sql(
                "ALTER TABLE posts ADD COLUMN user_id INTEGER REFERENCES users(id)"
            )


# Session configuration
APP_ENV = os.getenv("APP_ENV", "development")
SESSION_SECRET = os.getenv("BLOG_SECRET_KEY")

if APP_ENV == "production" and not SESSION_SECRET:
    raise RuntimeError(
        "BLOG_SECRET_KEY must be configured in production."
    )


# Initialize FastAPI (ONLY ONCE)
app = FastAPI(title="Simple Blog")


# Rate-limit error handler
async def rate_limit_handler(request, exc):
    return JSONResponse(
        status_code=429,
        content={
            "detail": "Too many login attempts. Please try again later."
        }
    )


# Rate limiting configuration
app.state.limiter = limiter

app.add_exception_handler(
    RateLimitExceeded,
    rate_limit_handler
)

app.add_middleware(SlowAPIMiddleware)


# Session middleware
app.add_middleware(
    SessionMiddleware,
    secret_key=SESSION_SECRET or "development-only-change-this-secret",
    same_site="lax",
    https_only=(APP_ENV == "production")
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
