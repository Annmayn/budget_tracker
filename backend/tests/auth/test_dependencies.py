from datetime import datetime, timedelta

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlmodel import Session, select

from app.auth.dependencies import CurrentUser
from app.auth.models import User, UserSession
from app.auth.service import end_session, start_session
from app.db import utc_now
from app.main import app


@pytest.fixture
def user(session: Session) -> User:
    user = User(name="Asha", email="asha@example.com", password_hash="hash")
    session.add(user)
    session.flush()
    return user


@pytest.fixture
def token(session: Session, user: User) -> str:
    return start_session(session, user.id)


@pytest.fixture
def client(client: TestClient, token: str) -> TestClient:
    """Logged in, with a route that only returns the current user's id."""
    test_app = FastAPI()
    test_app.dependency_overrides = app.dependency_overrides

    @test_app.get("/me")
    def read_me(user: CurrentUser) -> int:
        return user.id

    return TestClient(
        test_app, base_url="https://testserver", cookies={"session": token}
    )


def set_times(session: Session, last_used_at: datetime, expires_at: datetime) -> None:
    user_session = session.exec(select(UserSession)).one()
    user_session.last_used_at = last_used_at
    user_session.expires_at = expires_at
    session.flush()


def read_expiry(session: Session) -> datetime:
    session.expire_all()
    return session.exec(select(UserSession.expires_at)).one()


def test_valid_session_gives_its_user(
    client: TestClient, session: Session, user: User
) -> None:
    other = User(name="Bina", email="bina@example.com", password_hash="hash")
    session.add(other)
    session.flush()
    start_session(session, other.id)

    response = client.get("/me")

    assert response.status_code == 200
    assert response.json() == user.id


@pytest.mark.parametrize("cookies", [{}, {"session": "unknown"}])
def test_missing_or_unknown_session_is_refused(
    client: TestClient, cookies: dict[str, str]
) -> None:
    client.cookies = cookies

    response = client.get("/me")

    assert response.status_code == 401
    assert response.json() == {"detail": "Not logged in"}


def test_logged_out_session_is_refused(
    client: TestClient, session: Session, token: str
) -> None:
    end_session(session, token)

    assert client.get("/me").status_code == 401


def test_expired_session_is_refused_and_not_renewed(
    client: TestClient, session: Session
) -> None:
    expired_at = utc_now() - timedelta(seconds=1)
    set_times(session, utc_now() - timedelta(days=365), expired_at)

    assert client.get("/me").status_code == 401
    assert read_expiry(session) == expired_at


def test_session_renews_for_a_year_once_a_day(
    client: TestClient, session: Session
) -> None:
    now = utc_now()
    set_times(session, now - timedelta(days=1), now + timedelta(days=10))

    first = client.get("/me")
    renewed_expiry = read_expiry(session)
    second = client.get("/me")

    assert first.status_code == second.status_code == 200
    assert "Max-Age=31536000" in first.headers["set-cookie"]
    assert renewed_expiry >= now + timedelta(days=365)
    assert "set-cookie" not in second.headers
    assert read_expiry(session) == renewed_expiry


def test_session_used_within_a_day_is_not_renewed(
    client: TestClient, session: Session
) -> None:
    now = utc_now()
    expires_at = now + timedelta(days=10)
    set_times(session, now - timedelta(hours=23), expires_at)

    response = client.get("/me")

    assert response.status_code == 200
    assert "set-cookie" not in response.headers
    assert read_expiry(session) == expires_at


def test_renewal_leaves_other_sessions_alone(
    client: TestClient, session: Session, user: User
) -> None:
    now = utc_now()
    set_times(session, now - timedelta(days=1), now + timedelta(days=10))
    other = UserSession(
        user_id=user.id,
        token_hash="other",
        last_used_at=now - timedelta(days=1),
        expires_at=now + timedelta(days=10),
    )
    session.add(other)
    session.flush()

    response = client.get("/me")
    session.refresh(other)

    assert "set-cookie" in response.headers
    assert other.expires_at == now + timedelta(days=10)
