"""Import a book pack (book.json + chNN.json) into the database.

Re-importing keeps all progress: rows are matched on their sequence numbers and updated.
Usage: python -m app.ingest /content/hk-elementary-algebra
"""
import json
import sys
from pathlib import Path

from . import db


def import_book(folder: Path) -> dict:
    meta = json.loads((folder / "book.json").read_text())
    counts = {"chapters": 0, "theory": 0, "exercises": 0}
    with db.tx() as c:
        book_id = c.execute(
            """INSERT INTO book (slug, title, author, year, pdf_file, active)
               VALUES (%s,%s,%s,%s,%s, NOT EXISTS (SELECT 1 FROM book WHERE active))
               ON CONFLICT (slug) DO UPDATE SET title=excluded.title, author=excluded.author,
                 year=excluded.year, pdf_file=excluded.pdf_file
               RETURNING id""",
            (meta["slug"], meta["title"], meta["author"], meta.get("year"), meta.get("pdf_file")),
        ).fetchone()["id"]
        for ch in meta["chapters"]:
            c.execute(
                """INSERT INTO chapter (book_id, seq, numeral, title, page_from, page_to)
                   VALUES (%s,%s,%s,%s,%s,%s)
                   ON CONFLICT (book_id, seq) DO UPDATE SET numeral=excluded.numeral, title=excluded.title,
                     page_from=excluded.page_from, page_to=excluded.page_to""",
                (book_id, ch["seq"], ch["numeral"], ch["title"], ch.get("page_from"), ch.get("page_to")),
            )
        for f in sorted(folder.glob("ch*.json")):
            ch = json.loads(f.read_text())
            chap_id = c.execute("SELECT id FROM chapter WHERE book_id=%s AND seq=%s", (book_id, ch["seq"])).fetchone()["id"]
            counts["chapters"] += 1
            # Theory items are matched on title, so inserting a missing item keeps acknowledgements in place.
            existing = {r["title"]: r["id"] for r in c.execute(
                "SELECT id, title FROM theory_item WHERE chapter_id=%s", (chap_id,)).fetchall()}
            c.execute("UPDATE theory_item SET seq=-seq-1000 WHERE chapter_id=%s", (chap_id,))
            kept = set()
            for i, t in enumerate(ch.get("theory", []), 1):
                vals = (i, t.get("kind", "note"), t.get("title"), t["body"], t.get("ref"),
                        t.get("skill"), t.get("modern"), json.dumps(t["widget"]) if t.get("widget") else None)
                tid = existing.get(t.get("title"))
                if tid and tid not in kept:
                    c.execute("""UPDATE theory_item SET seq=%s, kind=%s, title=%s, body_md=%s, source_ref=%s,
                                   skill=%s, modern_md=%s, widget=%s WHERE id=%s""", (*vals, tid))
                else:
                    tid = c.execute("""INSERT INTO theory_item (chapter_id, seq, kind, title, body_md, source_ref, skill, modern_md, widget)
                                       VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id""", (chap_id, *vals)).fetchone()["id"]
                kept.add(tid)
                counts["theory"] += 1
            c.execute("DELETE FROM theory_item WHERE chapter_id=%s AND seq < 0", (chap_id,))
            for si, s in enumerate(ch.get("sets", []), 1):
                set_id = c.execute(
                    """INSERT INTO exercise_set (chapter_id, seq, label, instruction, given)
                       VALUES (%s,%s,%s,%s,%s)
                       ON CONFLICT (chapter_id, seq) DO UPDATE SET label=excluded.label,
                         instruction=excluded.instruction, given=excluded.given
                       RETURNING id""",
                    (chap_id, si, s["label"], s.get("instruction"), s.get("given")),
                ).fetchone()["id"]
                for ei, e in enumerate(s["exercises"], 1):
                    c.execute(
                        """INSERT INTO exercise (set_id, seq, label, prompt_md, answer_kind, answer_latex,
                             answer_alts, is_core, difficulty, source_ref)
                           VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                           ON CONFLICT (set_id, seq) DO UPDATE SET label=excluded.label, prompt_md=excluded.prompt_md,
                             answer_kind=excluded.answer_kind, answer_latex=excluded.answer_latex,
                             answer_alts=excluded.answer_alts, is_core=excluded.is_core,
                             difficulty=excluded.difficulty, source_ref=excluded.source_ref""",
                        (set_id, ei, str(e["label"]), e["prompt"], e.get("kind", s.get("kind", "expr")),
                         e.get("answer"), e.get("alts", []), e.get("core", True), e.get("difficulty", 1), e.get("ref")),
                    )
                    counts["exercises"] += 1
    return counts


def import_catalog(path: Path) -> int:
    """Upsert the reading list (catalog.json): every planned book, ingested or not."""
    if not path.exists():
        return 0
    books = json.loads(path.read_text())
    with db.tx() as c:
        for b in books:
            c.execute(
                """INSERT INTO book (slug, title, author, year, seq, acronym, blurb, cover, source_url, chapters_total)
                   VALUES (%(slug)s,%(title)s,%(author)s,%(year)s,%(seq)s,%(acronym)s,%(blurb)s,%(cover)s,%(source_url)s,%(chapters_total)s)
                   ON CONFLICT (slug) DO UPDATE SET seq=excluded.seq, acronym=excluded.acronym, blurb=excluded.blurb,
                     cover=excluded.cover, source_url=excluded.source_url, chapters_total=excluded.chapters_total""",
                {"chapters_total": None, **b},
            )
    return len(books)


def import_all(root: Path) -> dict:
    out = {"catalog": import_catalog(root / "catalog.json")}
    out.update({p.name: import_book(p) for p in sorted(root.iterdir()) if (p / "book.json").exists()})
    return out


if __name__ == "__main__":
    db.pool.open()
    print(import_book(Path(sys.argv[1])))
