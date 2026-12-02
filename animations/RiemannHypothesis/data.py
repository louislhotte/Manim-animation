"""Every number the Riemann film shows, computed or loaded here and checked.

* primes and the prime count pi(x): a sieve to one million (numpy);
* Gauss's curve li(x) = Ei(ln x) (scipy);
* zeta(2) as Euler's sum over all numbers and Euler's product over the primes;
* the zeros and the curve zeta(1/2 + it): ``data/zeta.json``, baked with mpmath
  by ``bake.py`` and checked here against Odlyzko's published table;
* Riemann's explicit formula (one wave per zero): ``data/waves.npz``, baked by
  ``bake.py`` and checked here against the real prime staircase;
* how many zeros Platt & Trudgian (2021) checked: the Riemann-von Mangoldt count.

Importing this module runs every check: a wrong number fails the render.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.integrate import quad
from scipy.special import expi

HERE = Path(__file__).resolve().parent

# ---- primes ------------------------------------------------------------------ #
N_MAX = 1_000_000
_sieve = np.ones(N_MAX + 1, dtype=bool)
_sieve[:2] = False
for _p in range(2, int(N_MAX**0.5) + 1):
    if _sieve[_p]:
        _sieve[_p * _p :: _p] = False
PRIMES = np.nonzero(_sieve)[0]


def prime_count(x):
    """pi(x): how many primes are <= x (x a number or an array)."""
    return np.searchsorted(PRIMES, x, side="right")


def li(x):
    """Gauss's logarithmic integral li(x) = Ei(ln x)."""
    return expi(np.log(x))


SMALL_PRIMES = [int(p) for p in PRIMES[PRIMES <= 100]]
PI_100, PI_MILLION = int(prime_count(100)), int(prime_count(10**6))
LI_MILLION = float(li(1e6))
GAUSS_OFF = round(LI_MILLION - PI_MILLION)
assert len(SMALL_PRIMES) == PI_100 == 25
assert [int(prime_count(10**k)) for k in (3, 4, 5, 6)] == [168, 1229, 9592, 78498]
assert abs(LI_MILLION - 78627.549) < 0.01 and round(LI_MILLION) == 78628
assert GAUSS_OFF == 130

# ---- zeta(2): Euler's sum and Euler's product ---------------------------------- #
BASEL = np.pi**2 / 6
SUM_TERMS = 1.0 / np.arange(1, 100_001, dtype=float) ** 2  # 1, 1/4, 1/9, ...
SUM_PARTIAL = np.cumsum(SUM_TERMS)
PROD_PRIMES = PRIMES[:5000]  # 2, 3, 5, ... 48611
PROD_PARTIAL = np.cumprod(1.0 / (1.0 - PROD_PRIMES.astype(float) ** -2))
# both roads end on the same four decimals the film prints: 1.6449
assert f"{SUM_PARTIAL[-1]:.4f}" == f"{PROD_PARTIAL[-1]:.4f}" == f"{BASEL:.4f}" == "1.6449"
assert abs(PROD_PARTIAL[0] - 4 / 3) < 1e-12 and abs(PROD_PARTIAL[1] - 1.5) < 1e-12

# ---- zeta on the critical line, and its zeros (baked by bake.py) -------------- #
_Z = json.loads((HERE / "data" / "zeta.json").read_text())
ZEROS = np.array(_Z["zeros"])  # heights t of the zeros 1/2 + it, t > 0
LINE_STEP = _Z["line_step"]
LINE = np.array([complex(a, b) for a, b in _Z["line"]])  # zeta(1/2 + i k*step)
LINE_T = np.arange(len(LINE)) * LINE_STEP
CIRCLE = np.array([complex(a, b) for a, b in _Z["circle"]])  # zeta(2 + 0.5 e^{ia})
CIRCLE_C, CIRCLE_R = _Z["circle_center"], _Z["circle_radius"]
ZETA_REAL = {float(k): v for k, v in _Z["real"].items()}

# Odlyzko's table of the first zeros (www-users.cse.umn.edu/~odlyzko/zeta_tables)
ODLYZKO = [14.134725142, 21.022039639, 25.010857580, 30.424876126, 32.935061588,
           37.586178159, 40.918719012, 43.327073281, 48.005150881, 49.773832478]
assert len(ZEROS) == 100 and np.allclose(ZEROS[:10], ODLYZKO, atol=2e-9)
assert abs(ZEROS[99] - 236.524229666) < 1e-8
FIRST = ZEROS[ZEROS < 50]  # the ten the film finds by walking up the line
assert len(FIRST) == 10
for _t in FIRST:  # the curve really passes through 0 there
    _i = int(round(_t / LINE_STEP))
    assert np.abs(LINE[_i - 1 : _i + 2]).min() < 0.02, _t
assert abs(ZETA_REAL[2.0] - BASEL) < 1e-12 and abs(LINE[0] - ZETA_REAL[0.5]) < 1e-6
assert all(abs(ZETA_REAL[s]) < 1e-15 for s in (-2.0, -4.0, -6.0))
LINE_RANGE = (LINE.real.min(), LINE.real.max(), LINE.imag.min(), LINE.imag.max())


