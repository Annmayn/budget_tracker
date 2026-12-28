from decimal import Decimal

from sqlmodel import Session

from app.categories.service import get_category
from app.spaces.models import Space
from app.transactions.models import Transaction
from app.transactions.schemas import TransactionCreate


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
