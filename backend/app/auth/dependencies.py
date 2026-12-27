from typing import Annotated

from fastapi import Depends, Response

from app.auth.cookies import SessionToken, set_session_cookie
from app.auth.exceptions import NotLoggedInError
from app.auth.models import User
from app.auth.service import find_session_user, renew_session
from app.db import SessionDep


def current_user(
    session: SessionDep, response: Response, token: SessionToken = None
) -> User:
    user = find_session_user(session, token) if token is not None else None
    if user is None:
        raise NotLoggedInError
    if renew_session(session, token):
        # Committed here, because routes that only read never commit.
        session.commit()
        # The browser's copy has to last as long as the renewed session.
        set_session_cookie(response, token)
    return user


CurrentUser = Annotated[User, Depends(current_user)]
