"""Answer checking: compare a typed LaTeX answer with the book's answer.

check(user_latex, key_latex, kind, alts) -> {"verdict": ..., "message": ...}
Verdicts: correct | wrong | wrong_form | unparsed.
wrong_form and unparsed do not count as a try.
"""
from __future__ import annotations

import random
import re
from concurrent.futures import ProcessPoolExecutor, TimeoutError as FutTimeout

import sympy as sp

_pool: ProcessPoolExecutor | None = None
TIMEOUT_S = 4


# ---------- parsing ----------

def normalise(s: str) -> str:
    s = s.strip().strip("$").strip()
    s = re.sub(r"\\left|\\right", "", s)
    s = re.sub(r"\\[,;:!]|\\quad|\\qquad|~", " ", s)
    s = s.replace("\\dfrac", "\\frac").replace("\\tfrac", "\\frac")
    s = s.replace("\\times", "\\cdot").replace("×", "\\cdot").replace("−", "-")
    s = re.sub(r"\\text\{\s*\}", "", s)
    # \frac52 and \frac{5}2 shorthand -> \frac{5}{2}
    s = re.sub(r"\\frac\s*([0-9a-zA-Z])\s*([0-9a-zA-Z])", r"\\frac{\1}{\2}", s)
    s = re.sub(r"\\frac(\{[^{}]*\})\s*([0-9a-zA-Z])", r"\\frac\1{\2}", s)
    # mixed numbers: 5\frac{1}{3} -> (5+\frac{1}{3})
    s = re.sub(r"(?<![0-9.^{])(\d+)\s*\\frac\{(\d+)\}\{(\d+)\}", r"(\1+\\frac{\2}{\3})", s)
    s = s.rstrip(".").strip()
    return s


def brace_d(s: str) -> str:
    """Write a lone letter d as {d}, so 'dc' is not read as a differential."""
    out, i = [], 0
    while i < len(s):
        m = re.match(r"\\text\{[^}]*\}|\\[a-zA-Z]+", s[i:])
        if m:
            out.append(m.group(0))
            i += m.end()
            continue
        out.append("{d}" if s[i] == "d" else s[i])
        i += 1
    return "".join(out)


def parse(s: str) -> sp.Basic:
    from latex2sympy2_extended import latex2sympy

    s = brace_d(normalise(s))
    if not s:
        raise ValueError("empty")
    return latex2sympy(s)


def split_top(s: str, seps=(",", ";")) -> list[str]:
    """Split on separators that are not inside brackets."""
    out, depth, cur = [], 0, ""
    i = 0
    while i < len(s):
        c = s[i]
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        if depth == 0 and (c in seps or s.startswith("\\text{or}", i) or s.startswith("\\text{ or }", i)):
            out.append(cur)
            cur = ""
            if c == "\\":
                i = s.index("}", i)
        else:
            cur += c
        i += 1
    out.append(cur)
    return [p.strip() for p in out if p.strip()]


# ---------- comparison ----------

def equal(a: sp.Basic, b: sp.Basic) -> bool:
    try:
        d = sp.simplify(sp.expand(a - b))
        if d == 0:
            return True
    except Exception:
        pass
    syms = sorted((a.free_symbols | b.free_symbols), key=str)
    rnd = random.Random(7)
    for _ in range(6):
        vals = {x: sp.Rational(rnd.randint(11, 97), rnd.randint(3, 13)) for x in syms}
        try:
            va = complex(sp.N(a.subs(vals), 30))
            vb = complex(sp.N(b.subs(vals), 30))
        except Exception:
            return False
        if abs(va - vb) > 1e-9 * max(1.0, abs(vb)):
            return False
    return True


def is_factored(e: sp.Basic) -> bool:
    """True when the expression is written as a product (not a sum)."""
    if isinstance(e, sp.Add):
        # allow a leading minus sign: -(x-1)(x+2) parses as Mul(-1, ...)
        return False
    return isinstance(e, (sp.Mul, sp.Pow, sp.Symbol)) or e.is_number


def _rhs(e):
    """For 'x = 3' keep the 3."""
    if isinstance(e, sp.Equality):
        return e.rhs
    return e


def _values(s: str) -> list[sp.Basic]:
    return [_rhs(parse(p)) for p in split_top(normalise(s))]


def _compare(user: str, key: str, kind: str) -> str:
    if kind == "text":
        n = lambda t: re.sub(r"[^a-z0-9+\-]", "", re.sub(r"\\text\{([^}]*)\}", r"\1", normalise(t)).lower())
        return "correct" if n(user) == n(key) else "wrong"

    if kind in ("equation", "tuple", "set"):
        try:
            u = _values(user)
        except Exception:
            return "unparsed"
        k = _values(key)
        if len(u) != len(k):
            return "wrong"
        if kind == "tuple":
            return "correct" if all(equal(a, b) for a, b in zip(u, k)) else "wrong"
        rest = list(k)
        for a in u:
            hit = next((b for b in rest if equal(a, b)), None)
            if hit is None:
                return "wrong"
            rest.remove(hit)
        return "correct"

    try:
        u = _rhs(parse(user))
    except Exception:
        return "unparsed"
    k = _rhs(parse(key))
    if not equal(u, k):
        return "wrong"
    if kind == "factored" and not is_factored(u):
        return "wrong_form"
    return "correct"


def _check(user: str, key: str, kind: str, alts: list[str]) -> str:
    best = "wrong"
    for k in [key, *alts]:
        if not k:
            continue
        try:
            v = _compare(user, k, kind)
        except Exception:
            v = "wrong"
        if v == "correct":
            return v
        if v in ("unparsed", "wrong_form"):
            best = v
    return best


MESSAGES = {
    "correct": "Correct.",
    "wrong": "Not equal to the book's answer.",
    "wrong_form": "Equal, but not in the form asked for. This does not count as a try.",
    "unparsed": "I cannot read that expression. Check the brackets. This does not count as a try.",
    "empty": "Type your answer first.",
}


def check(user: str, key: str | None, kind: str = "expr", alts: list[str] | None = None) -> dict:
    global _pool
    if not user or not user.strip():
        return {"verdict": "unparsed", "message": MESSAGES["empty"]}
    if not key:
        return {"verdict": "unparsed", "message": "This exercise has no answer key yet."}
    if _pool is None:
        _pool = ProcessPoolExecutor(max_workers=2)
    try:
        v = _pool.submit(_check, user, key, kind, alts or []).result(timeout=TIMEOUT_S)
    except FutTimeout:
        _pool.shutdown(wait=False, cancel_futures=True)
        _pool = None
        v = "unparsed"
    return {"verdict": v, "message": MESSAGES[v]}
