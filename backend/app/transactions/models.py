import datetime as dt
from decimal import Decimal

from sqlalchemy import CheckConstraint, DateTime, ForeignKeyConstraint, Index
from sqlmodel import Field, SQLModel

from app.db import utc_now


class Transaction(SQLModel, table=True):
    __tablename__ = "transactions"
    __table_args__ = (
        # Both columns, so that the category is always one of the same space.
        ForeignKeyConstraint(
            ["space_id", "category_id"],
            ["categories.space_id", "categories.id"],
            name="transactions_category_fkey",
        ),
        CheckConstraint("amount > 0", name="transactions_amount_check"),
        CheckConstraint("rate_to_main > 0", name="transactions_rate_to_main_check"),
        # For the list of one month.
        Index("ix_transactions_space_id_date", "space_id", "date"),
    )

    id: int | None = Field(default=None, primary_key=True)
    space_id: int = Field(foreign_key="spaces.id")
    created_by: int = Field(foreign_key="users.id")
    category_id: int
    # Always positive. The category's type says whether it is an expense or income.
    amount: Decimal = Field(max_digits=14, decimal_places=2)
    currency: str = Field(max_length=3)
    # 1 unit of currency = this many units of the space's main currency.
    rate_to_main: Decimal = Field(max_digits=18, decimal_places=8)
    date: dt.date
    note: str | None = None
    created_at: dt.datetime = Field(
        default_factory=utc_now, sa_type=DateTime(timezone=True)
    )
