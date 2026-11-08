"""Persist private batting videos and pose-analysis reports.

Revision ID: 0003_performance_studio
Revises: 0002_athlete_network
Create Date: 2026-11-08
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0003_performance_studio"
down_revision: Union[str, None] = "0002_athlete_network"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "video_uploads",
        sa.Column("id", sa.String(length=50), nullable=False),
        sa.Column("athlete_id", sa.Integer(), nullable=False),
        sa.Column("storage_reference", sa.String(length=500), nullable=False),
        sa.Column("original_filename", sa.String(length=255), nullable=False),
        sa.Column("file_size", sa.Integer(), nullable=True),
        sa.Column("duration", sa.Float(), nullable=True),
        sa.Column("frame_rate", sa.Float(), nullable=True),
        sa.Column("width", sa.Integer(), nullable=True),
        sa.Column("height", sa.Integer(), nullable=True),
        sa.Column("camera_angle", sa.String(length=50), nullable=True),
        sa.Column("upload_status", sa.String(length=50), nullable=True),
        sa.Column("is_private", sa.Boolean(), nullable=True),
        sa.Column("metadata", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["athlete_id"], ["athletes.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_video_uploads_id", "video_uploads", ["id"])
    op.create_index("ix_video_uploads_athlete_id", "video_uploads", ["athlete_id"])
    op.create_index("ix_video_uploads_upload_status", "video_uploads", ["upload_status"])
    op.create_index("ix_video_uploads_created_at", "video_uploads", ["created_at"])

    op.create_table(
        "performance_analyses",
        sa.Column("id", sa.String(length=50), nullable=False),
        sa.Column("video_id", sa.String(length=50), nullable=False),
        sa.Column("athlete_id", sa.Integer(), nullable=False),
        sa.Column("processing_status", sa.String(length=50), nullable=True),
        sa.Column("model_version", sa.String(length=100), nullable=True),
        sa.Column("processing_started_at", sa.DateTime(), nullable=True),
        sa.Column("processing_completed_at", sa.DateTime(), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("result", sa.JSON(), nullable=True),
        sa.Column("landmarks", sa.JSON(), nullable=True),
        sa.ForeignKeyConstraint(["video_id"], ["video_uploads.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["athlete_id"], ["athletes.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("video_id", name="uq_performance_analysis_video"),
    )
    op.create_index("ix_performance_analyses_id", "performance_analyses", ["id"])
    op.create_index("ix_performance_analyses_video_id", "performance_analyses", ["video_id"])
    op.create_index("ix_performance_analyses_athlete_id", "performance_analyses", ["athlete_id"])
    op.create_index("ix_performance_analyses_processing_status", "performance_analyses", ["processing_status"])
    op.create_index("ix_performance_analyses_created_at", "performance_analyses", ["created_at"])

    op.create_table(
        "pose_frames",
        sa.Column("id", sa.String(length=50), nullable=False),
        sa.Column("analysis_id", sa.String(length=50), nullable=False),
        sa.Column("timestamp", sa.Float(), nullable=True),
        sa.Column("frame_number", sa.Integer(), nullable=True),
        sa.Column("landmark_data", sa.JSON(), nullable=True),
        sa.Column("detection_quality", sa.Float(), nullable=True),
        sa.ForeignKeyConstraint(["analysis_id"], ["performance_analyses.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_pose_frames_id", "pose_frames", ["id"])
    op.create_index("ix_pose_frames_analysis_id", "pose_frames", ["analysis_id"])

    op.create_table(
        "movement_metrics",
        sa.Column("id", sa.String(length=50), nullable=False),
        sa.Column("analysis_id", sa.String(length=50), nullable=False),
        sa.Column("metric_name", sa.String(length=100), nullable=False),
        sa.Column("metric_value", sa.Float(), nullable=True),
        sa.Column("unit", sa.String(length=50), nullable=True),
        sa.Column("timestamp", sa.Float(), nullable=True),
        sa.Column("confidence", sa.Float(), nullable=True),
        sa.Column("availability_status", sa.String(length=50), nullable=True),
        sa.Column("details", sa.JSON(), nullable=True),
        sa.ForeignKeyConstraint(["analysis_id"], ["performance_analyses.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_movement_metrics_id", "movement_metrics", ["id"])
    op.create_index("ix_movement_metrics_analysis_id", "movement_metrics", ["analysis_id"])
    op.create_index("ix_movement_metrics_metric_name", "movement_metrics", ["metric_name"])


def downgrade() -> None:
    op.drop_table("movement_metrics")
    op.drop_table("pose_frames")
    op.drop_table("performance_analyses")
    op.drop_table("video_uploads")
