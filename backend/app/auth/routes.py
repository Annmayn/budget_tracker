from fastapi import APIRouter, HTTPException, Response

from app.auth.cookies import SessionToken, clear_session_cookie, set_session_cookie
from app.auth.schemas import SessionCreate, UserCreate, UserRead
from app.auth.service import (
    EmailTakenError,
    WrongCredentialsError,
    authenticate,
    end_session,
    sign_up,
    start_session,
)
from app.db import SessionDep

router = APIRouter()


@router.post("/users", status_code=201)
def create_user(data: UserCreate, session: SessionDep, response: Response) -> UserRead:
    try:
        user = sign_up(session, data)
    except EmailTakenError as error:
        raise HTTPException(409, "Email already registered") from error
    token = start_session(session, user.id)
    session.commit()
    set_session_cookie(response, token)
    return UserRead.model_validate(user, from_attributes=True)


@router.post("/sessions", status_code=201)
def create_session(
    data: SessionCreate, session: SessionDep, response: Response
) -> UserRead:
    try:
        user = authenticate(session, data)
    except WrongCredentialsError as error:
        raise HTTPException(401, "Wrong email or password") from error
    token = start_session(session, user.id)
    session.commit()
    set_session_cookie(response, token)
    return UserRead.model_validate(user, from_attributes=True)


@router.delete("/sessions/current", status_code=204)
def delete_current_session(
    session: SessionDep, response: Response, token: SessionToken = None
) -> None:
    if token is not None:
        end_session(session, token)
        session.commit()
    clear_session_cookie(response)
