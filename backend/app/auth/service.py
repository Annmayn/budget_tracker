import secrets
from datetime import timedelta

from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, delete, select, update

from app.auth.models import User, UserSession
from app.auth.schemas import SessionCreate, UserCreate
from app.auth.security import hash_password, hash_token, verify_password
from app.db import utc_now
from app.spaces.service import create_space

SESSION_LIFETIME = timedelta(days=365)
RENEWAL_INTERVAL = timedelta(days=1)


class EmailTakenError(Exception):
    pass


class WrongCredentialsError(Exception):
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


def authenticate(session: Session, data: SessionCreate) -> User:
    user = session.exec(select(User).where(User.email == data.email)).one_or_none()
    if user is None:
        # Take as long as a wrong password does, so timing does not reveal which
        # emails are registered.
        hash_password(data.password)
        raise WrongCredentialsError
    if not verify_password(data.password, user.password_hash):
        raise WrongCredentialsError
    return user


def start_session(session: Session, user_id: int) -> str:
    """Returns the token for the cookie. Only its hash is stored."""
    token = secrets.token_urlsafe(32)
    session.add(
        UserSession(
            user_id=user_id,
            token_hash=hash_token(token),
            expires_at=utc_now() + SESSION_LIFETIME,
        )
    )
    session.flush()
    return token


def find_session_user(session: Session, token: str) -> User | None:
    return session.exec(
        select(User)
        .join(UserSession)
        .where(
            UserSession.token_hash == hash_token(token),
            UserSession.expires_at > utc_now(),
        )
    ).one_or_none()


def renew_session(session: Session, token: str) -> bool:
    """Extends the session, at most once a day. Returns whether it did."""
    now = utc_now()
    # One conditional UPDATE, so requests at the same moment renew only once, and a
    # session that was just logged out stays gone.
    result = session.exec(
        update(UserSession)
        .where(
            UserSession.token_hash == hash_token(token),
            UserSession.last_used_at <= now - RENEWAL_INTERVAL,
        )
        .values(last_used_at=now, expires_at=now + SESSION_LIFETIME)
    )
    return result.rowcount == 1


def end_session(session: Session, token: str) -> None:
    session.exec(delete(UserSession).where(UserSession.token_hash == hash_token(token)))
