"""add spaces archived_at

Revision ID: c41d7a90be25
Revises: 6b0f3edf3f88
Create Date: 2026-12-27 19:30:00.000000
"""

import sqlalchemy as sa
from alembic import op

revision: str = "c41d7a90be25"
down_revision: str | None = "6b0f3edf3f88"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.add_column(
        "spaces", sa.Column("archived_at", sa.DateTime(timezone=True), nullable=True)
    )


def downgrade() -> None:
    op.drop_column("spaces", "archived_at")
