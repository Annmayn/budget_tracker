import hashlib
from datetime import timedelta
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, select

from app.auth.models import UserSession
from app.auth.security import hash_token
from app.db import utc_now

SIGN_UP = {
    "name": "Asha",
    "email": "asha@example.com",
    "password": "correct horse",
    "space_name": "Home",
    "main_currency": "NPR",
}
LOGIN = {"email": SIGN_UP["email"], "password": SIGN_UP["password"]}


@pytest.fixture(autouse=True)
def user_id(client: TestClient) -> int:
    """Signs a user up, which leaves the client logged in."""
    return client.post("/api/v1/users", json=SIGN_UP).json()["id"]


def stored_token_hashes(session: Session) -> set[str]:
    return set(session.exec(select(UserSession.token_hash)).all())


def test_sign_up_logs_the_user_in(client: TestClient, session: Session) -> None:
    assert stored_token_hashes(session) == {hash_token(client.cookies["session"])}


def test_login_starts_a_session_that_lasts_a_year(
    client: TestClient, session: Session, user_id: int
) -> None:
    response = client.post("/api/v1/sessions", json=LOGIN)

    assert response.status_code == 201
    assert response.json() == {"id": user_id, "name": "Asha", "email": LOGIN["email"]}
    token = response.cookies["session"]
    user_session = session.exec(
        select(UserSession).where(UserSession.token_hash == hash_token(token))
    ).one()
    assert user_session.user_id == user_id
    lifetime = user_session.expires_at - utc_now()
    assert timedelta(days=364) < lifetime <= timedelta(days=365)


@pytest.mark.parametrize(
    ("path", "body"),
    [
        ("/api/v1/users", SIGN_UP | {"email": "bina@example.com"}),
        ("/api/v1/sessions", LOGIN),
    ],
)
def test_session_cookie_is_protected_and_lasts_a_year(
    client: TestClient, path: str, body: dict[str, str]
) -> None:
    response = client.post(path, json=body)

    _, *attributes = response.headers["set-cookie"].split("; ")
    assert set(attributes) == {
        "HttpOnly",
        "Secure",
        "SameSite=lax",
        "Path=/",
        "Max-Age=31536000",
    }


def test_login_ignores_the_letter_case_of_the_email(client: TestClient) -> None:
    response = client.post(
        "/api/v1/sessions", json=LOGIN | {"email": "Asha@Example.com"}
    )

    assert response.status_code == 201


@pytest.mark.parametrize(
    "wrong", [{"password": "wrong"}, {"email": "bina@example.com"}]
)
def test_wrong_password_and_unknown_email_cannot_be_told_apart(
    client: TestClient,
    session: Session,
    monkeypatch: pytest.MonkeyPatch,
    wrong: dict[str, str],
) -> None:
    before = stored_token_hashes(session)
    # Hashing takes nearly all the time, so equal work means equal timing.
    scrypt = Mock(wraps=hashlib.scrypt)
    monkeypatch.setattr(hashlib, "scrypt", scrypt)

    response = client.post("/api/v1/sessions", json=LOGIN | wrong)

    assert response.status_code == 401
    assert response.json() == {"detail": "Wrong email or password"}
    assert scrypt.call_count == 1
    assert "set-cookie" not in response.headers
    assert stored_token_hashes(session) == before


def test_logout_deletes_only_the_current_session(
    client: TestClient, session: Session
) -> None:
    other_device = client.cookies["session"]
    client.post("/api/v1/sessions", json=LOGIN)

    response = client.delete("/api/v1/sessions/current")

    assert response.status_code == 204
    assert "session" not in client.cookies
    assert stored_token_hashes(session) == {hash_token(other_device)}


@pytest.mark.parametrize("cookies", [{}, {"session": "unknown"}])
def test_logout_without_a_valid_session_still_clears_the_cookie(
    client: TestClient, cookies: dict[str, str]
) -> None:
    client.cookies = cookies

    response = client.delete("/api/v1/sessions/current")

    assert response.status_code == 204
    assert 'session=""' in response.headers["set-cookie"]
    assert "Max-Age=0" in response.headers["set-cookie"]
