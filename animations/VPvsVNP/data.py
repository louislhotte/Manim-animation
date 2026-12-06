"""Every number the film shows, computed here and checked at import.

Nothing is typed in: the motif matrix is chosen once (its elimination stays in
whole numbers), and everything else follows from it or from a formula the film
names. Run ``python data.py`` to print the facts.
"""

from __future__ import annotations

import itertools
import math
import random
from fractions import Fraction

# --------------------------------------------------------------------------- #
# exact arithmetic
# --------------------------------------------------------------------------- #


def sign(p):
    """+1 for an even permutation, -1 for an odd one (count the inversions)."""
    s = 1
    for i in range(len(p)):
        for j in range(i + 1, len(p)):
            if p[i] > p[j]:
                s = -s
    return s


def perm_of(m):
    """The permanent, term by term (fine up to 8 x 8)."""
    n = len(m)
    return sum(math.prod(m[i][p[i]] for i in range(n)) for p in itertools.permutations(range(n)))


def det_by_terms(m):
    n = len(m)
    return sum(sign(p) * math.prod(m[i][p[i]] for i in range(n)) for p in itertools.permutations(range(n)))


def det_exact(m):
    """The determinant by elimination, exactly (fractions): fine for 31 x 31."""
    a = [[Fraction(x) for x in row] for row in m]
    n, d = len(a), Fraction(1)
    for c in range(n):
        piv = next((r for r in range(c, n) if a[r][c] != 0), None)
        if piv is None:
            return Fraction(0)
        if piv != c:
            a[c], a[piv] = a[piv], a[c]
            d = -d
        d *= a[c][c]
        for r in range(c + 1, n):
            f = a[r][c] / a[c][c]
            if f:
                a[r] = [x - f * y for x, y in zip(a[r], a[c], strict=True)]
    return d


# --------------------------------------------------------------------------- #
# 1 · the motif: one 3 x 3 square of numbers
# --------------------------------------------------------------------------- #
M = ((1, 2, 3), (2, 5, 3), (1, 4, 2))
NAMES = (("a", "b", "c"), ("d", "e", "f"), ("g", "h", "i"))

# the six picks (one entry per row and per column), the three even ones first
PICKS = sorted(itertools.permutations(range(3)), key=lambda p: (-sign(p), p))
SIGNS = [sign(p) for p in PICKS]
PRODUCTS = [math.prod(M[i][p[i]] for i in range(3)) for p in PICKS]
PERM = sum(PRODUCTS)
DET = sum(s * x for s, x in zip(SIGNS, PRODUCTS, strict=True))

assert SIGNS == [1, 1, 1, -1, -1, -1]
assert PERM == perm_of(M) == 75 and DET == det_by_terms(M) == det_exact(M) == 5
assert len(set(PRODUCTS)) == 6  # six different products: each tile reads as its own

# --------------------------------------------------------------------------- #
# 2 · elimination: the determinant stays, the permanent wanders
# --------------------------------------------------------------------------- #
# (target row, source row, multiplier): row[target] -= multiplier * row[source]
OPS = ((1, 0, 2), (2, 0, 1), (2, 1, 2))
STEPS = [M]
for t, s, k in OPS:
    cur = [list(r) for r in STEPS[-1]]
    cur[t] = [x - k * y for x, y in zip(cur[t], cur[s], strict=True)]
    STEPS.append(tuple(tuple(r) for r in cur))
STEP_PRODUCTS = [[math.prod(m[i][p[i]] for i in range(3)) for p in PICKS] for m in STEPS]
STEP_PERM = [sum(x) for x in STEP_PRODUCTS]
STEP_DET = [sum(s * x for s, x in zip(SIGNS, xs, strict=True)) for xs in STEP_PRODUCTS]
TRIANGLE = STEPS[-1]

assert all(d == DET for d in STEP_DET)  # the determinant never moves
assert all(a != b for a, b in zip(STEP_PRODUCTS[0], STEP_PRODUCTS[1], strict=True))  # "every product changes"
assert STEP_PERM == [75, -13, -7, 5]  # the permanent does: 75, then -13, -7, 5
assert all(TRIANGLE[r][c] == 0 for r in range(3) for c in range(r))  # a triangle
assert math.prod(TRIANGLE[k][k] for k in range(3)) == DET  # its diagonal is the determinant
assert sum(1 for x in STEP_PRODUCTS[-1] if x == 0) == 5  # five products are now zero
assert all(isinstance(x, int) for m in STEPS for r in m for x in r)  # whole numbers only

# --------------------------------------------------------------------------- #
# 2 · costs: elimination (about n^3), Ryser (more than 2^n), every term (n!)
# --------------------------------------------------------------------------- #
N_MAX = 50
COST_N = list(range(1, N_MAX + 1))
COST_ELIM = [n**3 for n in COST_N]
COST_RYSER = [2**n for n in COST_N]
COST_TERMS = [math.factorial(n) for n in COST_N]
assert COST_ELIM[-1] == 125_000
assert 10**15 < COST_RYSER[-1] < 2 * 10**15  # "more than a million billion"
assert 10**64 < COST_TERMS[-1] < 10**65  # 50! = 3.04e64

