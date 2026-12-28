import datetime as dt
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, BeforeValidator, Field, StringConstraints

from app.spaces.schemas import Currency


def require_string(value: object) -> object:
    # A JSON number may already have lost digits by the time it is read.
    if not isinstance(value, str):
        # Pydantic only reports a ValueError. A TypeError would be a 500.
        raise ValueError("Send the amount as a string")  # noqa: TRY004
    return value


Amount = Annotated[
    Decimal,
    Field(gt=0, max_digits=14, decimal_places=2),
    BeforeValidator(require_string),
]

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
    date: dt.date
    note: Note | None = None


class TransactionRead(BaseModel):
    id: int
    category_id: int
    amount: Decimal
    currency: Currency
    date: dt.date
    note: str | None
