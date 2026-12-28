from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, select

from app.auth.models import User
from app.auth.service import start_session
from app.categories.service import list_categories
from app.spaces.models import Space
from app.spaces.service import create_space
from app.transactions.models import Transaction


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
    return f"/api/v1/spaces/{space.id}/transactions"


def lunch(session: Session, space: Space, **changes: object) -> dict[str, object]:
    """A valid request body, in the space's first category."""
    category_id = list_categories(session, space.id)[0].id
    return {
        "category_id": category_id,
        "amount": "10.50",
        "date": "2026-12-27",
        "note": "Lunch",
    } | changes


def test_created_transaction_is_in_the_main_currency(
    client: TestClient, session: Session, user: User, space: Space
) -> None:
    body = lunch(session, space)

    response = client.post(url(space), json=body)

    assert response.status_code == 201
    created = response.json()
    assert created == body | {"id": created["id"], "currency": "NPR"}
    stored = session.get_one(Transaction, created["id"])
    assert stored.space_id == space.id
    assert (stored.created_by, stored.rate_to_main) == (user.id, Decimal(1))


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("amount", 10.5),
        ("amount", 10),
        ("amount", "0"),
        ("amount", "-1"),
        ("amount", "10.500"),
        ("amount", "1e2"),
        ("amount", "1000000000000"),
        ("amount", "NaN"),
        ("amount", ""),
        ("date", "2026-02-30"),
        ("date", 0),
        ("date", "2026-12-27T00:00:00Z"),
        ("note", "a" * 501),
        ("note", "a\x00b"),
        ("category_id", 2**31),
    ],
)
def test_invalid_transaction_is_refused(
    client: TestClient, session: Session, space: Space, field: str, value: object
) -> None:
    response = client.post(url(space), json=lunch(session, space, **{field: value}))

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", field]
    assert session.exec(select(Transaction)).all() == []


@pytest.mark.parametrize("note", [{}, {"note": None}, {"note": "  "}])
def test_missing_or_blank_note_is_stored_as_none(
    client: TestClient, session: Session, space: Space, note: dict[str, str | None]
) -> None:
    body = lunch(session, space)
    del body["note"]

    response = client.post(url(space), json=body | note)

    assert response.status_code == 201
    assert response.json()["note"] is None


def test_category_of_another_space_cannot_be_used(
    client: TestClient, session: Session, user: User, space: Space
) -> None:
    travel = create_space(session, user.id, "Travel", "NPR")

    response = client.post(url(space), json=lunch(session, travel))

    assert response.status_code == 404
    assert response.json() == {"detail": "Category not found"}


def test_non_member_cannot_create_transactions(
    client: TestClient, session: Session, other_space: Space
) -> None:
    response = client.post(url(other_space), json=lunch(session, other_space))

    assert response.status_code == 404
    assert response.json() == {"detail": "Space not found"}
    assert session.exec(select(Transaction)).all() == []


def test_transactions_need_a_logged_in_user(
    client: TestClient, session: Session, space: Space
) -> None:
    client.cookies.clear()

    response = client.post(url(space), json=lunch(session, space))

    assert response.status_code == 401
