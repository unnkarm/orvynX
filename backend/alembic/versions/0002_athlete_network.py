"""Add athlete network comments, follows and activity.

Revision ID: 0002_athlete_network
Revises: 0001_initial_schema
Create Date: 2026-11-08
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0002_athlete_network"
down_revision: Union[str, None] = "0001_initial_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "post_comments",
        sa.Column("id", sa.String(length=50), nullable=False),
        sa.Column("post_id", sa.String(length=50), nullable=False),
        sa.Column("athlete_slug", sa.String(length=100), nullable=False),
        sa.Column("body", sa.String(length=1000), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["post_id"], ["posts.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["athlete_slug"], ["athletes.slug"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_post_comments_id", "post_comments", ["id"])
    op.create_index("ix_post_comments_post_id", "post_comments", ["post_id"])
    op.create_index("ix_post_comments_athlete_slug", "post_comments", ["athlete_slug"])
    op.create_index("ix_post_comments_created_at", "post_comments", ["created_at"])

    op.create_table(
        "athlete_follows",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("follower_slug", sa.String(length=100), nullable=False),
        sa.Column("followed_slug", sa.String(length=100), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["follower_slug"], ["athletes.slug"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["followed_slug"], ["athletes.slug"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("follower_slug", "followed_slug", name="uq_athlete_follow"),
    )
    op.create_index("ix_athlete_follows_id", "athlete_follows", ["id"])
    op.create_index("ix_athlete_follows_follower_slug", "athlete_follows", ["follower_slug"])
    op.create_index("ix_athlete_follows_followed_slug", "athlete_follows", ["followed_slug"])
    op.create_index("ix_athlete_follows_created_at", "athlete_follows", ["created_at"])

    op.create_table(
        "athlete_activities",
        sa.Column("id", sa.String(length=50), nullable=False),
        sa.Column("athlete_slug", sa.String(length=100), nullable=False),
        sa.Column("activity_type", sa.String(length=50), nullable=False),
        sa.Column("target_id", sa.String(length=50), nullable=True),
        sa.Column("summary", sa.String(length=500), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["athlete_slug"], ["athletes.slug"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_athlete_activities_id", "athlete_activities", ["id"])
    op.create_index("ix_athlete_activities_athlete_slug", "athlete_activities", ["athlete_slug"])
    op.create_index("ix_athlete_activities_activity_type", "athlete_activities", ["activity_type"])
    op.create_index("ix_athlete_activities_created_at", "athlete_activities", ["created_at"])


def downgrade() -> None:
    op.drop_table("athlete_activities")
    op.drop_table("athlete_follows")
    op.drop_table("post_comments")
