"""fold.py: the chain as a chain. Moves of the C-alpha trace that keep it a chain.

A protein chain cannot stretch: consecutive C-alpha atoms stay 3.8 A apart. So the
film never moves the beads one by one. It moves the chain's *internal* coordinates
(the angle at every bead and the twist around every link), rebuilds the chain from
them (``nerf``), and only then places the whole chain where the eye expects it
(``kabsch`` onto a plain blend of the two end points). Every frame of the folding,
and of the random thrashing in scene 2, is a real chain with real 3.8 A links.

What it is not: a simulation of folding. The film says so on screen. The path from
the laid-out chain to the crystal shape is drawn, helices first because they are
local; nature's path for this protein is not known.
"""

from __future__ import annotations

import numpy as np

LINK = 3.8  # A, C-alpha to C-alpha (trans peptide)


def internal(P):
    """Link lengths, bond angles (at beads 1..n-2) and torsions (links 1..n-3)."""
    b = np.diff(P, axis=0)
    L = np.linalg.norm(b, axis=1)
    u = b / L[:, None]
    theta = np.arccos(np.clip(-(u[:-1] * u[1:]).sum(1), -1, 1))
    n1 = np.cross(u[:-2], u[1:-1])
    n2 = np.cross(u[1:-1], u[2:])
    m1 = np.cross(n1, u[1:-1])
    x = (n1 * n2).sum(1)
    y = (m1 * n2).sum(1)
    tau = np.arctan2(-y, x)  # the IUPAC sign, the one nerf() builds with
    return L, theta, tau


def nerf(L, theta, tau, P0=None):
    """Rebuild a chain from its internal coordinates (natural extension reference
    frame). ``P0``: its first three beads (any three with the right geometry)."""
    n = len(L) + 1
    P = np.zeros((n, 3))
    if P0 is None:
        P[1] = [L[0], 0, 0]
        P[2] = P[1] + L[1] * np.array([-np.cos(theta[0]), np.sin(theta[0]), 0])
    else:
        P[:3] = P0
    for i in range(3, n):
        a, b, c = P[i - 3], P[i - 2], P[i - 1]
        bc = c - b
        bc /= np.linalg.norm(bc)
        nrm = np.cross(b - a, bc)
        nrm /= np.linalg.norm(nrm)
        m = np.cross(nrm, bc)
        th, t = theta[i - 2], tau[i - 3]
        d = np.array([-np.cos(th), np.sin(th) * np.cos(t), np.sin(th) * np.sin(t)])
        P[i] = c + L[i - 1] * (d[0] * bc + d[1] * m + d[2] * nrm)
    return P


def kabsch_onto(P, Q, w=None):
    """P moved rigidly (no reflection) to best fit Q."""
    w = np.ones(len(P)) if w is None else np.asarray(w, float)
    w = w / w.sum()
    pc, qc = w @ P, w @ Q
    H = ((P - pc) * w[:, None]).T @ (Q - qc)
    U, _, Vt = np.linalg.svd(H)
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    R = Vt.T @ np.diag([1.0, 1.0, d]) @ U.T
    return (P - pc) @ R.T + qc


