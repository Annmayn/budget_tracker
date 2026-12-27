import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, select

from app.auth.models import User
from app.auth.service import start_session
from app.spaces.models import Space, SpaceMember
from app.spaces.service import create_space


def add_user(session: Session, name: str) -> User:
    user = User(name=name, email=f"{name}@example.com", password_hash="hash")
    session.add(user)
    session.flush()
    return user


@pytest.fixture
def user(session: Session) -> User:
    return add_user(session, "asha")


@pytest.fixture
def client(client: TestClient, session: Session, user: User) -> TestClient:
    """Logged in."""
    client.cookies.set("session", start_session(session, user.id))
    return client


def test_list_has_only_the_users_spaces_oldest_first(
    client: TestClient, session: Session, user: User
) -> None:
    home = create_space(session, user.id, "Home", "NPR")
    create_space(session, add_user(session, "bina").id, "Work", "USD")
    trip = create_space(session, user.id, "A trip", "KRW")

    response = client.get("/api/v1/spaces")

    assert response.status_code == 200
    assert response.json() == [
        {"id": home.id, "name": "Home", "main_currency": "NPR"},
        {"id": trip.id, "name": "A trip", "main_currency": "KRW"},
    ]


def test_created_space_belongs_to_the_user(
    client: TestClient, session: Session, user: User
) -> None:
    response = client.post(
        "/api/v1/spaces", json={"name": " Seoul trip ", "main_currency": "KRW"}
    )

    assert response.status_code == 201
    space = session.exec(select(Space)).one()
    assert response.json() == {
        "id": space.id,
        "name": "Seoul trip",
        "main_currency": "KRW",
    }
    assert space.owner_id == user.id
    member = session.exec(select(SpaceMember)).one()
    assert (member.space_id, member.user_id) == (space.id, user.id)


@pytest.mark.parametrize(
    ("field", "value"),
    [("name", "  "), ("name", "a" * 101), ("main_currency", "XYZ")],
)
def test_invalid_space_is_refused(
    client: TestClient, session: Session, field: str, value: str
) -> None:
    body = {"name": "Home", "main_currency": "NPR"} | {field: value}

    response = client.post("/api/v1/spaces", json=body)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", field]
    assert session.exec(select(Space)).all() == []


def test_spaces_need_a_logged_in_user(client: TestClient, session: Session) -> None:
    client.cookies.clear()
    body = {"name": "Home", "main_currency": "NPR"}

    assert client.get("/api/v1/spaces").status_code == 401
    assert client.post("/api/v1/spaces", json=body).status_code == 401
    assert session.exec(select(Space)).all() == []
