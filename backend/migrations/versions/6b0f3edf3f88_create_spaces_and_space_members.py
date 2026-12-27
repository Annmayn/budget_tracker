"""create spaces and space members

Revision ID: 6b0f3edf3f88
Revises: a28352f56a67
Create Date: 2026-12-27 13:23:13.588455
"""

import sqlalchemy as sa
from alembic import op

revision: str = "6b0f3edf3f88"
down_revision: str | None = "a28352f56a67"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.create_table(
        "spaces",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("owner_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("main_currency", sa.String(length=3), nullable=False),
        sa.Column("secondary_currency", sa.String(length=3), nullable=True),
        sa.Column("secondary_rate", sa.Numeric(precision=18, scale=8), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["owner_id"],
            ["users.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "space_members",
        sa.Column("space_id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("joined_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["space_id"],
            ["spaces.id"],
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
        ),
        sa.PrimaryKeyConstraint("space_id", "user_id"),
    )
    op.create_index(
        op.f("ix_space_members_user_id"), "space_members", ["user_id"], unique=False
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_space_members_user_id"), table_name="space_members")
    op.drop_table("space_members")
    op.drop_table("spaces")
