from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, StringConstraints

Currency = Literal["USD", "EUR", "NPR", "CAD", "INR", "KRW"]

# Postgres cannot store NUL characters, so the pattern refuses them.
Name = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, min_length=1, max_length=100, pattern=r"^[^\x00]+$"
    ),
]


class SpaceCreate(BaseModel):
    name: Name
    main_currency: Currency


class SpaceUpdate(BaseModel):
    archived: bool


class SpaceRead(BaseModel):
    id: int
    name: str
    main_currency: Currency
    archived_at: datetime | None