# --------------------------------------------------------------------------- #
# 3 · a circuit for the 3 x 3 determinant, and the same circuit for the permanent
# --------------------------------------------------------------------------- #
# Expansion along the first row: det = a(ei - fh) - b(di - fg) + c(dh - eg).
# Every gate adds or multiplies; a subtraction is an addition of (-1) times.
VAL = {NAMES[r][c]: M[r][c] for r in range(3) for c in range(3)}
GATES = (  # (name, op, left, right, weight of the right input: -1 makes it a minus)
    ("ei", "×", "e", "i", 1),
    ("fh", "×", "f", "h", 1),
    ("di", "×", "d", "i", 1),
    ("fg", "×", "f", "g", 1),
    ("dh", "×", "d", "h", 1),
    ("eg", "×", "e", "g", 1),
    ("m1", "+", "ei", "fh", -1),
    ("m2", "+", "di", "fg", -1),
    ("m3", "+", "dh", "eg", -1),
    ("t1", "×", "a", "m1", 1),
    ("t2", "×", "b", "m2", 1),
    ("t3", "×", "c", "m3", 1),
    ("s1", "+", "t1", "t2", -1),
    ("out", "+", "s1", "t3", 1),
)
MINUS_GATES = [g[0] for g in GATES if g[4] == -1]


def run_circuit(flip=False):
    """Every gate's value; ``flip`` turns each -1 into +1 (the permanent)."""
    v = dict(VAL)
    for name, op, x, y, w in GATES:
        w = 1 if flip else w
        v[name] = v[x] * v[y] if op == "×" else v[x] + w * v[y]
    return v


CIRCUIT_DET = run_circuit(False)
CIRCUIT_PERM = run_circuit(True)
assert CIRCUIT_DET["out"] == DET and CIRCUIT_PERM["out"] == PERM
assert len(GATES) == 14 and len(MINUS_GATES) == 4

# --------------------------------------------------------------------------- #
# 3 · VNP: a huge sum of easy terms (n! of them)
# --------------------------------------------------------------------------- #
FACT = {n: math.factorial(n) for n in range(1, 8)}
assert (FACT[3], FACT[4], FACT[5]) == (6, 24, 120)

# --------------------------------------------------------------------------- #
# 4 · signs alone: 2 x 2 yes, 3 x 3 never (all 512 sign patterns)
# --------------------------------------------------------------------------- #
# perm [[a, b], [c, d]] = ad + bc = det [[a, -b], [c, d]]
for a, b, c, d in itertools.product(range(-3, 4), repeat=4):
    assert a * d + b * c == det_by_terms(((a, -b), (c, d)))


def wrong_terms(pattern):
    """How many of the six determinant terms keep the wrong sign when the entries
    get the signs ``pattern`` (a 3 x 3 grid of +1 / -1): the permanent needs 0."""
    return sum(1 for p in PICKS if sign(p) * math.prod(pattern[i][p[i]] for i in range(3)) < 0)


PATTERNS = [tuple(tuple(s[3 * r : 3 * r + 3]) for r in range(3)) for s in itertools.product((1, -1), repeat=9)]
WRONG = [wrong_terms(pt) for pt in PATTERNS]
assert len(PATTERNS) == 512
assert min(WRONG) >= 1  # no sign pattern turns the determinant into the permanent
assert all(w % 2 == 1 for w in WRONG)  # always an odd number of minus signs
assert set(WRONG) == {1, 3, 5}
# why: every entry sits in exactly two of the six picks
assert all(sum(1 for p in PICKS if p[r] == c) == 2 for r in range(3) for c in range(3))

# a walk the film shows: flip entries one at a time, the count stays odd
FLIP_WALK = ((0, 0), (1, 1), (0, 2), (1, 2))


def walk_counts():
    pt = [[1] * 3 for _ in range(3)]
    out = [wrong_terms(pt)]
    for r, c in FLIP_WALK:
        pt[r][c] = -pt[r][c]
        out.append(wrong_terms(pt))
    return out


WALK_WRONG = walk_counts()
assert WALK_WRONG == [3, 3, 1, 3, 5]  # fix one and break one, fix two, break two, break two

# --------------------------------------------------------------------------- #
# 4 · a permanent in disguise: Grenet's determinant of size 2^n - 1
# --------------------------------------------------------------------------- #
# Vertices are the sets of columns used so far; picking column j for the next row
# goes from S to S + {j} with weight x[|S|][j]. Paths from {} to {all} are the
# picks, so the sum of their weights is the permanent. The determinant below (rows:
# every set but the full one; columns: every set but the empty one; 1 where row and
# column are the same set) equals that sum: Grenet (2011), dc(perm_n) <= 2^n - 1.


def grenet(n):
    """Entries ("x", r, c), ("1",) or None, with the row and column labels."""
    full = (1 << n) - 1
    rows = sorted([s for s in range(full)], key=lambda s: (bin(s).count("1"), s))
    cols = sorted([s for s in range(1, full + 1)], key=lambda s: (bin(s).count("1"), s))
    g = []
    for u in rows:
        row = []
        for v in cols:
            if v == u:
                row.append(("1",))
            elif v & u == u and bin(v ^ u).count("1") == 1:
                j = (v ^ u).bit_length() - 1
                row.append(("x", bin(u).count("1"), j))
            else:
                row.append(None)
        g.append(row)
    return g, rows, cols


