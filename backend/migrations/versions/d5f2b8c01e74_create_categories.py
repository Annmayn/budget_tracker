"""create categories

Revision ID: d5f2b8c01e74
Revises: c41d7a90be25
Create Date: 2026-12-27 21:00:00.000000
"""

import sqlalchemy as sa
from alembic import op

revision: str = "d5f2b8c01e74"
down_revision: str | None = "c41d7a90be25"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.create_table(
        "categories",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("space_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("icon", sa.String(), nullable=False),
        sa.Column("color", sa.String(), nullable=False),
        sa.Column("type", sa.String(), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.CheckConstraint(
            "type IN ('expense', 'income')", name="categories_type_check"
        ),
        sa.ForeignKeyConstraint(["space_id"], ["spaces.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_categories_space_id"), "categories", ["space_id"], unique=False
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_categories_space_id"), table_name="categories")
    op.drop_table("categories")
