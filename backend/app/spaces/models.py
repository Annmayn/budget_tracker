from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime
from sqlmodel import Field, SQLModel

from app.db import utc_now


class Space(SQLModel, table=True):
    __tablename__ = "spaces"

    id: int | None = Field(default=None, primary_key=True)
    owner_id: int = Field(foreign_key="users.id")
    name: str
    main_currency: str = Field(max_length=3)
    secondary_currency: str | None = Field(default=None, max_length=3)
    # Empty means the daily exchange rate is used.
    secondary_rate: Decimal | None = Field(
        default=None, max_digits=18, decimal_places=8
    )
    # Archived spaces are hidden from the space menu. Nothing in them is deleted.
    archived_at: datetime | None = Field(default=None, sa_type=DateTime(timezone=True))
    created_at: datetime = Field(
        default_factory=utc_now, sa_type=DateTime(timezone=True)
    )


class SpaceMember(SQLModel, table=True):
    __tablename__ = "space_members"

    space_id: int = Field(foreign_key="spaces.id", primary_key=True)
    # The primary key starts with space_id, so it cannot serve "which spaces is this
    # user in?".
    user_id: int = Field(foreign_key="users.id", primary_key=True, index=True)
    joined_at: datetime = Field(
        default_factory=utc_now, sa_type=DateTime(timezone=True)
    )