def zeta_on_line(t):
    """zeta(1/2 + it), interpolated in the baked table (0 <= t <= 52)."""
    re = np.interp(t, LINE_T, LINE.real)
    im = np.interp(t, LINE_T, LINE.imag)
    return re + 1j * im


# ---- Riemann's explicit formula: the staircase from the zeros (bake.py) --------- #
_W = np.load(HERE / "data" / "waves.npz")
WX = _W["x"]  # 2,000 points, 2 <= x <= 100 (geometric)
SMOOTH = _W["smooth"]  # Riemann's formula with no zeros at all
WAVES = _W["waves"]  # (100, 2000): the wave of each zero pair, in zero order
WAVE_CUM = np.vstack([np.zeros_like(SMOOTH), np.cumsum(WAVES, axis=0)])  # [K] = K zeros
XW, WAVE_ON, WAVE_OFF = _W["xw"], _W["on"], _W["off"]  # 2 <= x <= 10,000
OFF_SIGMA = float(_W["off_sigma"])

# the smooth part, recomputed here: sum over n of mu(n)/n (li(y) - ln 2 + I(y)), y = x^(1/n)
_MU = {1: 1, 2: -1, 3: -1, 5: -1, 6: 1}
for _x in (2.0, 7.3, 40.0, 100.0):
    _j = int(np.argmin(np.abs(WX - _x)))
    _ref = 0.0
    for _n, _m in _MU.items():
        _y = WX[_j] ** (1 / _n)
        if _y >= 2:
            _I = quad(lambda t: 1 / (t * (t * t - 1) * np.log(t)), _y, np.inf)[0]
            _ref += _m / _n * (li(_y) - np.log(2) + _I)
    assert abs(SMOOTH[_j] - _ref) < 1e-9, (_x, SMOOTH[_j], _ref)
# and the first zero's main wave, -2 Re li(x^rho), on its own
assert abs(WAVES[0][0] - (-2 * expi((0.5 + 1j * ZEROS[0]) * np.log(2.0)).real)) < 1e-12


def staircase_estimate(k):
    """Riemann's formula with the first ``k`` zeros (``k`` may be fractional: the
    next wave is then added in part, so the curve moves smoothly)."""
    k = float(np.clip(k, 0, 100))
    lo = int(np.floor(k))
    out = SMOOTH + WAVE_CUM[lo]
    if lo < 100:
        out = out + (k - lo) * WAVES[lo]
    return out


# The film says: with more zeros the curve finds the steps, then climbs them. On a
# uniform grid of x the mean gap to the real staircase shrinks; away from the
# jumps (where any finite sum of waves must overshoot) it becomes small.
_XU = np.linspace(2, 100, 5000)
_PI_U = prime_count(_XU)
_far = np.min(np.abs(_XU[:, None] - np.array(SMALL_PRIMES)[None, :]), axis=1) > 0.3


def _gap(k, where=slice(None)):
    return np.abs(np.interp(_XU, WX, staircase_estimate(k)) - _PI_U)[where]


ERR = {k: float(_gap(k).mean()) for k in (0, 1, 10, 30, 100)}
ERR_FAR_MAX = float(_gap(100, _far).max())
assert ERR[0] > 0.3 and ERR[0] > ERR[1] > ERR[10] > ERR[30] > ERR[100], ERR
assert ERR[100] < 0.08 and ERR_FAR_MAX < 0.33, (ERR, ERR_FAR_MAX)
# The two waves of the "what if": same height, real part 1/2 versus 0.8.
ON_MAX, OFF_MAX = float(np.abs(WAVE_ON).max()), float(np.abs(WAVE_OFF).max())
assert ON_MAX < 1.7 and OFF_MAX > 10 * ON_MAX, (ON_MAX, OFF_MAX)

# ---- Platt & Trudgian (2021): RH holds for every zero with 0 < t <= 3e12 ------ #
PT_HEIGHT = 3e12


def zero_count(t):
    """Riemann-von Mangoldt: about how many zeros have 0 < height <= t."""
    u = t / (2 * np.pi)
    return u * np.log(u) - u + 7 / 8


# Their Theorem 1: "the lowest 12 363 153 437 138 non-trivial zeroes ... lie on the
# critical line", up to height 3,000,175,332,800. The count formula agrees.
PT_ZEROS = 12_363_153_437_138
assert abs(zero_count(3_000_175_332_800) - PT_ZEROS) < 1e6
assert PT_ZEROS > 12e12  # "more than twelve trillion zeros"
assert abs(zero_count(236.6) - 100) < 1.5 and abs(zero_count(50) - 10) < 1.0

# ---- the Lean proof (sources: README) ---------------------------------------- #
LEAN_FILES = 175_187  # Lean files in Alpöge's archive
LEAN_DECLS = 1_484_729  # declarations replayed by the nanoda kernel
LEAN_LINES_M = 17  # "about 17 million lines"
