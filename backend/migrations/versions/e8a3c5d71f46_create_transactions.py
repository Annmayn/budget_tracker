"""create transactions

Revision ID: e8a3c5d71f46
Revises: d5f2b8c01e74
Create Date: 2026-12-28 07:00:00.000000
"""

import sqlalchemy as sa
from alembic import op

revision: str = "e8a3c5d71f46"
down_revision: str | None = "d5f2b8c01e74"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.create_unique_constraint(
        "categories_space_id_id_key", "categories", ["space_id", "id"]
    )
    op.create_table(
        "transactions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("space_id", sa.Integer(), nullable=False),
        sa.Column("created_by", sa.Integer(), nullable=False),
        sa.Column("category_id", sa.Integer(), nullable=False),
        sa.Column("amount", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("rate_to_main", sa.Numeric(precision=18, scale=8), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("note", sa.String(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("amount > 0", name="transactions_amount_check"),
        sa.CheckConstraint("rate_to_main > 0", name="transactions_rate_to_main_check"),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"]),
        sa.ForeignKeyConstraint(
            ["space_id", "category_id"],
            ["categories.space_id", "categories.id"],
            name="transactions_category_fkey",
        ),
        sa.ForeignKeyConstraint(["space_id"], ["spaces.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_transactions_space_id_date",
        "transactions",
        ["space_id", "date"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_transactions_space_id_date", table_name="transactions")
    op.drop_table("transactions")
    op.drop_constraint("categories_space_id_id_key", "categories", type_="unique")