def grenet_eval(g, x, one=1):
    return [[0 if e is None else (one if e[0] == "1" else x[e[1]][e[2]]) for e in row] for row in g]


def grenet_signed(n):
    """Grenet's square with the sign of its constants chosen so that the
    determinant is +perm (the sign of every term of the expansion is the same)."""
    g, rows, cols = grenet(n)
    rng = random.Random(n)
    x = [[rng.randint(-4, 4) for _ in range(n)] for _ in range(n)]
    while perm_of(x) == 0:
        x = [[rng.randint(-4, 4) for _ in range(n)] for _ in range(n)]
    for one in (1, -1):
        if det_exact(grenet_eval(g, x, one)) == perm_of(x):
            return g, rows, cols, one
    raise AssertionError(f"no sign works for n = {n}")


GRENET = {}
for _n in (2, 3, 4, 5):
    _g, _rows, _cols, _one = grenet_signed(_n)
    assert len(_g) == 2**_n - 1
    _rng = random.Random(100 + _n)
    for _ in range(3):  # three random integer matrices, exactly
        _x = [[_rng.randint(-5, 5) for _ in range(_n)] for _ in range(_n)]
        assert det_exact(grenet_eval(_g, _x, _one)) == perm_of(_x), _n
    GRENET[_n] = {"entries": _g, "rows": _rows, "cols": _cols, "one": _one}

G3 = GRENET[3]
assert G3["one"] == 1  # the 7 x 7 square needs only 0, 1 and the nine entries
assert det_exact(grenet_eval(G3["entries"], M)) == PERM == 75  # the motif's permanent
G_SIZES = {n: 2**n - 1 for n in range(2, 8)}
assert (G_SIZES[3], G_SIZES[4], G_SIZES[5]) == (7, 15, 31)


def set_label(s, n=3):
    """"{}", "1", "12", ... (columns counted from 1)."""
    return "".join(str(j + 1) for j in range(n) if s >> j & 1) or "∅"


# --------------------------------------------------------------------------- #
# 5 · the claimed bound against powers of m (log-log picture)
# --------------------------------------------------------------------------- #
# Anthropic's Theorem 1.1: more than m^(c (log2 m)^(1/3)) gates, for some c > 0 the
# paper does not print. In log2 units: log2(gates) > c * (log2 m)^(4/3), a curve
# whose slope (log2 m)^(1/3) * c * 4/3 keeps growing, while m^k is a line of slope k.
def claimed_log2(L, c=1.0):
    return c * L ** (4 / 3)


def old_log2(L):  # m^2 log2 m (Baur & Strassen 1983, for the m x m permanent)
    return 2 * L + math.log2(max(L, 1e-9))


def exponent_at(L, c=1.0):
    """The exponent of m in the claimed bound, c (log2 m)^(1/3)."""
    return c * L ** (1 / 3)


assert abs(exponent_at(27) - 3) < 1e-9 and abs(exponent_at(1000) - 10) < 1e-9
# with c = 1 the curve passes m^3 at log2 m = 27 and m^10 at log2 m = 1000
assert abs(claimed_log2(27) - 3 * 27) < 1e-9

# --------------------------------------------------------------------------- #
# dates and sources
# --------------------------------------------------------------------------- #
FACTS = {
    "valiant": "L. G. Valiant, Completeness classes in algebra, STOC 1979",
    "ryser": "H. J. Ryser, Combinatorial Mathematics, 1963",
    "grenet": "B. Grenet, An upper bound for the permanent versus determinant problem, 2011",
    "abv": "J. Alper, T. Bogart, M. Velasco, Found. Comput. Math. 2017: dc(perm_3) = 7",
    "mr": "T. Mignon, N. Ressayre, IMRN 2004: dc(perm_n) >= n^2/2",
    "anthropic": "Claude (Anthropic), VP ≠ VNP over every field, 23 Nov 2026, 70 pages",
    "openai": "OpenAI, VP and VNP are different, 23 Nov 2026",
}

if __name__ == "__main__":
    print("M =", M, " perm =", PERM, " det =", DET)
    print("picks:", PICKS)
    print("products:", PRODUCTS, "signs:", SIGNS)
    for m, p, d in zip(STEPS, STEP_PERM, STEP_DET, strict=True):
        print(m, "perm", p, "det", d)
    print("circuit det:", CIRCUIT_DET)
    print("circuit perm:", CIRCUIT_PERM)
    print("wrong-term counts:", sorted(set(WRONG)), "walk:", WALK_WRONG)
    for n, g in GRENET.items():
        print(n, len(g["entries"]), "one =", g["one"])
    for row in G3["entries"]:
        print(["." if e is None else ("1" if e[0] == "1" else NAMES[e[1]][e[2]]) for e in row])
    print([set_label(s) for s in G3["rows"]], [set_label(s) for s in G3["cols"]])
