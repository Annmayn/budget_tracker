from fastapi import APIRouter, HTTPException

from app.auth.schemas import UserCreate, UserRead
from app.auth.service import EmailTakenError, sign_up
from app.db import SessionDep

router = APIRouter()


@router.post("/users", status_code=201)
def create_user(data: UserCreate, session: SessionDep) -> UserRead:
    try:
        user = sign_up(session, data)
    except EmailTakenError as error:
        raise HTTPException(409, "Email already registered") from error
    session.commit()
    return UserRead.model_validate(user, from_attributes=True)
