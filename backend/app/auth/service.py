from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from app.auth.models import User
from app.auth.schemas import UserCreate
from app.auth.security import hash_password
from app.spaces.service import create_space


class EmailTakenError(Exception):
    pass


def sign_up(session: Session, data: UserCreate) -> User:
    user = User(
        name=data.name, email=data.email, password_hash=hash_password(data.password)
    )
    session.add(user)
    try:
        session.flush()
    except IntegrityError as error:
        # Checking first would let two sign-ups at the same moment both pass.
        raise EmailTakenError from error
    create_space(session, user.id, data.space_name, data.main_currency)
    return user
