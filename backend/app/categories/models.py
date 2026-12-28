from sqlalchemy import CheckConstraint, UniqueConstraint
from sqlmodel import Field, SQLModel


class Category(SQLModel, table=True):
    __tablename__ = "categories"
    __table_args__ = (
        CheckConstraint("type IN ('expense', 'income')", name="categories_type_check"),
        # The foreign key of transactions needs it.
        UniqueConstraint("space_id", "id", name="categories_space_id_id_key"),
    )

    id: int | None = Field(default=None, primary_key=True)
    space_id: int = Field(foreign_key="spaces.id", index=True)
    name: str
    # Names from constants.py. The API checks them, so that adding one needs no
    # migration.
    icon: str
    color: str
    type: str
    # The place among the space's categories of the same type.
    position: int
