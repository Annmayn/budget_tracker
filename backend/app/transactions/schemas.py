import datetime as dt
import re
from decimal import Decimal
from typing import Annotated

from pydantic import (
    BaseModel,
    BeforeValidator,
    Field,
    StringConstraints,
    field_serializer,
)

from app.spaces.schemas import Currency


def written_as(pattern: str, example: str) -> BeforeValidator:
    """Refuses the other forms Pydantic reads, such as numbers, "1e2" or timestamps."""

    def check(value: object) -> object:
        if not isinstance(value, str) or not re.fullmatch(pattern, value):
            raise ValueError(f"Must be a string like {example}")
        return value

    return BeforeValidator(check)


Amount = Annotated[
    Decimal,
    Field(gt=0, max_digits=14, decimal_places=2),
    written_as(r"[0-9]+(\.[0-9]{1,2})?", "10.50"),
]

Day = Annotated[dt.date, written_as(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", "2026-12-27")]

# Ids are Postgres integers. A number outside their range would make the query fail.
DatabaseId = Annotated[int, Field(ge=1, le=2**31 - 1)]

# Postgres cannot store NUL characters, so the pattern refuses them.
Note = Annotated[
    str,
    StringConstraints(strip_whitespace=True, max_length=500, pattern=r"^[^\x00]*$"),
]


class TransactionCreate(BaseModel):
    """Has no currency: it is always the space's main one."""

    category_id: DatabaseId
    amount: Amount
    date: Day
    note: Note | None = None


class TransactionUpdate(TransactionCreate):
    """Replaces every field, so a note that is left out is cleared."""


class TransactionRead(BaseModel):
    id: int
    category_id: int
    amount: Decimal
    currency: Currency
    date: dt.date
    note: str | None

    @field_serializer("amount")
    def format_amount(self, amount: Decimal) -> str:
        # The column always has two decimals.
        return f"{amount:.0f}" if self.currency == "KRW" else f"{amount:.2f}"
