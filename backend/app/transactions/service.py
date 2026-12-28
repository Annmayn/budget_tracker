from calendar import monthrange
from collections.abc import Sequence
from datetime import date
from decimal import Decimal

from sqlmodel import Session, col, select

from app.categories.service import get_category
from app.spaces.models import Space
from app.transactions.models import Transaction
from app.transactions.schemas import TransactionCreate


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
