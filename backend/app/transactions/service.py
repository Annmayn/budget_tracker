from calendar import monthrange
from collections.abc import Sequence
from datetime import date
from decimal import Decimal

from sqlmodel import Session, col, select

from app.categories.service import get_category
from app.spaces.models import Space
from app.transactions.exceptions import (
    FractionNotAllowedError,
    TransactionNotFoundError,
)
from app.transactions.models import Transaction
from app.transactions.schemas import TransactionCreate, TransactionUpdate


def check_decimals(amount: Decimal, currency: str) -> None:
    if currency == "KRW" and amount % 1 != 0:
        raise FractionNotAllowedError


def list_transactions(
    session: Session, space_id: int, month: date
) -> Sequence[Transaction]:
    """Those of the month that starts on the given day, newest first."""
    last_day = month.replace(day=monthrange(month.year, month.month)[1])
    return session.exec(
        select(Transaction)
        .where(
            Transaction.space_id == space_id,
            Transaction.date >= month,
            Transaction.date <= last_day,
        )
        .order_by(col(Transaction.date).desc(), col(Transaction.id).desc())
    ).all()


def create_transaction(
    session: Session, space: Space, user_id: int, data: TransactionCreate
) -> Transaction:
    check_decimals(data.amount, space.main_currency)
    category = get_category(session, space.id, data.category_id)
    transaction = Transaction(
        space_id=space.id,
        created_by=user_id,
        category_id=category.id,
        amount=data.amount,
        currency=space.main_currency,
        rate_to_main=Decimal(1),
        date=data.date,
        note=data.note or None,
    )
    session.add(transaction)
    session.flush()
    return transaction


def get_transaction(
    session: Session, space_id: int, transaction_id: int
) -> Transaction:
    # Locked, so that an edit cannot fail halfway because of a delete.
    transaction = session.exec(
        select(Transaction)
        .where(Transaction.id == transaction_id, Transaction.space_id == space_id)
        .with_for_update()
    ).one_or_none()
    if transaction is None:
        raise TransactionNotFoundError
    return transaction


def update_transaction(
    session: Session, space_id: int, transaction_id: int, data: TransactionUpdate
) -> Transaction:
    transaction = get_transaction(session, space_id, transaction_id)
    check_decimals(data.amount, transaction.currency)
    transaction.category_id = get_category(session, space_id, data.category_id).id
    transaction.amount = data.amount
    transaction.date = data.date
    transaction.note = data.note or None
    session.add(transaction)
    session.flush()
    return transaction


def delete_transaction(session: Session, space_id: int, transaction_id: int) -> None:
    session.delete(get_transaction(session, space_id, transaction_id))
    session.flush()
