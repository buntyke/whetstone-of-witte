import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from . import db, progress
from .checker import check
from .ingest import import_all
from .levels import THEORY_POINTS, exercise_points, ladder, level_info

app = FastAPI(title="Whetstone of Witte")


@app.on_event("startup")
def _open():
    db.pool.open()


def level(conn=None):
    if conn is None:
        with db.pool.connection() as c:
            return level(c)
    return level_info(db.total_points(conn), progress.ladder2_open(conn))


# ---------- study ----------

@app.get("/api/levels")
def levels():
    with db.pool.connection() as c:
        out = ladder(db.total_points(c), progress.ladder2_open(c))
    out["level"] = out["current"]
    return out


@app.get("/api/home")
def home():
    with db.pool.connection() as c:
        book = c.execute("SELECT * FROM book WHERE active").fetchone()
        chapters = progress.chapters(c, book["id"]) if book else []
        return {"book": book, "chapters": chapters, "level": level(c)}


@app.get("/api/chapters/{cid}")
def chapter(cid: int):
    ch = db.one(
        "SELECT c.*, b.title AS book_title, b.author AS book_author FROM chapter c JOIN book b ON b.id=c.book_id WHERE c.id=%s",
        cid,
    )
    if not ch:
        raise HTTPException(404)
    with db.pool.connection() as c:
        st = next((r for r in progress.chapters(c, ch["book_id"]) if r["id"] == cid), None)
    if not st or not st["unlocked"]:
        raise HTTPException(403, "This chapter is locked")
    theory = db.all_rows(
        """SELECT t.id, t.seq, t.kind, t.title, t.body_md, t.source_ref, t.skill, t.modern_md, t.widget,
             (a.theory_item_id IS NOT NULL) AS acked, (k.theory_item_id IS NOT NULL) AS saved
           FROM theory_item t LEFT JOIN theory_ack a ON a.theory_item_id=t.id
           LEFT JOIN saved_skill k ON k.theory_item_id=t.id
           WHERE t.chapter_id=%s ORDER BY t.seq""",
        cid,
    )
    sets = db.all_rows("SELECT id, seq, label, instruction, given FROM exercise_set WHERE chapter_id=%s ORDER BY seq", cid)
    exercises = db.all_rows(
        """SELECT e.id, e.set_id, e.seq, e.label, e.prompt_md, e.answer_kind, e.is_core, e.difficulty, e.source_ref,
             coalesce(p.state,'unseen') AS state, coalesce(p.attempts,0) AS attempts, p.points,
             CASE WHEN p.state IN ('solved','revealed') THEN e.answer_latex END AS answer_latex
           FROM exercise e JOIN exercise_set s ON s.id=e.set_id
           LEFT JOIN exercise_progress p ON p.exercise_id=e.id
           WHERE s.chapter_id=%s ORDER BY s.seq, e.seq""",
        cid,
    )
    for s in sets:
        s["exercises"] = [e for e in exercises if e["set_id"] == s["id"]]
    return {"chapter": ch, "theory": theory, "sets": sets, "level": level()}


@app.get("/api/skills")
def skills(q: str = ""):
    """Skill cards the user saved, in book order. Optional search over name and text."""
    like = f"%{q.strip()}%"
    return db.all_rows(
        """SELECT t.id, t.skill, t.kind, t.title, t.modern_md, t.body_md, t.widget, t.source_ref,
                  c.numeral, c.title AS chapter_title, c.id AS chapter_id, b.acronym, b.title AS book_title
           FROM saved_skill k JOIN theory_item t ON t.id=k.theory_item_id
           JOIN chapter c ON c.id=t.chapter_id JOIN book b ON b.id=c.book_id
           WHERE (%s = '' OR t.skill ILIKE %s OR t.title ILIKE %s OR t.modern_md ILIKE %s OR t.body_md ILIKE %s)
           ORDER BY b.seq NULLS LAST, c.seq, t.seq""",
        q.strip(), like, like, like, like,
    )


class Toggle(BaseModel):
    on: bool


@app.post("/api/theory/{tid}/skill")
def save_skill(tid: int, t: Toggle):
    with db.tx() as c:
        if t.on:
            c.execute("INSERT INTO saved_skill (theory_item_id) VALUES (%s) ON CONFLICT DO NOTHING", (tid,))
        else:
            c.execute("DELETE FROM saved_skill WHERE theory_item_id=%s", (tid,))
    return {"saved": t.on}


# ---------- books ----------

