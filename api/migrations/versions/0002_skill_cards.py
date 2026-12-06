"""Skill cards: modern wording, skill name and an optional interactive widget per theory item.

Revision ID: 0002
Revises: 0001
"""
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
    ALTER TABLE theory_item
      ADD COLUMN skill text,          -- skill card name, e.g. 'Substitution'
      ADD COLUMN modern_md text,      -- modern wording (bullets); body_md keeps the book's text
      ADD COLUMN widget jsonb;        -- optional slider / animation spec
    CREATE INDEX theory_item_skill_idx ON theory_item (skill);
    """)


def downgrade():
    op.execute("""
    DROP INDEX IF EXISTS theory_item_skill_idx;
    ALTER TABLE theory_item DROP COLUMN skill, DROP COLUMN modern_md, DROP COLUMN widget;
    """)
