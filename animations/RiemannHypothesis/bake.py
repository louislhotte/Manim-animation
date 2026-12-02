"""Bake the values of the zeta function the film draws, with mpmath.

    ~/docs/mlx-audio/.venv/bin/python -I bake.py     # any Python with mpmath and scipy

Writes ``data/zeta.json`` (about 120 kB):

* ``zeros``   the heights of the first 100 non-trivial zeros, 1/2 + i*t
              (``mpmath.zetazero``, 20 significant digits);
* ``line``    zeta(1/2 + i*t) for t = 0, 0.01, ..., 52: the curve of scene 3;
* ``circle``  zeta(2 + 0.5 e^{i*a}) for 361 angles: the probe of scene 3;
* ``real``    zeta at a few real points the film names.

and ``data/waves.npz``: Riemann's own explicit formula (1859) for the prime count,

    pi(x) = sum over n of mu(n)/n * J(x^(1/n))          (only x^(1/n) >= 2 counts)
    J(y)  = li(y) - sum over zeros rho of li(y^rho) - ln 2 + integral_y^inf dt/(t(t^2-1) ln t)

with li(y^rho) = Ei(rho ln y). The zeros come in pairs rho, conj(rho), so each
pair adds -2 Re Ei(rho ln y). Stored on 2,000 points from x = 2 to 100: the
smooth part (no zeros) and the wave of each of the first 100 zero pairs. Also the
main wave of the first zero, -2 Re Ei(rho ln x), from x = 2 to 10,000, and the
same wave for a zero moved off the line (real part 0.8: a "what if"). scipy's
Ei is checked against mpmath here; ``data.py`` checks the sum against the real
prime staircase.
"""

from __future__ import annotations

import json
from pathlib import Path

import mpmath as mp
import numpy as np
from scipy.integrate import quad
from scipy.special import expi

mp.mp.dps = 20
HERE = Path(__file__).resolve().parent
OUT = HERE / "data" / "zeta.json"
WAVES = HERE / "data" / "waves.npz"
MU = {1: 1, 2: -1, 3: -1, 5: -1, 6: 1}  # mu(n) for n <= log2(100); mu(4) = 0
OFF_SIGMA = 0.8  # the "what if" zero: the first zero's height, real part 0.8


def c(z, nd=7):
    z = complex(z)
    return [round(z.real, nd), round(z.imag, nd)]


def tail_integral(y):
    return quad(lambda t: 1 / (t * (t * t - 1) * np.log(t)), y, np.inf)[0]


def bake_waves(zeros):
    x = np.geomspace(2.0, 100.0, 2000)
    rho = 0.5 + 1j * np.asarray(zeros)
    smooth = np.zeros_like(x)
    waves = np.zeros((len(rho), len(x)))
    for n, mu in MU.items():
        y = x ** (1 / n)
        ok = y >= 2
        ly = np.log(y[ok])
        tail = np.array([tail_integral(v) for v in y[ok]])
        smooth[ok] += mu / n * (expi(ly) - np.log(2) + tail)
        waves[:, ok] += mu / n * (-2 * expi(rho[:, None] * ly[None, :]).real)

    xw = np.geomspace(2.0, 1e4, 1600)
    lw = np.log(xw)
    on = -2 * expi((0.5 + 1j * zeros[0]) * lw).real
    off = -2 * expi((OFF_SIGMA + 1j * zeros[0]) * lw).real

    # scipy's complex Ei against mpmath, on the largest and smallest arguments used
    for w in (rho[0] * np.log(2), rho[-1] * np.log(100), rho[-1] * np.log(2) / 1,
              rho[57] * np.log(37.0) / 3, (OFF_SIGMA + 1j * zeros[0]) * lw[-1]):
        a, b = complex(expi(w)), complex(mp.ei(w))
        assert abs(a - b) < 1e-11 * max(1, abs(b)), (w, a, b)
    np.savez_compressed(WAVES, x=x, smooth=smooth, waves=waves, xw=xw, on=on, off=off,
                        off_sigma=OFF_SIGMA)
    print(f"wrote {WAVES} ({WAVES.stat().st_size // 1024} kB)")


def main():
    zeros = [float(mp.zetazero(n).imag) for n in range(1, 101)]
    line = [c(mp.zeta(mp.mpc(0.5, k / 100))) for k in range(0, 5201)]
    circle = [
        c(mp.zeta(2 + 0.5 * mp.expjpi(2 * mp.mpf(k) / 360))) for k in range(0, 361)
    ]
    real = {str(s): float(mp.zeta(s)) for s in (2, 3, 1.5, -2, -4, -6, 0.5)}
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(
        json.dumps(
            {
                "source": f"mpmath {mp.__version__}, mp.dps = 20",
                "zeros": zeros,
                "line_step": 0.01,
                "line": line,
                "circle_center": 2.0,
                "circle_radius": 0.5,
                "circle": circle,
                "real": real,
            },
            separators=(",", ":"),
        )
    )
    print(f"wrote {OUT} ({OUT.stat().st_size // 1024} kB)")
    bake_waves(np.array(zeros))


if __name__ == "__main__":
    main()
