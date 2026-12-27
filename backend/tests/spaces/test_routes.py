from datetime import datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, select

from app.auth.models import User
from app.auth.service import start_session
from app.db import utc_now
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


def test_list_has_the_spaces_the_user_is_a_member_of_oldest_first(
    client: TestClient, session: Session, user: User
) -> None:
    bina = add_user(session, "bina")
    create_space(session, bina.id, "Not a member", "USD")
    shared = create_space(session, bina.id, "Shared", "USD")
    session.add(SpaceMember(space_id=shared.id, user_id=user.id))
    home = create_space(session, user.id, "Home", "NPR")
    # Older than its id suggests, so ordering by id alone would fail.
    home.created_at -= timedelta(days=1)
    session.flush()

    response = client.get("/api/v1/spaces")

    assert response.status_code == 200
    assert response.json() == [
        {"id": home.id, "name": "Home", "main_currency": "NPR", "archived_at": None},
        {
            "id": shared.id,
            "name": "Shared",
            "main_currency": "USD",
            "archived_at": None,
        },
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
        "archived_at": None,
    }
    assert space.owner_id == user.id
    member = session.exec(select(SpaceMember)).one()
    assert (member.space_id, member.user_id) == (space.id, user.id)
    assert client.get("/api/v1/spaces").json() == [response.json()]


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


def test_archived_space_stays_in_the_list_and_can_be_restored(
    client: TestClient, session: Session, user: User
) -> None:
    space = create_space(session, user.id, "Home", "NPR")
    create_space(session, user.id, "Work", "USD")
    before = utc_now()

    archived = client.post(f"/api/v1/spaces/{space.id}/archive")

    assert archived.status_code == 200
    archived_at = datetime.fromisoformat(archived.json()["archived_at"])
    assert before <= archived_at <= utc_now()
    listed = client.get("/api/v1/spaces").json()
    assert listed[0] == archived.json()
    assert listed[1]["archived_at"] is None

    restored = client.post(f"/api/v1/spaces/{space.id}/restore")

    assert restored.status_code == 200
    assert restored.json()["archived_at"] is None
    assert client.get("/api/v1/spaces").json()[0] == restored.json()


def test_archiving_again_keeps_the_first_date(
    client: TestClient, session: Session, user: User
) -> None:
    space = create_space(session, user.id, "Home", "NPR")
    first_date = utc_now() - timedelta(days=3)
    space.archived_at = first_date
    session.flush()

    response = client.post(f"/api/v1/spaces/{space.id}/archive")

    assert datetime.fromisoformat(response.json()["archived_at"]) == first_date


def test_non_member_cannot_archive_or_restore_a_space(
    client: TestClient, session: Session
) -> None:
    bina = add_user(session, "bina")
    active = create_space(session, bina.id, "Work", "USD")
    archived = create_space(session, bina.id, "Old", "USD")
    archived.archived_at = utc_now()
    session.flush()

    archive = client.post(f"/api/v1/spaces/{active.id}/archive")
    restore = client.post(f"/api/v1/spaces/{archived.id}/restore")

    assert archive.status_code == restore.status_code == 404
    session.refresh(active)
    session.refresh(archived)
    assert active.archived_at is None
    assert archived.archived_at is not None


def test_spaces_need_a_logged_in_user(
    client: TestClient, session: Session, user: User
) -> None:
    space = create_space(session, user.id, "Home", "NPR")
    client.cookies.clear()
    body = {"name": "Home", "main_currency": "NPR"}

    assert client.get("/api/v1/spaces").status_code == 401
    assert client.post("/api/v1/spaces", json=body).status_code == 401
    archive = client.post(f"/api/v1/spaces/{space.id}/archive")
    assert archive.status_code == 401
    restore = client.post(f"/api/v1/spaces/{space.id}/restore")
    assert restore.status_code == 401
    session.refresh(space)
    assert space.archived_at is None
    assert session.exec(select(Space)).all() == [space]
