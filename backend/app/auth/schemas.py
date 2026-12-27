from typing import Annotated

from pydantic import BaseModel, StringConstraints

from app.spaces.schemas import Currency

# Postgres cannot store NUL characters, so the patterns refuse them.
Name = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, min_length=1, max_length=100, pattern=r"^[^\x00]+$"
    ),
]
# Lowercased, because the database compares emails exactly as stored.
Email = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        to_lower=True,
        max_length=254,
        pattern=r"^[^@\s\x00]+@[^@\s\x00]+\.[^@\s\x00]+$",
    ),
]


class UserCreate(BaseModel):
    name: Name
    email: Email
    password: Annotated[str, StringConstraints(min_length=8, max_length=128)]
    space_name: Name
    main_currency: Currency


class UserRead(BaseModel):
    id: int
    name: str
    email: str


class SessionCreate(BaseModel):
    email: Email
    # No minimum, so a short wrong password gets the same 401 as any other.
    password: Annotated[str, StringConstraints(max_length=128)]
