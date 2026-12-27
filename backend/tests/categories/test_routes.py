import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, delete

from app.auth.models import User
from app.auth.service import start_session
from app.categories.models import Category
from app.categories.service import list_categories
from app.spaces.models import Space
from app.spaces.service import create_space

COFFEE = {"name": "Coffee", "icon": "coffee", "color": "brown", "type": "expense"}


def add_user(session: Session, name: str) -> User:
    user = User(name=name, email=f"{name}@example.com", password_hash="hash")
    session.add(user)
    session.flush()
    return user


@pytest.fixture
def user(session: Session) -> User:
    return add_user(session, "asha")


@pytest.fixture
def space(session: Session, user: User) -> Space:
    return create_space(session, user.id, "Home", "NPR")


@pytest.fixture
def other_space(session: Session) -> Space:
    """A space the logged-in user is not a member of."""
    return create_space(session, add_user(session, "bina").id, "Work", "USD")


@pytest.fixture
def client(client: TestClient, session: Session, user: User) -> TestClient:
    """Logged in."""
    client.cookies.set("session", start_session(session, user.id))
    return client


def url(space: Space) -> str:
    return f"/api/v1/spaces/{space.id}/categories"


def get_names(client: TestClient, space: Space, category_type: str) -> list[str]:
    response = client.get(url(space))
    assert response.status_code == 200
    return [item["name"] for item in response.json() if item["type"] == category_type]


def test_new_space_lists_its_default_categories(
    client: TestClient, space: Space
) -> None:
    listed = client.get(url(space)).json()

    assert [item["type"] for item in listed] == ["expense"] * 8 + ["income"] * 4
    assert listed[0] == {
        "id": listed[0]["id"],
        "name": "Food",
        "icon": "utensils",
        "color": "orange",
        "type": "expense",
    }


def test_added_category_goes_last_in_its_type_and_only_in_that_space(
    client: TestClient, session: Session, user: User, space: Space
) -> None:
    travel = create_space(session, user.id, "Travel", "NPR")

    response = client.post(url(space), json=COFFEE | {"name": " Coffee "})

    assert response.status_code == 201
    assert response.json() == COFFEE | {"id": response.json()["id"]}
    assert response.json() in client.get(url(space)).json()
    assert get_names(client, space, "expense")[-2:] == ["Gifts", "Coffee"]
    assert get_names(client, space, "income")[-1] == "Other"
    assert "Coffee" not in get_names(client, travel, "expense")


def test_position_decides_the_order_and_a_new_category_gets_the_next_one(
    client: TestClient, session: Session, user: User, space: Space
) -> None:
    # A higher position in another space must not count.
    travel = create_space(session, user.id, "Travel", "NPR")
    list_categories(session, travel.id)[0].position = 50
    list_categories(session, space.id)[0].position = 20
    session.flush()

    response = client.post(url(space), json=COFFEE)

    assert session.get_one(Category, response.json()["id"]).position == 21
    names = get_names(client, space, "expense")
    assert (names[0], names[-2:]) == ("Transport", ["Food", "Coffee"])


def test_space_without_categories_can_get_its_first(
    client: TestClient, session: Session, space: Space
) -> None:
    # Spaces older than the categories table have none.
    session.exec(delete(Category))

    assert client.get(url(space)).json() == []
    assert client.post(url(space), json=COFFEE).status_code == 201
    assert get_names(client, space, "expense") == ["Coffee"]


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("name", "  "),
        ("name", "a" * 101),
        ("icon", "unknown"),
        ("color", "red"),
        ("type", "transfer"),
    ],
)
def test_invalid_category_is_refused(
    client: TestClient, space: Space, field: str, value: str
) -> None:
    before = client.get(url(space)).json()

    response = client.post(url(space), json=COFFEE | {field: value})

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", field]
    assert client.get(url(space)).json() == before


def test_non_member_cannot_list_or_add_categories(
    client: TestClient, other_space: Space
) -> None:
    assert client.get(url(other_space)).status_code == 404
    assert client.post(url(other_space), json=COFFEE).status_code == 404


def test_categories_need_a_logged_in_user(client: TestClient, space: Space) -> None:
    client.cookies.clear()

    assert client.get(url(space)).status_code == 401
    assert client.post(url(space), json=COFFEE).status_code == 401
