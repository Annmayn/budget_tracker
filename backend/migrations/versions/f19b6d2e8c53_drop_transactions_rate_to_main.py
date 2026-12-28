"""drop transactions rate_to_main

Revision ID: f19b6d2e8c53
Revises: e8a3c5d71f46
Create Date: 2026-12-28 09:00:00.000000
"""

import sqlalchemy as sa
from alembic import op

revision: str = "f19b6d2e8c53"
down_revision: str | None = "e8a3c5d71f46"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    # Also drops transactions_rate_to_main_check. Every rate so far is 1.
    op.drop_column("transactions", "rate_to_main")


def downgrade() -> None:
    # The default fills the existing rows, and is not part of the column.
    op.add_column(
        "transactions",
        sa.Column(
            "rate_to_main",
            sa.Numeric(precision=18, scale=8),
            server_default="1",
            nullable=False,
        ),
    )
    op.alter_column("transactions", "rate_to_main", server_default=None)
    op.create_check_constraint(
        "transactions_rate_to_main_check", "transactions", "rate_to_main > 0"
    )
