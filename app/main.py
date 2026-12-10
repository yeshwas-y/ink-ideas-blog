from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from starlette.middleware.sessions import SessionMiddleware

from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from pathlib import Path
import os

from app.database import engine
from app.limiter import limiter

from app.routes.posts import router as posts_router
from app.routes.auth import router as auth_router

from fastapi import Request
from fastapi.responses import HTMLResponse, JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.templating import Jinja2Templates


BASE_DIR = Path(__file__).resolve().parent

templates = Jinja2Templates(
    directory=BASE_DIR / "templates"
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

@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(
    request: Request,
    exc: StarletteHTTPException
):
    if exc.status_code in (403, 404):
        return templates.TemplateResponse(
            request=request,
            name=f"{exc.status_code}.html",
            context={},
            status_code=exc.status_code
        )

    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )
    
@app.exception_handler(Exception)
async def internal_error_handler(
    request: Request,
    exc: Exception
):
    return templates.TemplateResponse(
        request=request,
        name="500.html",
        context={},
        status_code=500
    )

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
