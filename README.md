# Whetstone of Witte

A personal, stateful web app for working through classic mathematics textbooks, half an hour a day.

## Purpose

Coding agents and AI assistants now do much of the thinking in a working day. This app is a place to keep the mind sharp the old way: a classic book, a pencil and paper.

- Read a short piece of theory, then acknowledge it.
- Solve the book's own exercises on paper. Nothing is invented; the problems are the author's.
- Type the answer in LaTeX. It is checked against the book's answer key with SymPy, so any equivalent form counts.
- Marks build up into levels: two ladders of 100 levels, with a new character every 10 levels.
- Chapters and books open in order. Skills worth keeping can be bookmarked and searched.

## How it works

**1. Study.** The current book and its chapters. Chapters open in order: one opens when every theory item and every exercise in the chapter before it is done.

<img src="docs/screenshots/study.png" width="720" alt="Study page with chapter list">

**2. Theory.** Each article of the book becomes one skill card, in modern bullet points, with the book's own wording one click away. Some cards have a small interactive figure. *Next* moves on; *Bookmark* keeps the card in Skills.

<img src="docs/screenshots/theory.png" width="720" alt="Theory card with a slider comparing 3a and a cubed">

**3. Exercises.** The book's exercises, one at a time. Work on paper, type the answer in LaTeX, and see it rendered before checking. A first-try answer earns full marks; after a wrong try or a revealed answer, half.

<img src="docs/screenshots/exercise.png" width="720" alt="Exercise with a typed LaTeX answer and its preview">

**4. Skills.** Bookmarked cards in a searchable table, also available in a drawer under every exercise.

<img src="docs/screenshots/skills.png" width="720" alt="Skills table with one card open">

**5. Books.** The reading list. Books open in order; click a row for its history and contents.

<img src="docs/screenshots/books.png" width="720" alt="Books table with the Higher Algebra pop-up open">

**6. Levels.** Two ladders of 100 levels with a new character every 10 levels: Scribe, Abacist, Surveyor, Geometer, Alchemist, Astronomer, Navigator, Mage, Wrangler, Sage, then a second ladder from Chronicler to Immortal that opens after book 6.

<img src="docs/screenshots/levels.png" width="720" alt="Levels page">

## Books covered

Easiest first. Levels 1–100 span books 1–6; levels 101–200 span books 7–11.

| # | | Book | Author | Year | Code |
|---|---|---|---|---|---|
| 1 | <img src="web/static/covers/hk-elementary-algebra.jpg" width="56" alt=""> | [Elementary Algebra for Schools](https://archive.org/details/cihm_94858) | H. S. Hall & S. R. Knight | 1900 | EA |
| 2 | <img src="web/static/covers/thompson-calculus-made-easy.jpg" width="56" alt=""> | [Calculus Made Easy](https://www.gutenberg.org/ebooks/33283) | Silvanus P. Thompson | 1914 | CME |
| 3 | <img src="web/static/covers/hs-school-geometry.jpg" width="56" alt=""> | [A School Geometry, Parts I–IV](https://archive.org/details/a-school-geometry-part-1-4-1914) | H. S. Hall & F. H. Stevens | 1914 | SG |
| 4 | <img src="web/static/covers/loney-trigonometry.jpg" width="56" alt=""> | [Plane Trigonometry, Part I](https://archive.org/details/planetrigonomet00lonegoog) | S. L. Loney | 1893 | PT-I |
| 5 | <img src="web/static/covers/granville-calculus.jpg" width="56" alt=""> | [Elements of the Differential and Integral Calculus](https://archive.org/details/bwb_S0-DZK-676) | W. A. Granville, revised with P. F. Smith | 1911 | DIC |
| 6 | <img src="web/static/covers/hk-higher-algebra.jpg" width="56" alt=""> | [Higher Algebra](https://archive.org/details/higheralgebraas00kniggoog) | H. S. Hall & S. R. Knight | 1894 | HA |
| 7 | <img src="web/static/covers/whitworth-choice-chance.jpg" width="56" alt=""> | [Choice and Chance, with One Thousand Exercises](https://archive.org/details/bwb_Y0-BDU-838) | W. A. Whitworth | 1901 | CC |
| 8 | <img src="web/static/covers/loney-trigonometry.jpg" width="56" alt=""> | [Plane Trigonometry, Part II](https://archive.org/details/planetrigonomet00lonegoog) | S. L. Loney | 1893 | PT-II |
| 9 | <img src="web/static/covers/hefferon-linear-algebra.jpg" width="56" alt=""> | [Linear Algebra](https://hefferon.net/linearalgebra/) | Jim Hefferon | 2020 | LA |
| 10 | <img src="web/static/covers/wilson-advanced-calculus.jpg" width="56" alt=""> | [Advanced Calculus](https://archive.org/details/advancedcalculus00wilsuoft) | E. B. Wilson | 1912 | AC |
| 11 | <img src="web/static/covers/hardy-pure-mathematics.jpg" width="56" alt=""> | [A Course of Pure Mathematics](https://www.gutenberg.org/ebooks/38769) | G. H. Hardy | 1921 | PM |

## Public domain content

Ten of the eleven books were published between 1893 and 1921 and are in the public domain in the United States (every work published before 1930 is). Scans come from the Internet Archive; *Calculus Made Easy* and *A Course of Pure Mathematics* come from Project Gutenberg's LaTeX editions. Copyright terms differ in other countries.

Jim Hefferon's *Linear Algebra* is the exception: a modern book the author gives away freely under an open licence, with a free answer manual.

The modern rewording of each theory item, the skill names and the interactive figures are new work. The book's own wording is kept alongside.

## The name

*The Whetstone of Witte* is an algebra book by Robert Recorde, a Welsh physician and mathematician, published in London in 1557. A whetstone sharpens a blade; Recorde's book was meant to sharpen the wit. It is also where the equals sign was introduced: Recorde drew two parallel lines of one length "bicause noe .2. thynges, can be moare equalle."

## Running it

Needs Docker with Compose (OrbStack on this Mac).

```sh
docker compose up -d --build   # http://localhost:3000
docker compose down            # stop; progress stays in the database volume
```

| Folder | Contents |
|---|---|
| `web/` | SvelteKit front end (Svelte 5, KaTeX) |
| `api/` | FastAPI back end, SymPy answer checker, Alembic migrations |
| `content/` | `catalog.json` (reading list) and one folder per book (`book.json`, `chNN.json`) |

- Import content: Admin page (`/admin`) → *Import content folder*. Re-importing keeps progress.
- Schema changes: add a migration in `api/migrations/versions/`. Migrations run when the API container starts.
- The Postgres volume `whetstone-of-witte_pgdata` holds all progress. Never delete or reset it.
