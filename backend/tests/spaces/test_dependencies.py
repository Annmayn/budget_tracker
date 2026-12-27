import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlmodel import Session

from app.auth.models import User
from app.auth.service import start_session
from app.main import app
from app.spaces.dependencies import CurrentSpace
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
def other_space(session: Session) -> Space:
    """A space the logged-in user is not a member of."""
    return create_space(session, add_user(session, "bina").id, "Work", "USD")


@pytest.fixture
def client(client: TestClient, session: Session, user: User) -> TestClient:
    """Logged in, with a route that only returns the current space's name."""
    test_app = FastAPI()
    test_app.dependency_overrides = app.dependency_overrides

    @test_app.get("/spaces/{space_id}")
    def read_space(space: CurrentSpace) -> str:
        return space.name

    return TestClient(
        test_app,
        base_url="https://testserver",
        cookies={"session": start_session(session, user.id)},
    )


def test_owner_gets_the_space_in_the_path(
    client: TestClient, session: Session, user: User
) -> None:
    create_space(session, user.id, "Home", "NPR")
    travel = create_space(session, user.id, "Travel", "NPR")

    response = client.get(f"/spaces/{travel.id}")

    assert response.status_code == 200
    assert response.json() == "Travel"


def test_member_who_is_not_the_owner_gets_the_space(
    client: TestClient, session: Session, user: User, other_space: Space
) -> None:
    session.add(SpaceMember(space_id=other_space.id, user_id=user.id))
    session.flush()

    assert client.get(f"/spaces/{other_space.id}").json() == "Work"


def test_non_member_and_missing_space_get_the_same_error(
    client: TestClient, session: Session, user: User, other_space: Space
) -> None:
    create_space(session, user.id, "Home", "NPR")

    for space_id in (other_space.id, 0, 2**31 - 1):
        response = client.get(f"/spaces/{space_id}")

        assert response.status_code == 404
        assert response.json() == {"detail": "Space not found"}


def test_space_needs_a_logged_in_user(client: TestClient, other_space: Space) -> None:
    client.cookies.clear()

    response = client.get(f"/spaces/{other_space.id}")

    assert response.status_code == 401


def test_space_id_too_large_for_the_database_is_invalid(client: TestClient) -> None:
    assert client.get(f"/spaces/{2**31}").status_code == 422
