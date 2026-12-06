"""Completion and locks.

A chapter is complete when every theory item is read and every core exercise is solved (or its answer shown).
The first published chapter of a book is open; each later one opens when the one before it is complete.
A book is complete when all its planned chapters (book.chapters_total) are in and complete.
Book 1 is open; each later book opens when the one before it is complete. Ladder II of levels opens
when book 6 is complete.
"""

CHAPTERS = """
SELECT c.id, c.seq, c.numeral, c.title,
  (SELECT count(*) FROM theory_item t WHERE t.chapter_id=c.id) AS theory_total,
  (SELECT count(*) FROM theory_item t JOIN theory_ack a ON a.theory_item_id=t.id WHERE t.chapter_id=c.id) AS theory_done,
  (SELECT count(*) FROM exercise e JOIN exercise_set s ON s.id=e.set_id WHERE s.chapter_id=c.id) AS ex_total,
  (SELECT count(*) FROM exercise e JOIN exercise_set s ON s.id=e.set_id JOIN exercise_progress p ON p.exercise_id=e.id
     WHERE s.chapter_id=c.id AND p.state IN ('solved','revealed')) AS ex_done,
  (SELECT count(*) FROM exercise e JOIN exercise_set s ON s.id=e.set_id WHERE s.chapter_id=c.id AND e.is_core) AS core_total,
  (SELECT count(*) FROM exercise e JOIN exercise_set s ON s.id=e.set_id JOIN exercise_progress p ON p.exercise_id=e.id
     WHERE s.chapter_id=c.id AND e.is_core AND p.state IN ('solved','revealed')) AS core_done
FROM chapter c WHERE c.book_id=%s AND c.published ORDER BY c.seq
"""


def chapters(conn, book_id: int) -> list:
    rows = conn.execute(CHAPTERS, (book_id,)).fetchall()
    prev_done = True
    for r in rows:
        r["complete"] = r["theory_done"] >= r["theory_total"] and r["core_done"] >= r["core_total"]
        r["unlocked"] = prev_done
        prev_done = r["complete"]
    return rows


def book_complete(conn, book: dict) -> bool:
    rows = chapters(conn, book["id"])
    total = book.get("chapters_total")
    return bool(total) and len(rows) >= total and all(r["complete"] for r in rows)


def books(conn) -> list:
    rows = conn.execute("SELECT * FROM book ORDER BY seq NULLS LAST, id").fetchall()
    prev_done = True
    for b in rows:
        b["complete"] = book_complete(conn, b)
        b["unlocked"] = prev_done or b["active"]
        prev_done = b["complete"]
    return rows


def ladder2_open(conn) -> bool:
    b = conn.execute("SELECT * FROM book WHERE seq=6").fetchone()
    return bool(b) and book_complete(conn, b)