@app.get("/api/books")
def books():
    with db.pool.connection() as c:
        rows = progress.books(c)
        for b in rows:
            ch = progress.chapters(c, b["id"])
            b["chapters"] = len(ch)
            b["ex_total"] = sum(r["ex_total"] for r in ch)
            b["ex_done"] = sum(r["ex_done"] for r in ch)
        return {"books": rows, "level": level(c)}


@app.post("/api/books/{bid}/resume")
def resume(bid: int):
    with db.tx() as c:
        b = next((r for r in progress.books(c) if r["id"] == bid), None)
        if not b or not b["unlocked"]:
            raise HTTPException(403, "This book is locked")
        if not c.execute("SELECT 1 FROM chapter WHERE book_id=%s AND published", (bid,)).fetchone():
            raise HTTPException(400, "This book has no chapters yet")
        c.execute("UPDATE book SET active = (id = %s)", (bid,))
    return {"ok": True}


@app.post("/api/books/{bid}/reset")
def reset(bid: int):
    """Erase all progress for one book: answers, attempts, acknowledgements and saved skills. Marks go with them."""
    with db.tx() as c:
        ex = "SELECT e.id FROM exercise e JOIN exercise_set s ON s.id=e.set_id JOIN chapter c ON c.id=s.chapter_id WHERE c.book_id=%s"
        th = "SELECT t.id FROM theory_item t JOIN chapter c ON c.id=t.chapter_id WHERE c.book_id=%s"
        c.execute(f"DELETE FROM attempt WHERE exercise_id IN ({ex})", (bid,))
        c.execute(f"DELETE FROM exercise_progress WHERE exercise_id IN ({ex})", (bid,))
        c.execute(f"DELETE FROM theory_ack WHERE theory_item_id IN ({th})", (bid,))
        c.execute(f"DELETE FROM saved_skill WHERE theory_item_id IN ({th})", (bid,))
        return {"ok": True, "level": level(c)}


@app.post("/api/theory/{tid}/ack")
def ack(tid: int):
    with db.tx() as c:
        r = c.execute(
            "INSERT INTO theory_ack (theory_item_id, points) VALUES (%s,%s) ON CONFLICT DO NOTHING RETURNING points",
            (tid, THEORY_POINTS),
        ).fetchone()
        return {"gained": r["points"] if r else 0, "level": level(c)}


class Answer(BaseModel):
    latex: str
    time_spent_s: int = 0


def _exercise(c, eid):
    e = c.execute("SELECT * FROM exercise WHERE id=%s", (eid,)).fetchone()
    if not e:
        raise HTTPException(404)
    return e


def _progress(c, eid):
    c.execute("INSERT INTO exercise_progress (exercise_id) VALUES (%s) ON CONFLICT DO NOTHING", (eid,))
    return c.execute("SELECT * FROM exercise_progress WHERE exercise_id=%s FOR UPDATE", (eid,)).fetchone()


@app.post("/api/exercises/{eid}/check")
def check_answer(eid: int, a: Answer):
    with db.tx() as c:
        e = _exercise(c, eid)
        r = check(a.latex, e["answer_latex"], e["answer_kind"], e["answer_alts"])
        v = r["verdict"]
        p = _progress(c, eid)
        c.execute(
            "INSERT INTO attempt (exercise_id, time_spent_s, answer_latex, verdict) VALUES (%s,%s,%s,%s)",
            (eid, a.time_spent_s, a.latex, v),
        )
        gained = 0
        if p["state"] == "solved":
            pass  # re-solving earns nothing more
        elif v == "correct" and p["state"] != "revealed":
            gained = exercise_points(e["difficulty"], p["attempts"])
            c.execute(
                """UPDATE exercise_progress SET state='solved', solved_at=now(), last_attempt_at=now(),
                     first_try=(attempts=0), points=%s, time_spent_s=time_spent_s+%s WHERE exercise_id=%s""",
                (gained, a.time_spent_s, eid),
            )
        else:
            counts = v == "wrong"
            c.execute(
                """UPDATE exercise_progress SET attempts=attempts+%s, last_attempt_at=now(),
                     time_spent_s=time_spent_s+%s WHERE exercise_id=%s""",
                (1 if counts else 0, a.time_spent_s, eid),
            )
        out = {**r, "gained": gained, "level": level(c)}
        if v == "correct":
            out["answer_latex"] = e["answer_latex"]
        return out


@app.post("/api/exercises/{eid}/reveal")
def reveal(eid: int):
    with db.tx() as c:
        e = _exercise(c, eid)
        p = _progress(c, eid)
        if p["state"] != "solved":
            c.execute("UPDATE exercise_progress SET state='revealed', last_attempt_at=now() WHERE exercise_id=%s", (eid,))
            c.execute("INSERT INTO attempt (exercise_id, verdict) VALUES (%s,'revealed')", (eid,))
        return {"answer_latex": e["answer_latex"]}


