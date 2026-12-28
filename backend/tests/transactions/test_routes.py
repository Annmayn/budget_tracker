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


def get_month(client: TestClient, space: Space, month: str) -> list[dict[str, object]]:
    response = client.get(url(space), params={"month": month})
    assert response.status_code == 200
    return response.json()


def test_created_transaction_is_in_the_main_currency_and_only_in_its_space(
    client: TestClient, session: Session, user: User, space: Space
) -> None:
    travel = create_space(session, user.id, "Travel", "NPR")
    body = lunch(session, space)

    response = client.post(url(space), json=body)

    assert response.status_code == 201
    created = response.json()
    assert created == body | {"id": created["id"], "currency": "NPR"}
    assert get_month(client, space, "2026-12") == [created]
    assert get_month(client, travel, "2026-12") == []
    stored = session.get_one(Transaction, created["id"])
    assert (stored.created_by, stored.rate_to_main) == (user.id, Decimal(1))


def test_month_has_its_first_and_last_day_with_the_newest_first(
    client: TestClient, session: Session, space: Space
) -> None:
    days = ["2028-02-29", "2028-03-01", "2028-02-01", "2028-01-31", "2028-02-29"]
    ids = [
        client.post(url(space), json=lunch(session, space, date=day)).json()["id"]
        for day in days
    ]

    listed = get_month(client, space, "2028-02")

    assert [item["id"] for item in listed] == [ids[4], ids[0], ids[2]]


def test_last_month_that_a_date_can_have_can_be_listed(
    client: TestClient, space: Space
) -> None:
    assert get_month(client, space, "9999-12") == []


@pytest.mark.parametrize(
    "month", [None, "", "2026", "2026-1", "2026-13", "0000-01", "december"]
)
def test_missing_or_invalid_month_is_refused(
    client: TestClient, space: Space, month: str | None
) -> None:
    params = {} if month is None else {"month": month}

    response = client.get(url(space), params=params)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["query", "month"]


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


def test_krw_amounts_cannot_have_a_fraction(
    client: TestClient, session: Session, user: User
) -> None:
    seoul = create_space(session, user.id, "Seoul", "KRW")

    refused = client.post(url(seoul), json=lunch(session, seoul, amount="1000.50"))
    accepted = client.post(url(seoul), json=lunch(session, seoul, amount="1000"))

    assert refused.status_code == 422
    assert refused.json() == {"detail": "Amounts in this currency cannot have decimals"}
    # Every currency is returned with two decimals.
    assert accepted.json()["amount"] == "1000.00"
    assert get_month(client, seoul, "2026-12") == [accepted.json()]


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


def test_non_member_cannot_list_or_create_transactions(
    client: TestClient, session: Session, other_space: Space
) -> None:
    listed = client.get(url(other_space), params={"month": "2026-12"})
    created = client.post(url(other_space), json=lunch(session, other_space))

    assert listed.status_code == created.status_code == 404
    assert listed.json() == created.json() == {"detail": "Space not found"}
    assert session.exec(select(Transaction)).all() == []


def test_transactions_need_a_logged_in_user(
    client: TestClient, session: Session, space: Space
) -> None:
    client.cookies.clear()

    listed = client.get(url(space), params={"month": "2026-12"})
    created = client.post(url(space), json=lunch(session, space))

    assert listed.status_code == created.status_code == 401


def add_lunch(
    client: TestClient, session: Session, space: Space, **changes: object
) -> dict[str, object]:
    response = client.post(url(space), json=lunch(session, space, **changes))
    assert response.status_code == 201
    return response.json()


def test_edit_changes_every_field_and_can_move_to_another_month(
    client: TestClient, session: Session, space: Space
) -> None:
    created = add_lunch(client, session, space)
    other = add_lunch(client, session, space)
    changes = {
        # An income category: the edit can correct the type too.
        "category_id": list_categories(session, space.id)[-1].id,
        "amount": "99.99",
        "date": "2026-11-30",
        "note": "Refund",
    }

    response = client.put(f"{url(space)}/{created['id']}", json=changes)

    assert response.status_code == 200
    assert response.json() == created | changes
    assert get_month(client, space, "2026-11") == [response.json()]
    assert get_month(client, space, "2026-12") == [other]


def test_edit_without_a_note_clears_it(
    client: TestClient, session: Session, space: Space
) -> None:
    created = add_lunch(client, session, space)
    body = lunch(session, space)
    del body["note"]

    response = client.put(f"{url(space)}/{created['id']}", json=body)

    assert response.json() == created | {"note": None}


def test_invalid_edit_is_refused(
    client: TestClient, session: Session, user: User
) -> None:
    seoul = create_space(session, user.id, "Seoul", "KRW")
    travel = create_space(session, user.id, "Travel", "KRW")
    created = add_lunch(client, session, seoul, amount="1000")
    foreign_category = list_categories(session, travel.id)[0].id

    for changes, status_code in (
        ({"amount": "0"}, 422),
        ({"amount": "1000.50"}, 422),
        ({"date": "2026-02-30"}, 422),
        ({"category_id": foreign_category}, 404),
    ):
        body = lunch(session, seoul, amount="2000") | changes
        response = client.put(f"{url(seoul)}/{created['id']}", json=body)

        assert response.status_code == status_code
    assert get_month(client, seoul, "2026-12") == [created]


def test_deleted_transaction_is_gone(
    client: TestClient, session: Session, space: Space
) -> None:
    created = add_lunch(client, session, space)
    other = add_lunch(client, session, space)

    response = client.delete(f"{url(space)}/{created['id']}")

    assert response.status_code == 204
    assert get_month(client, space, "2026-12") == [other]
    again = client.delete(f"{url(space)}/{created['id']}")
    assert again.status_code == 404
    assert again.json() == {"detail": "Transaction not found"}


def test_transaction_of_another_space_cannot_be_edited_or_deleted(
    client: TestClient, session: Session, user: User, space: Space
) -> None:
    travel = create_space(session, user.id, "Travel", "NPR")
    created = add_lunch(client, session, travel)
    path = f"{url(space)}/{created['id']}"

    edit = client.put(path, json=lunch(session, space, amount="1"))
    delete = client.delete(path)

    assert edit.status_code == delete.status_code == 404
    assert edit.json() == delete.json() == {"detail": "Transaction not found"}
    assert get_month(client, travel, "2026-12") == [created]


def test_transaction_id_too_large_for_the_database_is_invalid(
    client: TestClient, space: Space
) -> None:
    assert client.delete(f"{url(space)}/{2**31}").status_code == 422


def test_only_logged_in_members_can_edit_or_delete(
    client: TestClient, session: Session, other_space: Space
) -> None:
    # Added by its owner, who is then replaced by the user who is not a member.
    own_token = client.cookies["session"]
    client.cookies.set("session", start_session(session, other_space.owner_id))
    created = add_lunch(client, session, other_space)
    path = f"{url(other_space)}/{created['id']}"
    body = lunch(session, other_space, amount="1")

    client.cookies.set("session", own_token)
    assert client.put(path, json=body).json() == {"detail": "Space not found"}
    assert client.delete(path).status_code == 404
    client.cookies.clear()
    assert client.put(path, json=body).status_code == 401
    assert client.delete(path).status_code == 401

    assert str(session.get_one(Transaction, created["id"]).amount) == "10.50"
