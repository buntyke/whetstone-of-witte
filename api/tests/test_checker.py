import pytest

from app.checker import check

CASES = [
    # (user, key, kind, expected)
    ("(x+3)(x+8)", "(x+3)(x+8)", "factored", "correct"),
    ("(x+8)(x+3)", "(x+3)(x+8)", "factored", "correct"),
    ("\\left(x+8\\right)\\left(x+3\\right)", "(x+3)(x+8)", "factored", "correct"),
    ("x^2+11x+24", "(x+3)(x+8)", "factored", "wrong_form"),
    ("(x+2)(x+12)", "(x+3)(x+8)", "factored", "wrong"),
    ("-(1-x)(x+2)", "(x-1)(x+2)", "factored", "correct"),
    ("12", "12", "numeric", "correct"),
    ("\\frac{3}{4}", "\\frac{6}{8}", "numeric", "correct"),
    ("0.75", "\\frac{3}{4}", "numeric", "correct"),
    ("13", "12", "numeric", "wrong"),
    ("2a^2b", "2ba^2", "expr", "correct"),
    ("a\\cdot b + c", "c + ab", "expr", "correct"),
    ("a+b)", "a+b", "expr", "unparsed"),
    ("", "a+b", "expr", "unparsed"),
    ("x=3, x=-\\frac{5}{2}", "3, -\\frac{5}{2}", "equation", "correct"),
    ("-\\frac52, 3", "3, -\\frac{5}{2}", "equation", "correct"),
    ("3", "3, -\\frac{5}{2}", "equation", "wrong"),
    ("x=2, y=3", "2, 3", "tuple", "correct"),
    ("3, 2", "2, 3", "tuple", "wrong"),
    ("\\sqrt{8}", "2\\sqrt{2}", "expr", "correct"),
    ("\\frac{16}{3}", "5\\frac{1}{3}", "numeric", "correct"),
    ("5\\frac{1}{3}", "\\frac{16}{3}", "numeric", "correct"),
    ("\\frac{5}{3}", "5\\frac{1}{3}", "numeric", "wrong"),
    ("-43dcba", "-43abcd", "expr", "correct"),
    ("\\frac{d}{2}+d^2", "d^2+\\frac{d}{2}", "expr", "correct"),
    ("30 BC", "30\\text{ B.C.}", "text", "correct"),
    ("\\text{Impossible}", "\\text{impossible}", "text", "correct"),
]


@pytest.mark.parametrize("user,key,kind,expected", CASES)
def test_check(user, key, kind, expected):
    assert check(user, key, kind)["verdict"] == expected
