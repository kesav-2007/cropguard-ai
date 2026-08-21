"""Add drone pipeline columns to drone_images table

Revision ID: 002_drone_pipeline_columns
Revises: 001_initial_migration
Create Date: 2026-08-21 15:30:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = '002_drone_pipeline_columns'
down_revision: Union[str, None] = '001_initial_migration'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    try:
        op.add_column('drone_images', sa.Column('drone_id', sa.String(length=50), nullable=True))
        op.create_index('ix_drone_images_drone_id', 'drone_images', ['drone_id'], unique=True)
    except Exception:
        pass

    try:
        op.add_column('drone_images', sa.Column('quality_score', sa.Float(), nullable=True))
    except Exception:
        pass

    try:
        op.add_column('drone_images', sa.Column('quality_label', sa.String(length=50), nullable=True))
    except Exception:
        pass

    try:
        op.add_column('drone_images', sa.Column('affected_percentage', sa.Float(), nullable=True))
    except Exception:
        pass

    try:
        op.add_column('drone_images', sa.Column('vegetation_indicator', sa.Float(), nullable=True))
    except Exception:
        pass

def downgrade() -> None:
    try:
        op.drop_index('ix_drone_images_drone_id', table_name='drone_images')
        op.drop_column('drone_images', 'drone_id')
        op.drop_column('drone_images', 'quality_score')
        op.drop_column('drone_images', 'quality_label')
        op.drop_column('drone_images', 'affected_percentage')
        op.drop_column('drone_images', 'vegetation_indicator')
    except Exception:
        pass
