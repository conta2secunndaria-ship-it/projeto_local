"""Initial schema

Revision ID: 001
Revises: 
Create Date: 2024-01-01 00:00:00

"""
from alembic import op
import sqlalchemy as sa

revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create initial tables"""
    # This is handled by database.py init_database()
    # Kept for migration history
    pass


def downgrade() -> None:
    """Drop all tables"""
    op.drop_table('audit_log')
    op.drop_table('celery_tasks')
    op.drop_table('email_queue')
    op.drop_table('product_images')
    op.drop_table('history')
    op.drop_table('users')

