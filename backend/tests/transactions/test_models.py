from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from app.auth.models import User
from app.categories.service import list_categories
from app.spaces.models import Space
from app.spaces.service import create_space
from app.transactions.models import Transaction


@pytest.fixture
def space(session: Session) -> Space:
    user = User(name="Asha", email="asha@example.com", password_hash="hash")
    session.add(user)
    session.flush()
    return create_space(session, user.id, "Home", "NPR")


def add_transaction(
    session: Session,
    space: Space,
    category_space: Space,
    amount: str = "10.50",
    rate_to_main: str = "1",
) -> Transaction:
    transaction = Transaction(
        space_id=space.id,
        created_by=space.owner_id,
        category_id=list_categories(session, category_space.id)[0].id,
        amount=Decimal(amount),
        currency="NPR",
        rate_to_main=Decimal(rate_to_main),
        date=date(2026, 12, 27),
    )
    session.add(transaction)
    session.flush()
    return transaction


@pytest.mark.parametrize("amount", ["10.50", "0.01", "999999999999.99"])
def test_amount_is_stored_exactly(session: Session, space: Space, amount: str) -> None:
    transaction = add_transaction(session, space, space, amount=amount)
    session.refresh(transaction)

    assert isinstance(transaction.amount, Decimal)
    assert str(transaction.amount) == amount


@pytest.mark.parametrize("amount", ["0", "-10.50"])
def test_amount_must_be_above_zero(session: Session, space: Space, amount: str) -> None:
    with pytest.raises(IntegrityError, match="transactions_amount_check"):
        add_transaction(session, space, space, amount=amount)


def test_rate_must_be_above_zero(session: Session, space: Space) -> None:
    with pytest.raises(IntegrityError, match="transactions_rate_to_main_check"):
        add_transaction(session, space, space, rate_to_main="0")


def test_category_must_be_one_of_the_same_space(session: Session, space: Space) -> None:
    travel = create_space(session, space.owner_id, "Travel", "NPR")

    with pytest.raises(IntegrityError, match="transactions_category_fkey"):
        add_transaction(session, space, travel)