@app.post("/api/exercises/{eid}/claim")
def claim(eid: int):
    """After revealing the book's answer: 'I had it right' (checker could not read it, or a misprint)."""
    with db.tx() as c:
        e = _exercise(c, eid)
        p = _progress(c, eid)
        gained = 0
        if p["state"] == "revealed":
            gained = exercise_points(e["difficulty"], p["attempts"], claimed=True)
            c.execute(
                "UPDATE exercise_progress SET state='solved', solved_at=now(), points=%s WHERE exercise_id=%s",
                (gained, eid),
            )
            c.execute("INSERT INTO attempt (exercise_id, verdict) VALUES (%s,'claimed')", (eid,))
        return {"gained": gained, "level": level(c)}


@app.post("/api/exercises/{eid}/done")
def self_done(eid: int):
    """Self-checked exercises (no answer the checker can use): the user marks them done."""
    with db.tx() as c:
        e = _exercise(c, eid)
        if e["answer_kind"] != "self_check":
            raise HTTPException(400, "Only self-check exercises can be marked done.")
        p = _progress(c, eid)
        gained = 0
        if p["state"] != "solved":
            gained = exercise_points(e["difficulty"], 0)
            c.execute("UPDATE exercise_progress SET state='solved', solved_at=now(), points=%s WHERE exercise_id=%s", (gained, eid))
            c.execute("INSERT INTO attempt (exercise_id, verdict) VALUES (%s,'self_done')", (eid,))
        return {"gained": gained, "level": level(c)}


# ---------- admin ----------

@app.get("/api/admin/chapters")
def admin_chapters():
    return db.all_rows(
        """SELECT c.id, b.title AS book, c.seq, c.numeral, c.title, c.published,
             (SELECT count(*) FROM theory_item t WHERE t.chapter_id=c.id) AS theory,
             (SELECT count(*) FROM exercise e JOIN exercise_set s ON s.id=e.set_id WHERE s.chapter_id=c.id) AS exercises,
             (SELECT count(*) FROM exercise e JOIN exercise_set s ON s.id=e.set_id
                WHERE s.chapter_id=c.id AND (e.answer_latex IS NULL OR e.answer_latex='')) AS no_answer
           FROM chapter c JOIN book b ON b.id=c.book_id ORDER BY b.id, c.seq"""
    )


@app.post("/api/admin/import")
def admin_import():
    return import_all(Path(os.environ.get("CONTENT_DIR", "/content")))


class Publish(BaseModel):
    published: bool


@app.post("/api/admin/chapters/{cid}/publish")
def publish(cid: int, body: Publish):
    with db.tx() as c:
        c.execute("UPDATE chapter SET published=%s WHERE id=%s", (body.published, cid))
    return {"ok": True}


@app.get("/api/admin/chapters/{cid}")
def admin_chapter(cid: int):
    ch = db.one("SELECT * FROM chapter WHERE id=%s", cid)
    theory = db.all_rows("SELECT * FROM theory_item WHERE chapter_id=%s ORDER BY seq", cid)
    exercises = db.all_rows(
        """SELECT e.*, s.label AS set_label FROM exercise e JOIN exercise_set s ON s.id=e.set_id
           WHERE s.chapter_id=%s ORDER BY s.seq, e.seq""",
        cid,
    )
    return {"chapter": ch, "theory": theory, "exercises": exercises}


class ExerciseEdit(BaseModel):
    prompt_md: str
    answer_latex: str | None
    answer_kind: str
    is_core: bool
    difficulty: int


@app.put("/api/admin/exercises/{eid}")
def edit_exercise(eid: int, b: ExerciseEdit):
    with db.tx() as c:
        c.execute(
            "UPDATE exercise SET prompt_md=%s, answer_latex=%s, answer_kind=%s, is_core=%s, difficulty=%s WHERE id=%s",
            (b.prompt_md, b.answer_latex, b.answer_kind, b.is_core, b.difficulty, eid),
        )
    return {"ok": True}


class TheoryEdit(BaseModel):
    title: str | None
    body_md: str


@app.put("/api/admin/theory/{tid}")
def edit_theory(tid: int, b: TheoryEdit):
    with db.tx() as c:
        c.execute("UPDATE theory_item SET title=%s, body_md=%s WHERE id=%s", (b.title, b.body_md, tid))
    return {"ok": True}


class TestCheck(BaseModel):
    latex: str
    answer_latex: str
    answer_kind: str = "expr"


@app.post("/api/admin/test-check")
def test_check(b: TestCheck):
    return check(b.latex, b.answer_latex, b.answer_kind)
