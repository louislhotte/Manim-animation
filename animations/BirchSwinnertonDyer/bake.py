"""bake.py: every number the film draws, computed here and asserted.

    ~/.cache/manimx/venv/bin/python bake.py            # -> facts.json (tracked)
    ~/.cache/manimx/venv/bin/python bake.py --fetch    # also re-download the paper (data/),
                                                       # re-check its page count, redo assets/

Five elliptic curves over the rationals (a hero and one of each rank 0..3), all in
pure Python / NumPy / SciPy, with one small C program for the point counts:

  * rational points: the multiples of the hero's generator (exact fractions), the
    canonical heights and the Gram matrices of the generators (the Mordell-Weil
    lattices the film draws);
  * points modulo p: a_p = p + 1 - #E(F_p) for every prime up to ``X`` (C, cached in
    the git-ignored ``data/``), the solutions modulo a few small primes;
  * the two experiments: the product of #E(F_p)/p of Birch and Swinnerton-Dyer, and
    the weighted sum over prime powers T_L of the December 2026 paper (its page 5);
  * the L-functions near s = 1 (incomplete-gamma series; conductor and sign checked
    by the functional equation), with their derivatives at 1;
  * Tunnell's count for congruent numbers (the paper's Corollary 16.7).

Reference values (conductor, sign, L^(r)(1), regulators) were computed once with
PARI/GP 2.15.4 (``ellglobalred``, ``ellrootno``, ``ellanalyticrank``, ``ellheightmatrix``)
and are asserted against below: the bake itself does not need PARI.
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
from fractions import Fraction as Fr
from pathlib import Path

import numpy as np
from scipy.special import gamma, gammaincc

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
X = 1_000_000  # point counts for every prime up to here

# a = [a1, a2, a3, a4, a6]; N, sign, L^(r)(1) and reg from PARI (see the docstring)
CURVES = {
    "hero": dict(a=[0, 0, 0, -1, 1], N=92, rank=1, eps=-1, lead=0.703357491984635,
                 gens=[(1, 1)], eq="y² = x³ − x + 1"),
    "r0": dict(a=[0, -1, 1, 0, 0], N=11, rank=0, eps=1, lead=0.253841860855911,
               gens=[], eq="y² + y = x³ − x²"),
    "r1": dict(a=[0, 0, 1, -1, 0], N=37, rank=1, eps=-1, lead=0.305999773834052,
               gens=[(0, 0)], eq="y² + y = x³ − x"),
    "r2": dict(a=[0, 1, 1, -2, 0], N=389, rank=2, eps=1, lead=1.51863300057685,
               gens=[(-1, 1), (0, 0)], eq="y² + y = x³ + x² − 2x"),
    "r3": dict(a=[0, 0, 1, -7, 6], N=5077, rank=3, eps=-1, lead=10.3910994007158,
               gens=[(-2, 3), (-1, 3), (0, 2)], eq="y² + y = x³ − 7x + 6"),
}
ORDER = ["hero", "r0", "r1", "r2", "r3"]
REG = {"r1": 0.0511114082399688, "r2": 0.152460177943144, "r3": 0.417143558758384}


# ---- the group law, over the rationals ------------------------------------- #
class Curve:
    def __init__(self, a):
        self.a1, self.a2, self.a3, self.a4, self.a6 = (Fr(v) for v in a)

    def on(self, P):
        if P is None:
            return True
        x, y = P
        return y * y + self.a1 * x * y + self.a3 * y == x**3 + self.a2 * x * x + self.a4 * x + self.a6

    def neg(self, P):
        if P is None:
            return None
        x, y = P
        return (x, -y - self.a1 * x - self.a3)

    def add(self, P, Q):
        if P is None:
            return Q
        if Q is None:
            return P
        (x1, y1), (x2, y2) = P, Q
        if x1 == x2:
            if y1 + y2 + self.a1 * x2 + self.a3 == 0:
                return None
            d = 2 * y1 + self.a1 * x1 + self.a3
            lam = (3 * x1 * x1 + 2 * self.a2 * x1 + self.a4 - self.a1 * y1) / d
            nu = (-(x1**3) + self.a4 * x1 + 2 * self.a6 - self.a3 * y1) / d
        else:
            lam = (y2 - y1) / (x2 - x1)
            nu = (y1 * x2 - y2 * x1) / (x2 - x1)
        x3 = lam * lam + self.a1 * lam - self.a2 - x1 - x2
        y3 = -(lam + self.a1) * x3 - nu - self.a3
        return (x3, y3)

    def mul(self, n, P):
        if n < 0:
            return self.mul(-n, self.neg(P))
        R, Q = None, P
        while n:
            if n & 1:
                R = self.add(R, Q)
            Q = self.add(Q, Q)
            n >>= 1
        return R

    def height(self, P, k=9):
        """Canonical height, normalised as lim h(x(2^k P)) / 4^k (the one in which the
        regulators of the LMFDB and of PARI's ``ellheight`` are given)."""
        if P is None:
            return 0.0
        Q = P
        for _ in range(k):
            Q = self.add(Q, Q)
            if Q is None:
                return 0.0
        x = Q[0]
        return math.log(max(abs(x.numerator), abs(x.denominator))) / 4**k

    def gram(self, gens):
        P = [tuple(Fr(c) for c in g) for g in gens]
        h = [self.height(p) for p in P]
        G = np.zeros((len(P), len(P)))
        for i in range(len(P)):
            G[i, i] = h[i]
            for j in range(i):
                G[i, j] = G[j, i] = (self.height(self.add(P[i], P[j])) - h[i] - h[j]) / 2
        return G


# ---- points modulo p (C: the only heavy loop) ------------------------------ #
C_SRC = r"""
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
/* a_p = p + 1 - #E(F_p) for every prime p <= X and every curve given, by counting:
   for odd p, complete the square: (2y + a1 x + a3)^2 = 4x^3 + b2 x^2 + 2 b4 x + b6,
   so #E(F_p) = p + 1 + sum over x of the quadratic character of the right-hand side.
   The cubic is stepped by finite differences and the squares by (i+1)^2 = i^2 + 2i + 1:
   no division in the inner loops. Output: int32, primes in order, curves interleaved. */
int main(int argc, char **argv) {
  long X = atol(argv[1]);
  int n = (argc - 2) / 5;
  char *comp = calloc(X + 1, 1);
  unsigned char *qr = malloc(X + 1);
  for (long p = 2; p <= X; p++) {
    if (comp[p]) continue;
    for (long q = p * p; q <= X; q += p) comp[q] = 1;
    if (p > 2) {
      memset(qr, 0, p);
      long sq = 1, odd = 3;
      for (long i = 1; i <= (p - 1) / 2; i++) {
        qr[sq] = 1;
        sq += odd; while (sq >= p) sq -= p;
        odd += 2; if (odd >= p) odd -= p;
      }
    }
    for (int c = 0; c < n; c++) {
      long a1 = atol(argv[2 + 5 * c]), a2 = atol(argv[3 + 5 * c]), a3 = atol(argv[4 + 5 * c]);
      long a4 = atol(argv[5 + 5 * c]), a6 = atol(argv[6 + 5 * c]);
      int32_t ap;
      if (p == 2) {
        int cnt = 1;
        for (long x = 0; x < 2; x++) for (long y = 0; y < 2; y++)
          if ((((y * y + a1 * x * y + a3 * y - (x * x * x + a2 * x * x + a4 * x + a6)) % 2) + 2) % 2 == 0) cnt++;
        ap = 3 - cnt;
      } else {
        long b2 = a1 * a1 + 4 * a2, b4 = 2 * a4 + a1 * a3, b6 = a3 * a3 + 4 * a6;
        long B2 = ((b2 % p) + p) % p, B4 = (((2 * b4) % p) + p) % p, B6 = ((b6 % p) + p) % p;
        long g = B6, d1 = (4 + B2 + B4) % p, d2 = (24 + 2 * B2) % p, d3 = 24 % p, s = 0;
        for (long x = 0; x < p; x++) {
          if (g) s += qr[g] ? 1 : -1;
          g += d1; if (g >= p) g -= p;
          d1 += d2; if (d1 >= p) d1 -= p;
          d2 += d3; if (d2 >= p) d2 -= p;
        }
        ap = (int32_t)(-s);
      }
      fwrite(&ap, 4, 1, stdout);
    }
  }
  return 0;
}
"""


def primes_upto(n):
    sieve = np.ones(n + 1, dtype=bool)
    sieve[:2] = False
    for p in range(2, int(n**0.5) + 1):
        if sieve[p]:
            sieve[p * p :: p] = False
    return np.flatnonzero(sieve)


def count_points():
    """a_p for every prime up to X and every curve: (primes, {name: int array})."""
    DATA.mkdir(exist_ok=True)
    primes = primes_upto(X)
    cache = DATA / f"ap_{X}.npy"
    key = json.dumps([CURVES[k]["a"] for k in ORDER])
    stamp = DATA / f"ap_{X}.key"
    if not (cache.exists() and stamp.exists() and stamp.read_text() == key):
        src, exe = DATA / "ap.c", DATA / "ap"
        src.write_text(C_SRC)
        subprocess.run(["cc", "-O2", "-o", str(exe), str(src)], check=True)
        args = [str(v) for k in ORDER for v in CURVES[k]["a"]]
        print(f"counting points modulo every prime up to {X:,} (a few minutes) ...", flush=True)
        raw = subprocess.run([str(exe), str(X), *args], check=True, capture_output=True).stdout
        np.save(cache, np.frombuffer(raw, dtype="<i4").reshape(len(primes), len(ORDER)))
        stamp.write_text(key)
    table = np.load(cache)
    assert table.shape == (len(primes), len(ORDER))
    return primes, {k: table[:, i].astype(np.int64) for i, k in enumerate(ORDER)}


def affine_points(a, p):
    a1, a2, a3, a4, a6 = a
    return [(x, y) for x in range(p) for y in range(p)
            if (y * y + a1 * x * y + a3 * y - (x**3 + a2 * x * x + a4 * x + a6)) % p == 0]


# ---- the L-function -------------------------------------------------------- #
def coefficients(primes, ap, N, M):
    """a_n for n <= M, from the a_p (multiplicative; bad primes: a_{p^k} = a_p^k)."""
    a = np.zeros(M + 1)
    a[1] = 1.0
    for p, t in zip(primes, ap):
        p, t = int(p), int(t)
        if p > M:
            break
        pw, prev2, prev1 = p, 1.0, float(t)  # a_{p^0}, a_{p^1}
        powers = [(p, float(t))]
        while pw * p <= M:
            pw *= p
            nxt = t * prev1 - (0 if N % p == 0 else p) * prev2
            prev2, prev1 = prev1, nxt
            powers.append((pw, nxt))
        base = a.copy()
        for q, v in powers:  # n = q * m with p not dividing m
            ms = np.arange(1, M // q + 1)
            ms = ms[ms % p != 0]
            a[q * ms] = v * base[ms]
    return a


def Lambda(s, a_n, N, eps, A=1.0):
    """The completed L-function, from the modular form's integral split at A."""
    n = np.arange(1, len(a_n))
    c = 2 * math.pi * n / math.sqrt(N)
    s = np.atleast_1d(np.asarray(s, dtype=float))[:, None]
    up = c ** (-s) * gammaincc(s, c * A) * gamma(s)
    lo = c ** (-(2 - s)) * gammaincc(2 - s, c / A) * gamma(2 - s)
    return ((up + eps * lo) * a_n[1:]).sum(axis=1)


def L_of(s, a_n, N, eps):
    s = np.atleast_1d(np.asarray(s, dtype=float))
    return Lambda(s, a_n, N, eps) * (2 * math.pi) ** s * N ** (-s / 2) / gamma(s)


def derivatives_at_one(a_n, N, eps, order=3):
    """L, L', L'', L''' at s = 1, from a Chebyshev interpolant on [0.6, 1.4]."""
    nodes = np.cos(np.pi * (np.arange(33) + 0.5) / 33) * 0.4 + 1.0
    poly = np.polynomial.Chebyshev.fit(nodes, L_of(nodes, a_n, N, eps), 28, domain=[0.6, 1.4])
    return [float(poly.deriv(k)(1.0)) if k else float(poly(1.0)) for k in range(order + 1)]


# ---- congruent numbers: Tunnell's count (Corollary 16.7 of the paper) ------- #
def squarefree_part(n):
    d = 2
    while d * d <= n:
        while n % (d * d) == 0:
            n //= d * d
        d += 1
    return n


def tunnell(n):
    """(R8, R32) for squarefree n: #{x^2 + t y^2 + u z^2 = m}, (m, t) = (n, 2) or (n/2, 4)."""
    m, t = (n, 2) if n % 2 else (n // 2, 4)
    out = []
    for u in (8, 32):
        r = int(math.isqrt(m)) + 1
        out.append(sum(1 for x in range(-r, r + 1) for y in range(-r, r + 1) for z in range(-r, r + 1)
                       if x * x + t * y * y + u * z * z == m))
    return tuple(out)


def main():
    facts = {"X": X, "curves": {}}
    primes, AP = count_points()
    logp = np.log(primes)
    n_primes = len(primes)
    assert n_primes == 78498 if X == 1_000_000 else True

    # sample points of the two experiments: log-spaced cut-offs
    cut = np.unique(np.round(np.exp(np.linspace(math.log(5), math.log(X), 420)))).astype(int)
    Lgrid = np.round(np.arange(1.6, math.log(X) + 1e-9, 0.04), 4)

    for name in ORDER:
        c = CURVES[name]
        a, N, r, eps = c["a"], c["N"], c["rank"], c["eps"]
        E = Curve(a)
        ap = AP[name]
        good = np.array([N % int(p) != 0 for p in primes[:2000]] + [True] * (n_primes - 2000))
        assert np.all(np.abs(ap[good]) <= 2 * np.sqrt(primes[good]) + 1e-9), "Hasse bound"
        for p in (3, 5, 7, 11, 13):  # the C counts against a brute-force count
            i = int(np.searchsorted(primes, p))
            assert int(ap[i]) == p + 1 - (len(affine_points(a, p)) + 1), (name, p)

        # 1. Birch and Swinnerton-Dyer's product over the good primes
        Np = primes + 1 - ap
        logprod = np.cumsum(np.where(good, np.log(Np / primes), 0.0))
        idx = np.searchsorted(primes, cut, side="right") - 1
        product = [[int(x), round(float(logprod[i]), 5)] for x, i in zip(cut, idx)]

        # 2. the paper's weighted sum over prime powers (page 5):
        #    T_L = -(2/L^2) sum_{p good, p^j < e^L} (L - j log p) A(p^j) log p / p^j
        ev_l, ev_w = [], []
        for p, t, lp, ok in zip(primes, ap, logp, good):
            if not ok:
                continue
            p, t = int(p), int(t)
            prev2, prev1, q, j = 2, t, p, 1  # A(1) = 2, A(p) = a_p
            while q <= X:
                ev_l.append(j * lp)
                ev_w.append(prev1 * lp / q)
                prev2, prev1 = prev1, t * prev1 - p * prev2
                q *= p
                j += 1
        o = np.argsort(ev_l)
        ev_l, ev_w = np.array(ev_l)[o], np.array(ev_w)[o]
        c0, c1 = np.cumsum(ev_w), np.cumsum(ev_w * ev_l)
        k = np.searchsorted(ev_l, Lgrid, side="left") - 1
        T = -(2 / Lgrid**2) * (Lgrid * c0[k] - c1[k])
        Lmax = float(Lgrid[-1])
        # Corollary 16.1: T_L = r + 2 (log(2 pi / sqrt N) + gamma) / L + O(1 / L^2)
        drift = 2 * (math.log(2 * math.pi / math.sqrt(N)) + np.euler_gamma) / Lmax
        assert abs(T[-1] - (r + drift)) < 0.12, (name, T[-1], r + drift)
        assert round(float(T[-1])) == r or abs(drift) > 0.2, (name, T[-1])

        # 3. the L-function on the real line near 1
        a_n = coefficients(primes, ap, N, 4000)
        l13 = [Lambda(1.3, a_n, N, eps, A)[0] for A in (1.0, 1.25)]
        assert abs(l13[0] - l13[1]) < 1e-9 * max(1, abs(l13[0])), (name, "functional equation", l13)
        wrong = [Lambda(1.3, a_n, N, -eps, A)[0] for A in (1.0, 1.25)]
        assert abs(wrong[0] - wrong[1]) > 1e-4, (name, "the other sign should fail")
        D = derivatives_at_one(a_n, N, eps)
        for kk in range(r):
            assert abs(D[kk]) < 1e-6, (name, kk, D)
        assert abs(D[r] - c["lead"]) < 1e-6 * max(1, abs(c["lead"])), (name, D, c["lead"])
        sgrid = np.round(np.linspace(0.3, 1.7, 141), 4)
        Ls = L_of(sgrid, a_n, N, eps)

        # 4. rational points: heights and the lattice
        gens = [tuple(Fr(v) for v in g) for g in c["gens"]]
        assert all(E.on(g) for g in gens)
        G = E.gram(c["gens"]) if gens else np.zeros((0, 0))
        reg = float(np.linalg.det(G)) if gens else 1.0
        if name in REG:
            assert abs(reg - REG[name]) < 2e-5, (name, reg)
        basis = np.linalg.cholesky(G).tolist() if gens else []

        facts["curves"][name] = {
            "a": a, "eq": c["eq"], "N": N, "rank": r, "eps": eps,
            "gens": c["gens"], "gram": np.round(G, 6).tolist(), "reg": round(reg, 6),
            "basis": np.round(np.array(basis), 6).tolist() if gens else [],
            "L_at_1": [round(v, 8) for v in D],
            "L": [[float(s), round(float(v), 6)] for s, v in zip(sgrid, Ls)],
            "product": product,
            "T": [[float(l), round(float(t), 5)] for l, t in zip(Lgrid, T)],
            "T_last": round(float(T[-1]), 4),
            "ap_small": {str(int(p)): int(t) for p, t in zip(primes[:25], ap[:25])},
        }
        print(f"{name:5s} N={N:5d} rank {r}  T_L(L={Lmax:.2f}) = {T[-1]:+.3f}   "
              f"L^(k)(1) = {[round(v, 6) for v in D]}   reg = {reg:.6f}", flush=True)

    # ---- the hero: its points, exactly -------------------------------------- #
    hero = CURVES["hero"]
    E = Curve(hero["a"])
    P = (Fr(1), Fr(1))
    multiples = []
    Q = None
    for n in range(1, 41):
        Q = E.add(Q, P)
        assert E.on(Q)
        x, y = Q
        multiples.append({
            "n": n,
            "x": [str(x.numerator), str(x.denominator)], "y": [str(y.numerator), str(y.denominator)],
            "xf": float(x), "yf": float(y),
            "digits": len(str(max(abs(x.numerator), x.denominator))),
        })
    assert [m["x"] for m in multiples[:6]] == [["1", "1"], ["-1", "1"], ["0", "1"], ["3", "1"], ["5", "1"], ["1", "4"]]
    assert multiples[5]["y"] == ["7", "8"]  # a non-integral multiple: P has infinite order (Nagell-Lutz)
    hh = E.height(P)
    # the digits of x(nP) grow like n^2: h(x(nP)) = hh * n^2 + O(1)
    assert abs(math.log(int(multiples[39]["x"][0]) if abs(int(multiples[39]["x"][0])) > int(multiples[39]["x"][1])
                        else int(multiples[39]["x"][1])) / (hh * 1600) - 1) < 0.02
    # two independent points of the rank 2 curve whose directions in the lattice are nearly
    # perpendicular (scene 9): P and -P - 3Q
    c2 = CURVES["r2"]
    E2 = Curve(c2["a"])
    g1, g2 = [tuple(Fr(v) for v in g) for g in c2["gens"]]
    u, w = (1, 0), (-1, -3)
    Pu = E2.add(E2.mul(u[0], g1), E2.mul(u[1], g2))
    Pw = E2.add(E2.mul(w[0], g1), E2.mul(w[1], g2))
    G2 = np.array(facts["curves"]["r2"]["gram"])
    cos = float(np.array(u) @ G2 @ np.array(w) / math.sqrt((np.array(u) @ G2 @ np.array(u)) * (np.array(w) @ G2 @ np.array(w))))
    assert E2.on(Pu) and E2.on(Pw) and Pu == (Fr(-1), Fr(1)) and Pw == (Fr(5, 4), Fr(5, 8)), (Pu, Pw)
    assert abs(math.degrees(math.acos(cos)) - 84.2) < 0.2, cos
    facts["curves"]["r2"]["pair"] = {"u": list(u), "w": list(w), "Pu": [-1.0, 1.0], "Pw": [1.25, 0.625],
                                     "labels": ["(−1, 1)", "(5/4, 5/8)"], "angle": round(math.degrees(math.acos(cos)), 1)}

    facts["hero"] = {
        "P": [1, 1], "height": round(hh, 6), "multiples": multiples,
        "mod": {str(p): {"points": affine_points(hero["a"], p),
                         "N": len(affine_points(hero["a"], p)) + 1,
                         "a": p + 1 - (len(affine_points(hero["a"], p)) + 1)}
                for p in (5, 7, 11, 13, 17, 19)},
    }
    print("hero: canonical height of (1, 1) =", round(hh, 6),
          "| N_p:", {p: v["N"] for p, v in facts["hero"]["mod"].items()})

    # ---- congruent numbers --------------------------------------------------- #
    known = [5, 6, 7, 13, 14, 15, 20, 21, 22, 23, 24, 28, 29, 30, 31, 34, 37, 38, 39, 41, 45, 46, 47,
             52, 53, 54, 55, 56, 60, 61, 62, 63, 65, 69, 70, 71, 77, 78, 79, 80]  # OEIS A003273
    rows = []
    for n in range(1, 81):
        m = squarefree_part(n)
        r8, r32 = tunnell(m)
        rows.append({"n": n, "squarefree": m, "R8": r8, "R32": r32, "congruent": r8 == 2 * r32})
    assert [row["n"] for row in rows if row["congruent"]] == known
    assert tunnell(34) == (8, 4)  # the paper's Example 16.8
    facts["congruent"] = rows
    # triangles: legs a, b, hypotenuse c with area n (exact)
    tri = {"6": ["3", "4", "5"], "5": ["3/2", "20/3", "41/6"], "7": ["35/12", "24/5", "337/60"],
           "34": ["24", "17/6", "145/6"]}
    for n, (a, b, c) in tri.items():
        a, b, c = Fr(a), Fr(b), Fr(c)
        assert a * a + b * b == c * c and a * b / 2 == int(n), n
    facts["triangles"] = tri

    # ---- what was looked up, not computed (21 Dec 2026) ----------------------- #
    facts["sources"] = {
        "checked_on": "2026-12-21",
        "repo": "github.com/openai/math",
        "commit_utc": "2026-12-20T00:51:35Z",  # author date of "Add December 19 mathematics manuscripts ..."
        "edition": "December 19, 2026",
        # the six papers the rank proof stands on (its page 11): itself, [36], [34], [66], [67], [35]
        "pages": {"bsd": 896, "elliptic_rh": 988, "sha": 606, "atg": 104, "adelic": 162, "dedekind": 145},
        "statement_written": "2026-10-22",  # formal-conjectures cf32a611: the present wording of WeakBSD / weakBSD
        "parts": {"I": [13, 505], "II": [506, 888]},  # the paper's table of contents
        "lean": {"toolchain": "leanprover/lean4:v4.34.1", "modules": 14694, "lines": 2088968,
                 "axioms": ["propext", "Classical.choice", "Quot.sound"],
                 "checks": 48, "statements": 6, "checkers": 8},
    }
    if "--fetch" in sys.argv:
        fetch(facts)

    out = HERE / "facts.json"
    out.write_text(json.dumps(facts, separators=(",", ":")) + "\n")
    print(f"facts.json: {out.stat().st_size / 1024:.0f} kB")


def fetch(facts):
    """Re-download the paper, re-check its page count, and redo the page images."""
    base = "repos/openai/math/contents/preprints/"
    name = "On-the-Birch-and-Swinnerton-Dyer-Conjecture-for-elliptic-curves-over-Q-December-19-2026"
    pdf = DATA / "paper.pdf"
    pdf.write_bytes(subprocess.run(["gh", "api", f"{base}{name}/paper.pdf", "-H", "Accept: application/vnd.github.raw"],
                                   check=True, capture_output=True).stdout)
    info = subprocess.run(["pdfinfo", str(pdf)], check=True, capture_output=True, text=True).stdout
    pages = int(next(ln.split()[1] for ln in info.splitlines() if ln.startswith("Pages:")))
    assert pages == facts["sources"]["pages"]["bsd"], pages
    (HERE / "assets").mkdir(exist_ok=True)
    def shot(page, stem, dpi, crop=None):
        cmd = ["pdftoppm", "-r", str(dpi), "-f", str(page), "-l", str(page), "-jpeg", "-jpegopt", "quality=93", "-singlefile"]
        if crop:  # x, y, width, height on the 200 dpi page
            cmd += [a for flag, v in zip("xyWH", crop) for a in (f"-{flag}", str(int(v * dpi / 200)))]
        subprocess.run([*cmd, str(pdf), str(HERE / "assets" / stem)], check=True)

    shot(1, "paper_p1", 200)  # the first page
    shot(1, "paper_thm", 500, (214, 1808, 626, 45))  # "Theorem 1.1. For every elliptic curve E/Q,"
    shot(1, "paper_thm2", 500, (654, 1857, 390, 44))  # its display: rank E(Q) = ord L(E, s)
    shot(5, "paper_TL", 500, (430, 1852, 840, 130))  # the weighted sum over prime powers
    for old in ("paper_p3.jpg", "paper_p5.jpg"):
        (HERE / "assets" / old).unlink(missing_ok=True)
    print(f"paper: {pages} pages; assets/paper_p1.jpg, paper_thm.jpg, paper_thm2.jpg, paper_TL.jpg written")


if __name__ == "__main__":
    main()
