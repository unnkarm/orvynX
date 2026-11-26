"""Store athlete training sessions and innings events.

Revision ID: 0004_athlete_activity_and_matches
Revises: 0003_performance_studio
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0004_athlete_activity_and_matches"
down_revision: Union[str, None] = "0003_performance_studio"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "training_sessions",
        sa.Column("id", sa.String(length=50), nullable=False),
        sa.Column("athlete_id", sa.Integer(), nullable=False),
        sa.Column("activity_type", sa.String(length=30), nullable=False),
        sa.Column("activity_date", sa.Date(), nullable=False),
        sa.Column("title", sa.String(length=120), nullable=False),
        sa.Column("duration_minutes", sa.Integer(), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["athlete_id"], ["athletes.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_training_sessions_id", "training_sessions", ["id"])
    op.create_index("ix_training_sessions_athlete_id", "training_sessions", ["athlete_id"])
    op.create_index("ix_training_sessions_activity_type", "training_sessions", ["activity_type"])
    op.create_index("ix_training_sessions_activity_date", "training_sessions", ["activity_date"])
    op.create_index("ix_training_sessions_created_at", "training_sessions", ["created_at"])

    op.create_table(
        "match_records",
        sa.Column("id", sa.String(length=50), nullable=False),
        sa.Column("athlete_id", sa.Integer(), nullable=False),
        sa.Column("played_on", sa.Date(), nullable=False),
        sa.Column("opponent", sa.String(length=120), nullable=False),
        sa.Column("competition", sa.String(length=120), nullable=True),
        sa.Column("match_format", sa.String(length=20), nullable=False),
        sa.Column("innings", sa.JSON(), nullable=False),
        sa.Column("visible_to_scouts", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["athlete_id"], ["athletes.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_match_records_id", "match_records", ["id"])
    op.create_index("ix_match_records_athlete_id", "match_records", ["athlete_id"])
    op.create_index("ix_match_records_played_on", "match_records", ["played_on"])
    op.create_index("ix_match_records_created_at", "match_records", ["created_at"])


def downgrade() -> None:
    op.drop_table("match_records")
    op.drop_table("training_sessions")
