"""Initial database schema for ORVYN

Revision ID: 0001_initial_schema
Revises: 
Create Date: 2026-10-31 22:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '0001_initial_schema'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. users
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('role', sa.String(length=50), nullable=False, server_default='athlete'),
        sa.Column('is_active', sa.Boolean(), nullable=True, server_default=sa.text('true')),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_users_id'), 'users', ['id'], unique=False)
    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)

    # 2. athletes
    op.create_table(
        'athletes',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.Column('slug', sa.String(length=100), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('age', sa.Integer(), nullable=False),
        sa.Column('age_category', sa.String(length=50), nullable=False),
        sa.Column('location', sa.String(length=255), nullable=False),
        sa.Column('role', sa.String(length=50), nullable=False),
        sa.Column('batting_style', sa.String(length=100), nullable=False),
        sa.Column('bowling_style', sa.String(length=100), nullable=False),
        sa.Column('level', sa.String(length=50), nullable=False),
        sa.Column('teams', sa.JSON(), nullable=True),
        sa.Column('tournaments', sa.JSON(), nullable=True),
        sa.Column('matches', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('runs', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('batting_avg', sa.Float(), nullable=True, server_default='0.0'),
        sa.Column('strike_rate', sa.Float(), nullable=True, server_default='0.0'),
        sa.Column('wickets', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('economy', sa.Float(), nullable=True, server_default='0.0'),
        sa.Column('bio', sa.Text(), nullable=True),
        sa.Column('followers', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('avatar_url', sa.String(length=500), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_athletes_id'), 'athletes', ['id'], unique=False)
    op.create_index(op.f('ix_athletes_slug'), 'athletes', ['slug'], unique=True)
    op.create_index(op.f('ix_athletes_name'), 'athletes', ['name'], unique=False)
    op.create_index(op.f('ix_athletes_role'), 'athletes', ['role'], unique=False)
    op.create_index(op.f('ix_athletes_age_category'), 'athletes', ['age_category'], unique=False)
    op.create_index(op.f('ix_athletes_location'), 'athletes', ['location'], unique=False)
    op.create_index(op.f('ix_athletes_runs'), 'athletes', ['runs'], unique=False)

    # 3. career_entries
    op.create_table(
        'career_entries',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('athlete_id', sa.Integer(), nullable=False),
        sa.Column('team', sa.String(length=255), nullable=False),
        sa.Column('kind', sa.String(length=50), nullable=False),
        sa.Column('from_year', sa.Integer(), nullable=False),
        sa.Column('to_year', sa.String(length=20), nullable=False),
        sa.Column('note', sa.String(length=500), nullable=True),
        sa.ForeignKeyConstraint(['athlete_id'], ['athletes.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_career_entries_id'), 'career_entries', ['id'], unique=False)
    op.create_index(op.f('ix_career_entries_athlete_id'), 'career_entries', ['athlete_id'], unique=False)

    # 4. achievements
    op.create_table(
        'achievements',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('athlete_id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('year', sa.Integer(), nullable=False),
        sa.Column('issuer', sa.String(length=255), nullable=False),
        sa.Column('verified', sa.Boolean(), nullable=True, server_default=sa.text('false')),
        sa.Column('certificate_url', sa.String(length=500), nullable=True),
        sa.ForeignKeyConstraint(['athlete_id'], ['athletes.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_achievements_id'), 'achievements', ['id'], unique=False)
    op.create_index(op.f('ix_achievements_athlete_id'), 'achievements', ['athlete_id'], unique=False)
    op.create_index(op.f('ix_achievements_verified'), 'achievements', ['verified'], unique=False)

    # 5. opportunities
    op.create_table(
        'opportunities',
        sa.Column('id', sa.String(length=50), nullable=False),
        sa.Column('type', sa.String(length=50), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('organization', sa.String(length=255), nullable=False),
        sa.Column('location', sa.String(length=255), nullable=False),
        sa.Column('deadline', sa.String(length=20), nullable=False),
        sa.Column('age_categories', sa.JSON(), nullable=True),
        sa.Column('summary', sa.Text(), nullable=False),
        sa.Column('reviewed', sa.Boolean(), nullable=True, server_default=sa.text('true')),
        sa.Column('created_by_user_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['created_by_user_id'], ['users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_opportunities_id'), 'opportunities', ['id'], unique=False)
    op.create_index(op.f('ix_opportunities_type'), 'opportunities', ['type'], unique=False)
    op.create_index(op.f('ix_opportunities_deadline'), 'opportunities', ['deadline'], unique=False)

    # 6. applications
    op.create_table(
        'applications',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('opportunity_id', sa.String(length=50), nullable=False),
        sa.Column('athlete_slug', sa.String(length=100), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=True, server_default='New'),
        sa.Column('applied_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['opportunity_id'], ['opportunities.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_applications_id'), 'applications', ['id'], unique=False)
    op.create_index(op.f('ix_applications_opportunity_id'), 'applications', ['opportunity_id'], unique=False)
    op.create_index(op.f('ix_applications_athlete_slug'), 'applications', ['athlete_slug'], unique=False)

    # 7. posts
    op.create_table(
        'posts',
        sa.Column('id', sa.String(length=50), nullable=False),
        sa.Column('author_slug', sa.String(length=100), nullable=False),
        sa.Column('kind', sa.String(length=50), nullable=False),
        sa.Column('body', sa.Text(), nullable=False),
        sa.Column('media_url', sa.String(length=500), nullable=True),
        sa.Column('likes_count', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('comments_count', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('shares_count', sa.Integer(), nullable=True, server_default='0'),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_posts_id'), 'posts', ['id'], unique=False)
    op.create_index(op.f('ix_posts_author_slug'), 'posts', ['author_slug'], unique=False)
    op.create_index(op.f('ix_posts_created_at'), 'posts', ['created_at'], unique=False)

    # 8. post_likes
    op.create_table(
        'post_likes',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('post_id', sa.String(length=50), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.Column('athlete_slug', sa.String(length=100), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['post_id'], ['posts.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('post_id', 'athlete_slug', name='uq_post_athlete_like')
    )
    op.create_index(op.f('ix_post_likes_id'), 'post_likes', ['id'], unique=False)
    op.create_index(op.f('ix_post_likes_post_id'), 'post_likes', ['post_id'], unique=False)

    # 9. video_analyses
    op.create_table(
        'video_analyses',
        sa.Column('id', sa.String(length=50), nullable=False),
        sa.Column('athlete_id', sa.Integer(), nullable=True),
        sa.Column('clip_name', sa.String(length=255), nullable=False),
        sa.Column('video_url', sa.String(length=500), nullable=True),
        sa.Column('status', sa.String(length=50), nullable=True, server_default='completed'),
        sa.Column('deliveries', sa.JSON(), nullable=True),
        sa.Column('summary', sa.JSON(), nullable=True),
        sa.Column('joint_landmarks', sa.JSON(), nullable=True),
        sa.Column('ml_insights', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['athlete_id'], ['athletes.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_video_analyses_id'), 'video_analyses', ['id'], unique=False)
    op.create_index(op.f('ix_video_analyses_created_at'), 'video_analyses', ['created_at'], unique=False)


def downgrade() -> None:
    op.drop_table('video_analyses')
    op.drop_table('post_likes')
    op.drop_table('posts')
    op.drop_table('applications')
    op.drop_table('opportunities')
    op.drop_table('achievements')
    op.drop_table('career_entries')
    op.drop_table('athletes')
    op.drop_table('users')
