import json

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from app.auth.models import User
from app.spaces import service as spaces_service
from app.spaces.models import Space, SpaceMember

SIGN_UP = {
    "name": "Asha",
    "email": "asha@example.com",
    "password": "correct horse",
    "space_name": "Home",
    "main_currency": "NPR",
}


def test_sign_up_creates_the_user_their_space_and_the_membership(
    client: TestClient, session: Session
) -> None:
    response = client.post("/api/v1/users", json=SIGN_UP)

    assert response.status_code == 201
    user = session.exec(select(User)).one()
    assert response.json() == {
        "id": user.id,
        "name": "Asha",
        "email": "asha@example.com",
    }
    space = session.exec(select(Space)).one()
    assert (space.owner_id, space.name, space.main_currency) == (user.id, "Home", "NPR")
    member = session.exec(select(SpaceMember)).one()
    assert (member.space_id, member.user_id) == (space.id, user.id)


def test_sign_up_stores_only_a_salted_hash_of_the_password(
    client: TestClient, session: Session
) -> None:
    client.post("/api/v1/users", json=SIGN_UP)
    client.post("/api/v1/users", json=SIGN_UP | {"email": "bina@example.com"})

    hashes = session.exec(select(User.password_hash)).all()

    assert len(set(hashes)) == 2
    assert all(value.startswith("scrypt$") for value in hashes)
    assert not any(SIGN_UP["password"] in value for value in hashes)


def test_failed_sign_up_leaves_nothing_behind(
    client: TestClient, session: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The last of the three inserts fails: user 0 does not exist.
    def broken_member(space_id: int, user_id: int) -> SpaceMember:
        return SpaceMember(space_id=space_id, user_id=0)

    monkeypatch.setattr(spaces_service, "SpaceMember", broken_member)

    with pytest.raises(IntegrityError, match="space_members_user_id_fkey"):
        client.post("/api/v1/users", json=SIGN_UP)

    assert session.exec(select(User)).all() == []
    assert session.exec(select(Space)).all() == []


def test_email_can_be_registered_only_once_in_any_letter_case(
    client: TestClient,
) -> None:
    client.post("/api/v1/users", json=SIGN_UP)

    response = client.post(
        "/api/v1/users", json=SIGN_UP | {"email": " Asha@Example.com "}
    )

    assert response.status_code == 409
    assert response.json() == {"detail": "Email already registered"}


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("name", "  "),
        ("name", "As\x00ha"),
        ("name", "a" * 101),
        ("name", "\ud800"),
        ("email", "asha"),
        ("email", "asha@example"),
        ("email", "a" * 243 + "@example.com"),
        ("password", "short"),
        ("password", "a" * 129),
        ("space_name", ""),
        ("main_currency", "XYZ"),
    ],
)
def test_invalid_sign_up_is_refused(
    client: TestClient, session: Session, field: str, value: str
) -> None:
    # json.dumps escapes the lone surrogate, which the client's own encoder cannot.
    response = client.post(
        "/api/v1/users",
        content=json.dumps(SIGN_UP | {field: value}),
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", field]
    assert session.exec(select(User)).all() == []


def test_validation_errors_do_not_repeat_the_password(client: TestClient) -> None:
    # Without a name, the default error would include the whole body.
    body = {key: value for key, value in SIGN_UP.items() if key != "name"}

    response = client.post("/api/v1/users", json=body)

    assert response.status_code == 422
    assert SIGN_UP["password"] not in response.text
