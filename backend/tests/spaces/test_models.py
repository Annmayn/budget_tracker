from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from app.auth.models import User
from app.spaces.models import Space, SpaceMember


def add_user(session: Session) -> User:
    user = User(name="Asha", email="asha@example.com", password_hash="hash")
    session.add(user)
    session.flush()
    return user


def add_space(session: Session, owner_id: int | None, name: str = "Home") -> Space:
    space = Space(owner_id=owner_id, name=name, main_currency="NPR")
    session.add(space)
    session.flush()
    return space


def test_one_user_can_be_in_two_spaces(session: Session) -> None:
    user = add_user(session)
    for name in ("Home", "Work"):
        space = add_space(session, user.id, name)
        session.add(SpaceMember(space_id=space.id, user_id=user.id))
    session.flush()

    names = session.exec(
        select(Space.name)
        .join(SpaceMember)
        .where(SpaceMember.user_id == user.id)
        .order_by(Space.name)
    ).all()

    assert names == ["Home", "Work"]


def test_space_without_an_owner_is_rejected(session: Session) -> None:
    with pytest.raises(IntegrityError, match='null value in column "owner_id"'):
        add_space(session, owner_id=None)


def test_space_owner_must_be_an_existing_user(session: Session) -> None:
    with pytest.raises(IntegrityError, match="spaces_owner_id_fkey"):
        add_space(session, owner_id=0)


def test_user_cannot_join_the_same_space_twice(session: Session) -> None:
    user = add_user(session)
    space = add_space(session, user.id)
    session.add(SpaceMember(space_id=space.id, user_id=user.id))
    session.flush()
    session.expunge_all()

    session.add(SpaceMember(space_id=space.id, user_id=user.id))
    with pytest.raises(IntegrityError, match="space_members_pkey"):
        session.flush()


def test_secondary_rate_keeps_eight_decimal_places(session: Session) -> None:
    space = add_space(session, add_user(session).id)
    space.secondary_rate = Decimal("0.00067123")
    session.flush()
    session.refresh(space)

    assert space.secondary_rate == Decimal("0.00067123")
