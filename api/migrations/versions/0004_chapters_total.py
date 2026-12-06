"""Planned chapter count per book, so a book can be marked complete.

Revision ID: 0004
Revises: 0003
"""
from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("ALTER TABLE book ADD COLUMN chapters_total int")


def downgrade():
    op.execute("ALTER TABLE book DROP COLUMN chapters_total")