def snake(n, per_row, link=LINK, row_gap=2.4 * LINK, zig=0.5):
    """The chain laid out like lines of text: a path that runs left to right, turns
    down, runs back, and so on (rows ``row_gap`` apart, a slight zigzag of ``zig`` A
    so that no three beads are ever in line), with beads placed along it exactly one
    ``link`` apart, measured straight. Centred, in the xy plane, row 1 at the top."""
    step = link * 0.985
    width = (per_row - 1) * step
    r = row_gap / 2
    rows = int(np.ceil(n / per_row)) + 1
    path = []
    for k in range(rows):
        y = -k * row_gap
        xs = np.linspace(0, width, 400)
        if k % 2:
            xs = xs[::-1]
        path += [[x, y] for x in xs]
        a = np.linspace(np.pi / 2, -np.pi / 2, 120)  # the turn, a half circle
        cx = width if k % 2 == 0 else 0.0
        sgn = 1 if k % 2 == 0 else -1
        path += [[cx + sgn * r * np.cos(t), y - r + r * np.sin(t)] for t in a]
    path = np.array(path)
    seg = np.linalg.norm(np.diff(path, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    dense = np.linspace(0, s[-1], 40000)
    curve = np.column_stack([np.interp(dense, s, path[:, 0]), np.interp(dense, s, path[:, 1])])
    pts, j = [curve[0]], 0
    while len(pts) < n:
        d = np.linalg.norm(curve[j:] - pts[-1], axis=1)
        k = j + int(np.argmax(d >= link))
        a, b = curve[k - 1], curve[k]  # the exact crossing, between two samples
        da, db = np.linalg.norm(a - pts[-1]), np.linalg.norm(b - pts[-1])
        f = (link - da) / max(db - da, 1e-9)
        pts.append(a + (b - a) * f)
        j = k
    P = np.column_stack([np.array(pts), np.zeros(n)])
    # the zigzag, across the path: alternate beads a little to either side
    t = np.gradient(P, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    nrm = np.column_stack([-t[:, 1], t[:, 0], np.zeros(n)])
    P += nrm * zig * np.where(np.arange(n) % 2, 1, -1)[:, None]
    P -= (P.min(0) + P.max(0)) / 2
    return P


def snake_text_order(n, per_row):
    """For each bead, its place in plain reading order (row, column), so letters
    printed left to right can fly to the beads of the snake."""
    out = []
    for i in range(n):
        r, c = divmod(i, per_row)
        out.append((r, c if r % 2 == 0 else per_row - 1 - c))
    return out


def _wrap(a):
    return (a + np.pi) % (2 * np.pi) - np.pi


class Folding:
    """The path from one chain shape ``A`` to another ``B`` (same length).

    ``at(t)``: the chain at ``t`` in 0..1. Each bead's angle and twist travel on
    their own schedule (``start``, 0..1 of the way, per bead), so local structure
    (helices, hairpins) can form before the chain collapses. Link lengths blend too
    (the snake's are exact, the crystal's are within 0.1 A of 3.8)."""

    def __init__(self, A, B, start=None, dur=0.55):
        self.A, self.B = np.asarray(A, float), np.asarray(B, float)
        self.LA, self.TA, self.WA = internal(self.A)
        self.LB, self.TB, self.WB = internal(self.B)
        self.dW = _wrap(self.WB - self.WA)
        n = len(self.A)
        self.start = np.zeros(n) if start is None else np.asarray(start, float)
        self.dur = dur

    def _s(self, t, idx):
        s = np.clip((t - self.start[idx]) / self.dur, 0, 1)
        return s * s * (3 - 2 * s)

    def shape(self, t):
        """The chain's own shape at ``t`` (placed anywhere)."""
        n = len(self.A)
        sb = self._s(t, np.arange(1, n - 1))  # angles live on beads 1..n-2
        sw = self._s(t, np.arange(1, n - 2))  # twists on links 1..n-3 (bead i)
        L = self.LA + (self.LB - self.LA) * self._s(t, np.arange(n - 1))
        th = self.TA + (self.TB - self.TA) * sb
        tw = self.WA + self.dW * sw
        return nerf(L, th, tw)

    def path(self, K=900):
        """The whole path, placed so that the chain moves as little as it can from
        one step to the next (each step fitted onto the one before), then bent,
        rigidly and gradually, so that it ends exactly on ``B``."""
        if getattr(self, "_path", None) is not None:
            return self._path
        ts = np.linspace(0, 1, K)
        P = [self.A.copy()]
        for t in ts[1:]:
            P.append(kabsch_onto(self.shape(t), P[-1]))
        end = P[-1]
        # the rigid motion that takes the free end onto B, handed out over the path
        pc, qc = end.mean(0), self.B.mean(0)
        H = (end - pc).T @ (self.B - qc)
        U, _, Vt = np.linalg.svd(H)
        d = np.sign(np.linalg.det(Vt.T @ U.T))
        R = Vt.T @ np.diag([1.0, 1.0, d]) @ U.T
        ang = np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))
        if ang > 1e-6:
            axis = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / (2 * np.sin(ang))
        else:
            axis = np.array([0.0, 0.0, 1.0])
        out = []
        for t, Q in zip(ts, P):
            g = t * t * (3 - 2 * t)
            a = ang * g
            Kx = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
            Rg = np.eye(3) + np.sin(a) * Kx + (1 - np.cos(a)) * Kx @ Kx
            c = Q.mean(0)
            # rotate about the chain's own centre, and move that centre along
            out.append((Q - c) @ Rg.T + c + (qc - pc) * g + (self.A.mean(0) - P[0].mean(0)) * (1 - g))
        self._path = np.array(out)
        self._path[-1] = self.B
        return self._path

    def at(self, t):
        if t <= 0:
            return self.A.copy()
        if t >= 1:
            return self.B.copy()
        P = self.path()
        x = t * (len(P) - 1)
        i = int(x)
        f = x - i
        return P[i] * (1 - f) + P[min(i + 1, len(P) - 1)] * f


class Thrash:
    """A chain that keeps changing shape around ``B``: every twist wanders by up to
    ``amp`` radians, smoothly in time (a few random sines per link). ``at(t)`` in
    seconds; ``amp`` can be tweened (0: the shape ``B`` itself)."""

    def __init__(self, B, amp=1.1, seed=7, speed=0.45):
        self.B = np.asarray(B, float)
        self.L, self.T, self.W = internal(self.B)
        rng = np.random.default_rng(seed)
        m = len(self.W)
        self.f = rng.uniform(0.6, 1.6, (3, m)) * speed
        self.ph = rng.uniform(0, 2 * np.pi, (3, m))
        self.fa = rng.uniform(0.6, 1.6, (2, len(self.T))) * speed
        self.pa = rng.uniform(0, 2 * np.pi, (2, len(self.T)))
        self.amp = amp

    def at(self, t, amp=None):
        a = self.amp if amp is None else amp
        dw = a * (np.sin(2 * np.pi * self.f * t + self.ph).sum(0) / 1.8)
        dth = 0.25 * a * (np.sin(2 * np.pi * self.fa * t + self.pa).sum(0) / 1.4)
        th = np.clip(self.T + dth, np.radians(75), np.radians(150))
        P = nerf(self.L, th, self.W + dw)
        return kabsch_onto(P, self.B)
