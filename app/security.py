import secrets
import hmac

from fastapi import HTTPException, Request


def get_csrf_token(request: Request) -> str:
    """Get or create a CSRF token for the current session."""

    token = request.session.get("csrf_token")

    if not token:
        token = secrets.token_urlsafe(32)
        request.session["csrf_token"] = token

    return token


def verify_csrf_token(request: Request, submitted_token: str):
    """Verify that a submitted CSRF token matches the session token."""

    session_token = request.session.get("csrf_token")

    if (
        not session_token
        or not submitted_token
        or not hmac.compare_digest(session_token, submitted_token)
    ):
        raise HTTPException(
            status_code=403,
            detail="Invalid or missing CSRF token."
        )
