from typing import Annotated

from fastapi import Cookie, Response

from app.auth.constants import SESSION_LIFETIME

SESSION_COOKIE = "session"

SessionToken = Annotated[str | None, Cookie(alias=SESSION_COOKIE)]


def set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        SESSION_COOKIE,
        token,
        max_age=int(SESSION_LIFETIME.total_seconds()),
        httponly=True,
        secure=True,
        samesite="lax",
    )


def clear_session_cookie(response: Response) -> None:
    response.delete_cookie(SESSION_COOKIE, httponly=True, secure=True, samesite="lax")
