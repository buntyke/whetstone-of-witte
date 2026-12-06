"""Levels are derived from total points, never stored, so the curve can be retuned.

Two ladders of 100 levels, each with 10 characters of 10 levels.
  Ladder I  (levels 1-100):   books 1-6 (EA, CME, SG, PT-I, DIC, HA).
  Ladder II (levels 101-200): books 7-11 (CC, PT-II, LA, AC, PM). Locked until book 6 is finished.

Points needed: T(n) = 120 (n-1)^p1 on ladder I, and T(100+m) = LADDER1 + 120 m^p2 on ladder II.
The exponents are solved so that T(100) = LADDER1 and T(200) = LADDER2. The first gap stays 120 points
(one good session), so early levels match the old curve: L3 at ~365, L5 at ~1,100 marks.
LADDER1 and LADDER2 are estimates of the marks in books 1-6 and 7-11 (exercise count x average marks,
about 90% earned); retune them when more books are ingested.
"""
import math

LADDER1 = 190_000   # EA 3600x13, CME 450x15, SG 1800x20, PT-I 1600x18, DIC 1400x20, HA 2600x25, x0.9
LADDER2 = 125_000   # CC 1000x25, PT-II 800x22, LA 1500x22, AC 900x30, PM 1000x35, x0.9
FIRST_GAP = 120
P1 = math.log(LADDER1 / FIRST_GAP) / math.log(99)
P2 = math.log(LADDER2 / FIRST_GAP) / math.log(100)
MAX_LEVEL = 200

_names = [
    ("scribe", "Scribe", "Chronicler"), ("abacist", "Abacist", "Reckoner"), ("surveyor", "Surveyor", "Cartographer"),
    ("geometer", "Geometer", "Architect"), ("alchemist", "Alchemist", "Philosopher"), ("astronomer", "Astronomer", "Cosmographer"),
    ("navigator", "Navigator", "Admiral"), ("mage", "Mage", "Archmage"), ("wrangler", "Wrangler", "Senior Wrangler"),
    ("sage", "Sage", "Immortal"),
]
TIERS = [{"key": g, "name": n1, "ladder": 1, "from": i * 10 + 1, "to": i * 10 + 10} for i, (g, n1, _) in enumerate(_names)] + \
        [{"key": g, "name": n2, "ladder": 2, "from": 101 + i * 10, "to": 110 + i * 10} for i, (g, _, n2) in enumerate(_names)]


def tier(n: int) -> dict:
    return [t for t in TIERS if n >= t["from"]][-1]


def threshold(n: int) -> int:
    if n <= 100:
        return round(FIRST_GAP * (n - 1) ** P1)
    return LADDER1 + round(FIRST_GAP * (n - 100) ** P2)


def level_info(points: int, ladder2_open: bool = False) -> dict:
    top = MAX_LEVEL if ladder2_open else 100
    n = 1
    while n < top and threshold(n + 1) <= points:
        n += 1
    lo = threshold(n)
    hi = threshold(n + 1) if n < MAX_LEVEL else lo
    t = tier(n)
    return {
        "points": points,
        "level": n,
        "title": t["name"],
        "tier": t["key"],
        "ladder": t["ladder"],
        "floor": lo,
        "next": hi,
        "capped": n == top,
        "progress": 1.0 if n == top or hi == lo else min(1.0, (points - lo) / (hi - lo)),
    }


BASE = {1: 10, 2: 15, 3: 20, 4: 30, 5: 40}
THEORY_POINTS = 2


def exercise_points(difficulty: int, wrong_tries: int, claimed: bool = False) -> int:
    base = BASE.get(difficulty, 10)
    if claimed or wrong_tries > 0:
        return base // 2
    return base


def ladder(points: int, ladder2_open: bool = False) -> dict:
    cur = level_info(points, ladder2_open)
    tiers = [{**t, "levels": [{"level": n, "threshold": threshold(n)} for n in range(t["from"], t["to"] + 1)]} for t in TIERS]
    return {"current": cur, "tiers": tiers, "ladder2_open": ladder2_open}
