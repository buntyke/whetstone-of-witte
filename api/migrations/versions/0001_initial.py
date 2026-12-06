"""Initial schema.

Revision ID: 0001
Revises:
"""
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

SCHEMA = """
-- Whetstone of Witte schema. Single user, so there is no users table.
-- Columns marked (adaptive) are kept for adaptive tutoring later; the UI does not use them yet.

CREATE TABLE book (
  id        serial PRIMARY KEY,
  slug      text UNIQUE NOT NULL,          -- 'hk-elementary-algebra'
  title     text NOT NULL,
  author    text NOT NULL,
  year      int,
  pdf_file  text,                          -- file name in Study/References
  active    boolean NOT NULL DEFAULT false -- the book being studied
);

CREATE TABLE chapter (
  id         serial PRIMARY KEY,
  book_id    int NOT NULL REFERENCES book ON DELETE CASCADE,
  seq        int NOT NULL,
  numeral    text NOT NULL,                -- 'I', 'XVII'
  title      text NOT NULL,
  page_from  int,
  page_to    int,
  published  boolean NOT NULL DEFAULT false,
  UNIQUE (book_id, seq)
);

CREATE TABLE theory_item (
  id          serial PRIMARY KEY,
  chapter_id  int NOT NULL REFERENCES chapter ON DELETE CASCADE,
  seq         int NOT NULL,
  kind        text NOT NULL DEFAULT 'note', -- definition | rule | example | note
  title       text,
  body_md     text NOT NULL,                -- Markdown with $LaTeX$
  source_ref  text,                         -- 'Art. 5, p. 3'
  UNIQUE (chapter_id, seq)
);

CREATE TABLE exercise_set (
  id          serial PRIMARY KEY,
  chapter_id  int NOT NULL REFERENCES chapter ON DELETE CASCADE,
  seq         int NOT NULL,
  label       text NOT NULL,                -- 'Examples I. a.'
  instruction text,                         -- 'Find the value of:'
  given       text,                         -- 'If a = 1, b = 2, ...'
  UNIQUE (chapter_id, seq)
);

CREATE TABLE exercise (
  id            serial PRIMARY KEY,
  set_id        int NOT NULL REFERENCES exercise_set ON DELETE CASCADE,
  seq           int NOT NULL,
  label         text NOT NULL,              -- '4'
  prompt_md     text NOT NULL,
  answer_kind   text NOT NULL DEFAULT 'expr', -- expr | factored | equation | numeric | tuple | text | self_check
  answer_latex  text,                       -- the book's answer
  answer_alts   text[] NOT NULL DEFAULT '{}',
  is_core       boolean NOT NULL DEFAULT true,
  difficulty    smallint NOT NULL DEFAULT 1 CHECK (difficulty BETWEEN 1 AND 5),
  source_ref    text,
  UNIQUE (set_id, seq)
);

CREATE TABLE theory_ack (                   -- the knowledge base: items read and acknowledged
  theory_item_id int PRIMARY KEY REFERENCES theory_item ON DELETE CASCADE,
  acked_at       timestamptz NOT NULL DEFAULT now(),
  points         int NOT NULL DEFAULT 0
);

CREATE TABLE exercise_progress (            -- one row per exercise touched
  exercise_id     int PRIMARY KEY REFERENCES exercise ON DELETE CASCADE,
  state           text NOT NULL DEFAULT 'attempted', -- attempted | solved | revealed
  attempts        int NOT NULL DEFAULT 0,   -- wrong tries before solving (adaptive)
  time_spent_s    int NOT NULL DEFAULT 0,   -- (adaptive)
  first_try       boolean,                  -- (adaptive)
  last_attempt_at timestamptz,              -- (adaptive)
  solved_at       timestamptz,
  points          int NOT NULL DEFAULT 0
);

CREATE TABLE attempt (                      -- every check, for later analysis
  id            bigserial PRIMARY KEY,
  exercise_id   int NOT NULL REFERENCES exercise ON DELETE CASCADE,
  submitted_at  timestamptz NOT NULL DEFAULT now(),
  time_spent_s  int NOT NULL DEFAULT 0,
  answer_latex  text,
  verdict       text NOT NULL,              -- correct | wrong | wrong_form | unparsed | revealed | claimed
  detail        jsonb
);
CREATE INDEX attempt_exercise_idx ON attempt (exercise_id, submitted_at);

"""


def upgrade():
    op.execute(SCHEMA)


def downgrade():
    op.execute("DROP TABLE IF EXISTS attempt, exercise_progress, theory_ack, exercise, exercise_set, theory_item, chapter, book CASCADE")
