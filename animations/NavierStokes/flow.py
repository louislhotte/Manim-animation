"""The vortex the film draws, and the scaling laws of OpenAI's construction.

OpenAI's paper builds its leading flow from profiles ``E``, ``U``, ``Pi`` that solve
ODE/PDE systems (its Section 4 and Appendix B); they have no closed form. The film
therefore draws a *model* with the same geometry, and says so on screen, as the
paper says of its own Figure 1 ("schematic"):

* axisymmetric, with swirl, written with a Stokes stream function, so the model is
  exactly divergence-free (checked below, numerically);
* fluid spirals inward near the middle plane and leaves along the axis, up and
  down (the paper's Section 2.1 and Figure 1);
* the swirl vanishes on the axis and decays like 1/r outside the core (the paper's
  ``E ~ c X^(-1/2-h)``, i.e. ``u_theta ~ r^(-1-2h)``, with h small);
* the core contracts with the paper's laws: radial length ``tau^(1/2)``, axial
  length ``tau^(1/2-h)``, swirl and axial speed ``tau^(-1/2-h)``, core energy
  ``tau^(1/2-3h)`` (Section 2.1; ``tau = 1 - t``, ``0 < h < 1/100``).

In similarity units ``rho = r / l_r`` and ``zeta = z / l_z``:

    psi     = rho^2 / (1 + rho^2) * B tanh(zeta / B)          (Stokes stream function)
    u_r     = -(1/rho) d psi / d zeta = -rho / (1 + rho^2) sech^2(zeta / B)
    u_z     =  (1/rho) d psi / d rho  = 2 B tanh(zeta / B) / (1 + rho^2)^2
    u_theta = G (1 - exp(-rho^2 / A^2)) / rho * sech(zeta / S)

Importing this module integrates the streamlines and runs every check.
"""

from __future__ import annotations

import numpy as np

# ---- the paper's exponents (OpenAI 2026, Sections 2.1 and 3.1) --------------- #
H_MAX = 1 / 100  # "0 < h < 1/100"
H_CHART = 1 / 200  # an allowed value, used for the exponents the charts draw
H_VIS = 0.12  # the 3D picture exaggerates h, as the paper's Figure 1 does


def width(tau, h=H_CHART):
    """Radial length of the core: tau^(1/2) (constants omitted)."""
    return np.asarray(tau, dtype=float) ** 0.5


def height(tau, h=H_CHART):
    """Axial length of the core: tau^(1/2 - h)."""
    return np.asarray(tau, dtype=float) ** (0.5 - h)


def speed(tau, h=H_CHART):
    """Swirl and axial speed scale: tau^(-1/2 - h)."""
    return np.asarray(tau, dtype=float) ** (-0.5 - h)


def energy(tau, h=H_CHART):
    """Kinetic energy of the core: volume tau^(3/2-h) times speed^2 tau^(-1-2h)."""
    return np.asarray(tau, dtype=float) ** (0.5 - 3 * h)


def residual(tau, h=H_CHART):
    """Scale of the background's momentum residual in the annulus: tau^(-3/2-h)
    (the paper's "A_wave^2 / q^(1/2) ~ q^(-3/2-h)", with q ~ tau there)."""
    return np.asarray(tau, dtype=float) ** (-1.5 - h)


# the laws are consistent with one another (the paper's own bookkeeping)
_t = np.geomspace(1e-9, 1, 50)
assert np.allclose(energy(_t), width(_t) ** 2 * height(_t) * speed(_t) ** 2)
assert np.allclose(residual(_t), speed(_t) / width(_t) ** 2)  # radial viscosity u / l_r^2
assert energy(1e-12) < 1e-5 < 1e5 < speed(1e-12)  # energy -> 0 while speed -> infinity
assert 0 < H_CHART < H_MAX

# ---- the model field (similarity units) ------------------------------------- #
B = 0.9  # half-thickness of the inflow layer
A = 0.85  # radius of the swirling core
S = 2.4  # how slowly the swirl fades with height
G = 3.6  # swirl strength (sets how many turns a strand makes)
RHO_MAX, ZETA_MAX = 3.6, 2.35  # the drawn box


def velocity(p):
    """Cartesian velocity of the model at points ``p`` (N, 3), similarity units."""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    r = np.hypot(x, y)
    rs = np.maximum(r, 1e-9)
    sech2 = 1 / np.cosh(z / B) ** 2
    ur = -r / (1 + r * r) * sech2
    uz = 2 * B * np.tanh(z / B) / (1 + r * r) ** 2
    ut = G * (1 - np.exp(-r * r / A**2)) / rs / np.cosh(z / S)
    cx, sy = x / rs, y / rs
    return np.column_stack([ur * cx - ut * sy, ur * sy + ut * cx, uz])


def cyl(p):
    """(u_r, u_theta, u_z) at points ``p``."""
    u = velocity(p)
    r = np.maximum(np.hypot(p[:, 0], p[:, 1]), 1e-12)
    cx, sy = p[:, 0] / r, p[:, 1] / r
    return np.column_stack([u[:, 0] * cx + u[:, 1] * sy, -u[:, 0] * sy + u[:, 1] * cx, u[:, 2]])


# divergence-free: (1/r) d(r u_r)/dr + d u_z / dz = 0, by central differences
_g = np.random.default_rng(0)
_r = _g.uniform(0.05, RHO_MAX, 400)
_z = _g.uniform(-ZETA_MAX, ZETA_MAX, 400)
_e = 1e-5


