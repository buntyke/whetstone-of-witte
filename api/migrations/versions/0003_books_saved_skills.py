"""Book catalogue fields and opt-in skill cards.

Revision ID: 0003
Revises: 0002
"""
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
    ALTER TABLE book
      ADD COLUMN seq int,
      ADD COLUMN acronym text,
      ADD COLUMN blurb text,
      ADD COLUMN cover text,
      ADD COLUMN source_url text;

    -- theory items the user chose to keep as skill cards
    CREATE TABLE saved_skill (
      theory_item_id int PRIMARY KEY REFERENCES theory_item ON DELETE CASCADE,
      added_at timestamptz NOT NULL DEFAULT now()
    );
    INSERT INTO saved_skill (theory_item_id)
      SELECT a.theory_item_id FROM theory_ack a JOIN theory_item t ON t.id = a.theory_item_id
      WHERE t.skill IS NOT NULL;
    """)


def downgrade():
    op.execute("""
    DROP TABLE saved_skill;
    ALTER TABLE book DROP COLUMN seq, DROP COLUMN acronym, DROP COLUMN blurb, DROP COLUMN cover, DROP COLUMN source_url;
    """)
