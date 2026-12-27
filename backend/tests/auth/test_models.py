from datetime import timedelta

import pytest
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from app.auth.models import User, UserSession
from app.db import utc_now


def add_user(session: Session, email: str = "asha@example.com") -> User:
    user = User(name="Asha", email=email, password_hash="hash")
    session.add(user)
    session.flush()
    return user


def make_user_session(user_id: int | None, token_hash: str) -> UserSession:
    return UserSession(
        user_id=user_id,
        token_hash=token_hash,
        expires_at=utc_now() + timedelta(days=365),
    )


def test_timestamps_keep_their_timezone(session: Session) -> None:
    user = add_user(session)
    created_at = user.created_at
    session.refresh(user)

    assert user.created_at.tzinfo is not None
    assert user.created_at == created_at


def test_two_users_cannot_share_an_email(session: Session) -> None:
    add_user(session)

    with pytest.raises(IntegrityError, match="users_email_key"):
        add_user(session)


def test_two_sessions_cannot_share_a_token_hash(session: Session) -> None:
    user = add_user(session)
    session.add(make_user_session(user.id, "same"))
    session.flush()

    session.add(make_user_session(user.id, "same"))
    with pytest.raises(IntegrityError, match="sessions_token_hash_key"):
        session.flush()


def test_session_needs_an_existing_user(session: Session) -> None:
    session.add(make_user_session(0, "token"))

    with pytest.raises(IntegrityError, match="sessions_user_id_fkey"):
        session.flush()