def _ur(r, z):
    return -r / (1 + r * r) / np.cosh(z / B) ** 2


def _uz(r, z):
    return 2 * B * np.tanh(z / B) / (1 + r * r) ** 2


_div = ((_r + _e) * _ur(_r + _e, _z) - (_r - _e) * _ur(_r - _e, _z)) / (2 * _e * _r) + (
    _uz(_r, _z + _e) - _uz(_r, _z - _e)
) / (2 * _e)
assert np.abs(_div).max() < 1e-7, np.abs(_div).max()
# the field the painter integrates is the same one
_p = np.column_stack([_r * np.cos(1.3), _r * np.sin(1.3), _z])
assert np.allclose(cyl(_p)[:, 0], _ur(_r, _z)) and np.allclose(cyl(_p)[:, 2], _uz(_r, _z))
# geometry of the paper's Section 2.1
_mid = np.column_stack([np.linspace(0.2, 3, 30), np.zeros(30), np.zeros(30)])
assert (cyl(_mid)[:, 0] < 0).all()  # inward near the middle plane
_ax = np.column_stack([np.zeros(20), np.zeros(20), np.linspace(0.1, 2.5, 20)])
assert (velocity(_ax)[:, 2] > 0).all() and (velocity(-_ax)[:, 2] < 0).all()  # out along the axis
assert np.abs(velocity(_ax)[:, :2]).max() < 1e-6  # no swirl on the axis
_far = np.array([[3.0, 0, 0], [3.5, 0, 0]])
_ut = cyl(_far)[:, 1]
assert abs(_ut[0] * 3.0 - _ut[1] * 3.5) < 0.01 * _ut[0] * 3.0  # ~1/r outside the core

# ---- streamlines ------------------------------------------------------------ #
DS = 0.025  # arc-length step


def trace(p0, n_max=1400):
    """A streamline from ``p0``, at equal arc-length steps (RK4 on u / |u|), until it
    leaves the box. Returns (points, time): ``time`` is the time a fluid particle
    takes to reach each point (dt = ds / |u|), for tracers."""
    pts, ts = [np.asarray(p0, dtype=float)], [0.0]

    def f(q):
        v = velocity(q[None, :])[0]
        return v / max(np.linalg.norm(v), 1e-12)

    q = pts[0].copy()
    for _ in range(n_max):
        k1 = f(q)
        k2 = f(q + 0.5 * DS * k1)
        k3 = f(q + 0.5 * DS * k2)
        k4 = f(q + DS * k3)
        q = q + DS / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        sp = np.linalg.norm(velocity(q[None, :])[0])
        pts.append(q.copy())
        ts.append(ts[-1] + DS / max(sp, 1e-9))
        if np.hypot(q[0], q[1]) > RHO_MAX * 1.02 or abs(q[2]) > ZETA_MAX:
            break
    return np.array(pts), np.array(ts)


def _family(seeds):
    return [trace(s) for s in seeds]


_rng = np.random.default_rng(11)


def _inflow(n):
    out = []
    for i in range(n):
        th = 2 * np.pi * i / n + _rng.uniform(-0.15, 0.15)
        z = (1 if i % 2 else -1) * _rng.uniform(0.05, 0.62)
        r = RHO_MAX * _rng.uniform(0.72, 1.0)
        out.append([r * np.cos(th), r * np.sin(th), z])
    return out


def _axial(n):
    out = []
    for i in range(n):
        th = 2 * np.pi * i / n * 2.0 + _rng.uniform(-0.2, 0.2)
        z = (1 if i % 2 else -1) * _rng.uniform(0.18, 0.35)
        r = _rng.uniform(0.1, 0.42)
        out.append([r * np.cos(th), r * np.sin(th), z])
    return out


INFLOW = _family(_inflow(30))  # teal: spiral in, then up or down the axis
AXIAL = _family(_axial(14))  # amber: tight helices along the axis
# the tracer: one strand that starts far out, near the plane, and leaves upward
TRACER = trace([RHO_MAX * 0.98, 0.0, 0.12])

for _pts, _ts in INFLOW + AXIAL + [TRACER]:
    assert len(_pts) > 40, len(_pts)
    _rr = np.hypot(_pts[:, 0], _pts[:, 1])
for _pts, _ts in INFLOW:  # every teal strand really comes in, then leaves by the axis
    _rr = np.hypot(_pts[:, 0], _pts[:, 1])
    assert _rr[0] > 2.5 and _rr.min() < 1.4 and abs(_pts[-1, 2]) > 1.5, (_rr.min(), _pts[-1])

# the tracer speeds up as it comes in (|u_theta| ~ 1/r outside the core)
_tp, _tt = TRACER
_sp = np.linalg.norm(velocity(_tp), axis=1)
_tr = np.hypot(_tp[:, 0], _tp[:, 1])
_k = int(np.argmin(np.abs(_tr - 1.2)))
assert _sp[_k] > 2.2 * _sp[0], (_sp[0], _sp[_k])
TRACER_SPEEDUP = float(_sp[_k] / _sp[0])


def turns(pts):
    """How many times a strand winds around the axis."""
    th = np.unwrap(np.arctan2(pts[:, 1], pts[:, 0]))
    return abs(th[-1] - th[0]) / (2 * np.pi)


TURNS = [turns(p) for p, _ in INFLOW]
