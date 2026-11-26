"""Add athlete opportunity preference.

Revision ID: 0005_athlete_opportunity_preference
Revises: 0004_athlete_activity_and_matches
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0005_athlete_opportunity_preference"
down_revision: Union[str, None] = "0004_athlete_activity_and_matches"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "athletes",
        sa.Column("open_to_opportunities", sa.Boolean(), nullable=False, server_default=sa.false()),
    )


def downgrade() -> None:
    op.drop_column("athletes", "open_to_opportunities")
