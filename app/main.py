from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.database import engine, Base
from app import models

from app.routes.posts import router as posts_router

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent


# Create database tables if they don't exist
Base.metadata.create_all(bind=engine)

# Add user_id column to existing posts table if missing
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


# Static files
app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static"
)


# Register routes
app.include_router(posts_router)
