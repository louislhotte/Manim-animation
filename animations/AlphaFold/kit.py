"""Pictures of the AlphaFold film: a small 3D renderer for proteins, and the flat
data pictures (the alignment, the pair map, the grid of proteins).

The 3D picture lives in a flat scene: one ``Mol`` layer projects its own points
(``View``) and draws, far to near, everything its actors hand it. So captions,
charts and labels stay ordinary mobjects, and the camera never moves; what turns
is the molecule.

Actors (plain data that the scene tweens):

  * ``Chain``  a C-alpha trace drawn as beads on a tube, or as a cartoon (coils for
    helices, arrows for strands, a tube for the rest); ``cartoon`` and ``beads`` blend
    one into the other. Normals come from the trace itself, so a chain that is
    folding, thrashing or flying in is drawn the same way as a still one.
  * ``Atoms``  ball and stick, for side chains and the zinc.
  * ``Frames`` one triangle per residue (N, C-alpha, C): AlphaFold's own picture of a
    protein inside its structure module.
"""

from __future__ import annotations

import math

import cairo
import numpy as np
from manimx import *

# ---- colour language --------------------------------------------------------- #
HELIX_C = LILAC  # helices (Jmol's magenta)
STRAND_C = GOLD  # strands (Jmol's yellow)
LOOP_C = "#9AA6BC"  # the rest of the chain
AF_C = SKY  # AlphaFold's prediction
XTAL_C = "#D3D8E2"  # the measured structure (X-ray)
ZINC_C = "#B9C7D6"  # the zinc atom
OFF_C = AMBER  # where the prediction is off
ROSE = "#F2668B"

# amino acids, by what their side chain is like
OILY, POLAR, PLUS, MINUS = "AVILMFWPC", "STNQYHG", "KR", "DE"
CLASS_C = {"oily": AMBER, "polar": MINT, "plus": SKY, "minus": ROSE}


def aa_class(a):
    return "oily" if a in OILY else "polar" if a in POLAR else "plus" if a in PLUS else "minus"


ELEM_C = {"C": "#A9B1BF", "N": "#5B8DEF", "O": "#FF5C5C", "S": "#FFD166", "ZN": ZINC_C}
ELEM_R = {"C": 0.42, "N": 0.40, "O": 0.40, "S": 0.5, "ZN": 0.95}  # A, drawn ball radii


def rgbt(c):
    return np.array(rgb(c), dtype=float)


BG_RGB = rgbt(BG)
LIGHT = np.array([-0.45, 0.55, 0.72])
LIGHT = LIGHT / np.linalg.norm(LIGHT)


def _bgra(c, a):
    return (float(c[2]), float(c[1]), float(c[0]), float(a))


def smooth01(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


class Holder(Shared):
    """Plain numbers that ``Tween`` animates and painters read."""

    def __init__(self, **kw):
        for k, v in kw.items():
            setattr(self, k, float(v))


class World(Shared):
    """The film's clock: seconds that never stop (the molecule keeps turning)."""

    def __init__(self):
        self.t = 0.0


class Ticker(Mobject):
    """Runs ``world.t``: every wait of a scene is rendered as motion."""

    def __init__(self, world):
        super().__init__()
        self.world = world
        self.add_updater(lambda m, dt: m.tick(dt))

    def tick(self, dt):
        self.world.t += dt


class ArrTween(Animation):
    """Tween entries of an array that a painter reads, one after the other with
    ``lag``: ``ArrTween(chain, "hi", 1.0, idx=[47, 49, 92])``."""

    def __init__(self, obj, name, to, idx=None, run_time=0.6, lag=0.0, rate=smooth):
        self.obj, self.attr, self.lag, self.rate = obj, name, lag, rate
        arr = getattr(obj, name)
        self.idx = np.arange(len(arr)) if idx is None else np.atleast_1d(np.asarray(idx))
        self.to = np.broadcast_to(np.asarray(to, dtype=float), arr[self.idx].shape).copy()
        super().__init__(Mobject(), run_time=run_time, rate_func=linear, remover=True, suspend_mobject_updating=False)

    def begin(self):
        self.start = getattr(self.obj, self.attr)[self.idx].copy()
        self.starting_mobject = Mobject()
        self.interpolate(0)

    def interpolate_mobject(self, alpha):
        n = len(self.idx)
        if self.lag and n > 1:
            span = 1 - self.lag
            off = np.linspace(0, self.lag, n)
            a = np.clip((alpha - off) / max(span, 1e-6), 0, 1)
        else:
            a = np.full(n, alpha)
        a = np.array([self.rate(x) for x in a])
        shape = (-1,) + (1,) * (self.start.ndim - 1)
        getattr(self.obj, self.attr)[self.idx] = self.start + (self.to - self.start) * a.reshape(shape)


# ---- the camera of the molecule ----------------------------------------------- #
def rot_y(deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rot_x(deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def rot_z(deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


class View(Shared):
    """World (angstroms) -> frame. The molecule turns by ``yaw`` (about the screen's
    vertical) and ``pitch`` (about its horizontal) around ``pivot``; it is drawn at
    ``scale`` frame units per angstrom, centred on (``cx``, ``cy``)."""

    def __init__(self, cx=0.0, cy=0.0, scale=0.11, yaw=0.0, pitch=0.0, roll=0.0, dist=160.0, pivot=(0, 0, 0)):
        self.cx, self.cy, self.scale = float(cx), float(cy), float(scale)
        self.yaw, self.pitch, self.roll, self.dist = float(yaw), float(pitch), float(roll), float(dist)
        self.px, self.py, self.pz = (float(v) for v in pivot)
        self.spin = 0.0  # degrees about the vertical, added to yaw (a slow, steady turn)

    def R(self):
        return rot_x(self.pitch) @ rot_y(self.yaw + self.spin) @ rot_z(self.roll)

    def cam(self, P):
        """Camera coordinates: x right, y up, z towards the viewer."""
        return (np.asarray(P, float) - [self.px, self.py, self.pz]) @ self.R().T

    def project(self, P):
        Q = self.cam(P)
        depth = -Q[..., 2]
        k = self.dist / (self.dist + depth)
        xy = np.stack([self.cx + self.scale * k * Q[..., 0], self.cy + self.scale * k * Q[..., 1]], axis=-1)
        return xy, depth, k

    def point(self, p):
        q, _, _ = self.project(np.asarray(p, float)[None, :])
        return np.array([q[0, 0], q[0, 1], 0.0])


def fog(col, depth, near=-24.0, far=26.0, amount=0.5):
    f = np.clip((depth - near) / (far - near), 0, 1) * amount
    return col * (1 - f[..., None]) + BG_RGB * f[..., None] if np.ndim(f) else col * (1 - f) + BG_RGB * f


def shade(col, n_cam, spec=0.28):
    """Two-sided light on a face with camera-space normal ``n_cam``."""
    lam = np.abs(n_cam @ LIGHT)
    base = col * (0.50 + 0.62 * lam[..., None])
    # a soft highlight where the face mirrors the light towards us
    h = LIGHT + np.array([0, 0, 1.0])
    h = h / np.linalg.norm(h)
    sp = np.abs(n_cam @ h) ** 24 * spec
    return np.clip(base + sp[..., None], 0, 1)


# ---- the chain ----------------------------------------------------------------- #
def catmull(C, S):
    """Catmull-Rom samples through ``C`` (n, 3), ``S`` per link. Returns the samples
    and, for each, its position along the chain in residues (0 .. n-1)."""
    n = len(C)
    P = np.vstack([2 * C[0] - C[1], C, 2 * C[-1] - C[-2]])
    t = np.arange(S) / S
    t2, t3 = t * t, t * t * t
    b0 = -0.5 * t3 + t2 - 0.5 * t
    b1 = 1.5 * t3 - 2.5 * t2 + 1
    b2 = -1.5 * t3 + 2 * t2 + 0.5 * t
    b3 = 0.5 * t3 - 0.5 * t2
    p0, p1, p2, p3 = P[:-3], P[1:-2], P[2:-1], P[3:]
    seg = (b0[None, :, None] * p0[:, None] + b1[None, :, None] * p1[:, None]
           + b2[None, :, None] * p2[:, None] + b3[None, :, None] * p3[:, None])  # fmt: skip
    pts = np.vstack([seg.reshape(-1, 3), C[-1:]])
    u = np.concatenate([(np.arange(n - 1)[:, None] + t[None, :]).ravel(), [n - 1]])
    return pts, u


class Chain(Shared):
    """A C-alpha trace. Tween ``cartoon`` (0 tube, 1 ribbons), ``beads`` (bead size),
    ``alpha``; per residue: ``hi`` (light up), ``fade`` (0 shown .. 1 gone), ``col``
    (n, 3 colours). ``ca`` can be replaced on every frame (folding)."""

    S = 7  # samples per link
    HALF = {"H": 1.30, "E": 1.15}  # half-widths of the ribbons, A
    ARROW = 1.95

    def __init__(self, ca, ss, colors=None, tube=0.34, bead_r=1.45, cartoon=0.0, beads=0.0):
        self.ca = np.asarray(ca, float)
        self.n = len(self.ca)
        self.ss = ss
        if colors is None:
            colors = [HELIX_C if s == "H" else STRAND_C if s == "E" else LOOP_C for s in ss]
        self.col = np.array([rgbt(c) if isinstance(c, str) else np.asarray(c, float) for c in colors])
        self.tube, self.bead_r = tube, bead_r
        self.cartoon, self.beads, self.alpha = float(cartoon), float(beads), 1.0
        self.hi = np.zeros(self.n)
        self.fade = np.zeros(self.n)
        self.bead_col = None  # beads may wear their own colours
        self.spin = None  # an extra rotation of the chain about its centre (3x3)
        self.shift = np.zeros(3)
        self.reveal = 1.0
        self.edge = 1.0  # outline strength
        self._ribbon_pattern()

    def _ribbon_pattern(self):
        """Target half-width at every sample, from the secondary structure."""
        S, n, ss = self.S, self.n, self.ss
        m = (n - 1) * S + 1
        u = np.concatenate([(np.arange(n - 1)[:, None] + np.arange(S)[None, :] / S).ravel(), [n - 1]])
        half = np.zeros(m)
        kind = np.array([ss[min(n - 1, int(round(x)))] for x in u])
        half[kind == "H"] = self.HALF["H"]
        half[kind == "E"] = self.HALF["E"]
        # strands end in an arrow: over their last residue the ribbon widens, then narrows to a point
        i = 0
        while i < n:
            j = i
            while j < n and ss[j] == ss[i]:
                j += 1
            if ss[i] == "E":
                a, b = (j - 1.5), (j - 0.5)  # in residues
                sel = (u >= a) & (u <= b)
                half[sel] = self.ARROW * (b - u[sel]) / (b - a)
                half[(u > b) & (u < j + 0.5)] = 0.0
            i = j
        # soften the ends of helices (not the arrow's sharp base)
        k = S // 2
        sm = np.convolve(np.pad(half, k, mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), mode="valid")
        arrow = np.zeros(m, bool)
        i = 0
        while i < n:
            j = i
            while j < n and ss[j] == ss[i]:
                j += 1
            if ss[i] == "E":
                arrow |= (u >= j - 1.6) & (u <= j + 0.6)
            i = j
        self.half_target = np.where(arrow, half, sm)
        self.kind = kind
        self.u = u

    def coords(self):
        P = self.ca
        if self.spin is not None:
            c = P.mean(0)
            P = (P - c) @ self.spin.T + c
        return P + self.shift

    def guides(self, P):
        """Per residue: the direction the ribbon faces (out of a helix, across a sheet)."""
        n = len(P)
        g = np.zeros_like(P)
        g[1:-1] = 2 * P[1:-1] - P[:-2] - P[2:]
        g[0], g[-1] = g[1], g[-2]
        g /= np.linalg.norm(g, axis=1)[:, None] + 1e-9
        for i in range(1, n):  # strands: keep one side of the sheet up
            if self.ss[i] == "E" and self.ss[i - 1] == "E" and g[i] @ g[i - 1] < 0:
                g[i] = -g[i]
        return g

    def items(self, V, a0):
        a0 = a0 * self.alpha
        if a0 <= 0.003:
            return []
        P = self.coords()
        n, S = self.n, self.S
        c = self.cartoon
        # strands follow their midline once they are ribbons (no pleat)
        C = P.copy()
        mid = P.copy()
        mid[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
        isE = np.array([s == "E" for s in self.ss])
        C[isE] = P[isE] + (mid[isE] - P[isE]) * c
        pts, u = catmull(C, S)
        m = len(pts)
        tang = np.gradient(pts, axis=0)
        tang /= np.linalg.norm(tang, axis=1)[:, None] + 1e-9
        g = self.guides(P)
        i0 = np.minimum(u.astype(int), n - 2)
        f = (u - i0)[:, None]
        nrm = g[i0] * (1 - f) + g[i0 + 1] * f
        nrm -= (nrm * tang).sum(1)[:, None] * tang
        nrm /= np.linalg.norm(nrm, axis=1)[:, None] + 1e-9
        wdir = np.cross(tang, nrm)
        half = self.half_target * c
        res = np.minimum(np.round(u).astype(int), n - 1)
        col = self.col[res]
        hi = self.hi[res]
        col = col + (1 - col) * (0.45 * hi)[:, None]
        alpha = a0 * (1 - self.fade[res])
        upto = self.reveal * (m - 1)

        xy, depth, k = V.project(pts)
        out = []
        sc = V.scale
        R = V.R()
        ribbon = half > self.tube * 1.02
        # ribbons: one quad per step
        lo = pts - wdir * half[:, None]
        hi_ = pts + wdir * half[:, None]
        qlo, dlo, _ = V.project(lo)
        qhi, dhi, _ = V.project(hi_)
        n_cam = np.cross(np.gradient(pts, axis=0), wdir) @ R.T
        n_cam /= np.linalg.norm(n_cam, axis=1)[:, None] + 1e-9
        face = shade(col, n_cam)
        for j in range(m - 1):
            if j + 1 > upto:
                break
            a = alpha[j]
            if a <= 0.01:
                continue
            if ribbon[j] or ribbon[j + 1]:
                d = float((dlo[j] + dhi[j] + dlo[j + 1] + dhi[j + 1]) / 4)
                fc = fog(face[j], d)
                quad = np.array([qlo[j], qlo[j + 1], qhi[j + 1], qhi[j]])
                out.append((d, ("quad", quad, fc, a)))
        # tubes: short runs of samples, stroked (each run reaches one sample back, so
        # the runs overlap and no joint shows)
        run = 3
        j = 0
        while j < m - 1:
            if j + 1 > upto:
                break
            if ribbon[j] and ribbon[min(j + 1, m - 1)]:
                j += 1
                continue
            e = j + 1
            while e < m - 1 and e - j < run and not (ribbon[e] and ribbon[e + 1]):
                e += 1
            e = min(e, int(upto) + 1, m - 1)
            if e <= j:
                break
            mm = (j + e) // 2
            a = alpha[mm]
            if a > 0.01:
                d = float(depth[j:e + 1].mean())
                w = 2 * self.tube * sc * float(k[mm])
                b = max(0, j - 1)
                end = (j == 0, e >= min(m - 1, int(upto) + 1))
                # the rim covers only this run; the body reaches one sample back
                out.append((d, ("tube", xy[b:e + 1], fog(col[mm], d), w, a, end, j - b)))
            j = e
        # beads
        if self.beads > 0.01:
            bc = self.col if self.bead_col is None else self.bead_col
            bq, bd, bk = V.project(P)
            for i in range(n):
                a = a0 * (1 - self.fade[i])
                if a <= 0.01 or i > self.reveal * (n - 1) + 1e-6:
                    continue
                r = self.bead_r * self.beads * sc * float(bk[i])
                cc = bc[i] + (1 - bc[i]) * 0.45 * self.hi[i]
                out.append((float(bd[i]) - self.bead_r * 0.6, ("bead", bq[i], r, fog(cc, bd[i], amount=0.35), a, float(self.hi[i]))))
        return out


# ---- ball and stick ------------------------------------------------------------ #
class Atoms(Shared):
    """Heavy atoms as balls, bonds as sticks (each half in its atom's colour).
    ``xyz`` in the molecule's frame; ``grow`` (0..1) scales everything in from its
    anchor; ``alpha``; ``glow`` (0..1) lights the whole group."""

    def __init__(self, xyz, elem, bonds=None, ball=1.0, stick=0.2, anchor=None):
        self.xyz = np.asarray(xyz, float)
        self.elem = list(elem)
        if bonds is None:
            d = np.linalg.norm(self.xyz[:, None] - self.xyz[None], axis=2)
            bonds = [(i, j) for i in range(len(self.xyz)) for j in range(i + 1, len(self.xyz))
                     if d[i, j] < 1.95 and "ZN" not in (self.elem[i], self.elem[j])]  # fmt: skip
        self.bonds = bonds
        self.ball, self.stick = float(ball), float(stick)
        self.alpha, self.grow, self.glow = 1.0, 1.0, 0.0
        self.anchor = self.xyz.mean(0) if anchor is None else np.asarray(anchor, float)
        self.col = np.array([rgbt(ELEM_C.get(e, "#A9B1BF")) for e in self.elem])
        self.rad = np.array([ELEM_R.get(e, 0.42) for e in self.elem])
        self.place = None  # optional (R, t): xyz @ R.T + t before drawing

    def coords(self):
        X = self.anchor + (self.xyz - self.anchor) * self.grow
        if self.place is not None:
            R, t = self.place
            X = X @ R.T + t
        return X

    def items(self, V, a0):
        a = a0 * self.alpha
        if a <= 0.01 or self.grow <= 0.01:
            return []
        X = self.coords()
        q, d, k = V.project(X)
        out = []
        sc = V.scale * self.grow
        for i, j in self.bonds:
            mid = (X[i] + X[j]) / 2
            for p, idx in ((i, i), (j, j)):
                seg = np.array([X[p], mid])
                qs, ds, ks = V.project(seg)
                w = 2 * self.stick * sc * float(ks.mean())
                out.append((float(ds.mean()) + 0.05, ("tube", qs, fog(self.col[idx], float(ds.mean()), amount=0.3), w, a, (True, False))))
        for i in range(len(X)):
            r = self.rad[i] * self.ball * sc * float(k[i])
            c = self.col[i] + (1 - self.col[i]) * 0.4 * self.glow
            out.append((float(d[i]) - self.rad[i] * 0.5, ("bead", q[i], r, fog(c, float(d[i]), amount=0.3), a, self.glow)))
        return out


# ---- AlphaFold's triangles ------------------------------------------------------ #
def frame_of(N, CA, C):
    """The residue's rigid frame, as AlphaFold builds it (Gram-Schmidt on C-CA, N-CA)."""
    e1 = C - CA
    e1 /= np.linalg.norm(e1, axis=-1, keepdims=True)
    v2 = N - CA
    e2 = v2 - (v2 * e1).sum(-1, keepdims=True) * e1
    e2 /= np.linalg.norm(e2, axis=-1, keepdims=True)
    e3 = np.cross(e1, e2)
    return np.stack([e1, e2, e3], axis=-1)  # columns: the frame's axes


def rot_pow(R, p):
    """R to the power p (a fraction of the turn), about the same axis."""
    ang = math.acos(max(-1.0, min(1.0, (np.trace(R) - 1) / 2)))
    if ang < 1e-6:
        return np.eye(3)
    if abs(ang - math.pi) < 1e-4:
        w, v = np.linalg.eigh((R + np.eye(3)) / 2)
        axis = v[:, np.argmax(w)]
    else:
        axis = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / (2 * math.sin(ang))
    a = ang * p
    K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K


class Frames(Shared):
    """One triangle per residue. ``prog`` (n,): 0 = at the origin, unturned (where
    AlphaFold's structure module starts every residue), 1 = in place. ``size``
    enlarges the triangles (they are 2.5 A across: too small to see)."""

    def __init__(self, N, CA, C, colors, size=2.2, origin=(0, 0, 0)):
        self.CA = np.asarray(CA, float)
        self.R = frame_of(np.asarray(N, float), self.CA, np.asarray(C, float))
        local = np.stack([N - CA, np.zeros_like(CA), C - CA], axis=1)  # (n, 3, 3)
        self.local = np.einsum("nvk,nkj->nvj", local, self.R)  # in each residue's own frame
        self.col = np.array([rgbt(c) if isinstance(c, str) else c for c in colors])
        self.prog = np.zeros(len(self.CA))
        self.size, self.alpha = float(size), 1.0
        self.origin = np.asarray(origin, float)
        self.jitter = 0.0  # 0..1: a wobble on the way (steps of a refinement)
        rng = np.random.default_rng(3)
        self.wob = rng.normal(0, 1, (len(self.CA), 3))
        self._pow = {}

    def tri(self, i):
        p = float(self.prog[i])
        Rp = rot_pow(self.R[i], p) if p < 0.999 else self.R[i]
        pos = self.origin + (self.CA[i] - self.origin) * p
        if self.jitter:
            pos = pos + self.wob[i] * self.jitter * math.sin(math.pi * p) * 3.0
        return pos + (self.local[i] * self.size) @ Rp.T

    def items(self, V, a0):
        a = a0 * self.alpha
        if a <= 0.01:
            return []
        out = []
        R = V.R()
        for i in range(len(self.CA)):
            T = self.tri(i)
            q, d, _ = V.project(T)
            nrm = np.cross(T[0] - T[1], T[2] - T[1]) @ R.T
            nrm /= np.linalg.norm(nrm) + 1e-9
            c = shade(self.col[i][None], nrm[None])[0]
            out.append((float(d.mean()), ("tri", q, fog(c, float(d.mean()), amount=0.35), a)))
        return out


# ---- the painter ----------------------------------------------------------------- #
class Mol(Layer):
    """Draws its actors (``Chain``, ``Atoms``, ``Frames``) far to near, in one pass,
    so two chains laid over each other interleave correctly."""

    def __init__(self, view, *actors, z=2):
        super().__init__()
        self.view = view
        self.actors = list(actors)
        self.set_z_index(z)
        self.clip = None  # (cx, cy, r): draw only inside this circle (a loupe)

    def paint(self, camera, pixels):
        if self.alpha <= 0.003:
            return
        ctx = camera.get_cairo_context(pixels)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        px = camera.frame_height / camera.pixel_height  # one pixel, in frame units
        items = []
        for act in self.actors:
            items += act.items(self.view, self.alpha)
        items.sort(key=lambda it: -it[0])
        if self.clip is not None:
            cx, cy, r = self.clip
            ctx.save()
            ctx.new_path()
            ctx.arc(cx, cy, r, 0, 2 * math.pi)
            ctx.clip()
        for _, it in items:
            self._draw(ctx, it, px)
        if self.clip is not None:
            ctx.restore()

    def _draw(self, ctx, it, px):
        kind = it[0]
        if kind == "quad":
            _, q, col, a = it
            ctx.new_path()
            ctx.move_to(*q[0])
            ctx.line_to(*q[1])
            ctx.line_to(*q[2])
            ctx.line_to(*q[3])
            ctx.close_path()
            ctx.set_source_rgba(*_bgra(col, a))
            ctx.fill_preserve()
            ctx.set_line_width(0.9 * px)  # closes the hairline seams between quads
            ctx.stroke()
            # the outline along the two long edges
            ctx.set_source_rgba(*_bgra(col * 0.38, a))
            ctx.set_line_width(1.6 * px)
            ctx.set_line_cap(cairo.LINE_CAP_BUTT)
            ctx.new_path()
            ctx.move_to(*q[0])
            ctx.line_to(*q[1])
            ctx.move_to(*q[3])
            ctx.line_to(*q[2])
            ctx.stroke()
        elif kind == "tube":
            _, q, col, w, a, (cap0, cap1), *back = it
            back = back[0] if back else 0
            ctx.new_path()
            ctx.move_to(*q[back])
            for x, y in q[back + 1:]:
                ctx.line_to(x, y)
            ctx.set_line_cap(cairo.LINE_CAP_BUTT)
            ctx.set_source_rgba(*_bgra(col * 0.30, a))
            ctx.set_line_width(w + 2.4 * px)
            ctx.stroke()
            ctx.new_path()
            ctx.move_to(*q[0])
            for x, y in q[1:]:
                ctx.line_to(x, y)
            path = ctx.copy_path()
            ctx.new_path()
            body = col * 0.88
            hil = col + (1 - col) * 0.5
            for c_, w_, dx in ((body, w, 0.0), (hil, w * 0.34, 1.0)):
                ctx.save()
                ctx.translate(-0.16 * w * dx, 0.18 * w * dx)
                ctx.append_path(path)
                ctx.set_source_rgba(*_bgra(c_, a))
                ctx.set_line_width(w_)
                ctx.stroke()
                for cap, p in ((cap0, q[0]), (cap1, q[-1])):  # round ends only where the tube ends
                    if cap:
                        ctx.new_path()
                        ctx.arc(p[0], p[1], w_ / 2, 0, 2 * math.pi)
                        ctx.fill()
                ctx.restore()
        elif kind == "bead":
            _, p, r, col, a, glow = it
            if r <= 0.2 * px:
                return
            if glow > 0.01:
                ctx.new_path()
                ctx.arc(p[0], p[1], r * 1.9, 0, 2 * math.pi)
                g = cairo.RadialGradient(p[0], p[1], r * 0.8, p[0], p[1], r * 1.9)
                g.add_color_stop_rgba(0, *_bgra(col, 0.45 * glow * a))
                g.add_color_stop_rgba(1, *_bgra(col, 0.0))
                ctx.set_source(g)
                ctx.fill()
            ctx.new_path()
            ctx.arc(p[0], p[1], r, 0, 2 * math.pi)
            hx, hy = p[0] - 0.35 * r, p[1] + 0.38 * r
            g = cairo.RadialGradient(hx, hy, 0.05 * r, p[0], p[1], r)
            g.add_color_stop_rgba(0, *_bgra(col + (1 - col) * 0.6, a))
            g.add_color_stop_rgba(0.55, *_bgra(col, a))
            g.add_color_stop_rgba(1, *_bgra(col * 0.45, a))
            ctx.set_source(g)
            ctx.fill_preserve()
            ctx.set_source_rgba(*_bgra(col * 0.25, 0.8 * a))
            ctx.set_line_width(1.0 * px)
            ctx.stroke()
        elif kind == "tri":
            _, q, col, a = it
            ctx.new_path()
            ctx.move_to(*q[0])
            ctx.line_to(*q[1])
            ctx.line_to(*q[2])
            ctx.close_path()
            ctx.set_source_rgba(*_bgra(col, 0.92 * a))
            ctx.fill_preserve()
            ctx.set_source_rgba(*_bgra(col * 0.35, a))
            ctx.set_line_width(1.2 * px)
            ctx.stroke()


# ---- flat data pictures ----------------------------------------------------------- #
AA = "ARNDCQEGHILKMFPSTWYV-"
GAP_RGB = rgbt("#1B2130")
_PIXELS: list = []


class Pics(Shared):
    """Cairo surfaces and big arrays a painter only reads (Manim deep-copies a
    mobject for every fade: these are handed over as they are)."""

    def __init__(self, **kw):
        self.__dict__.update(kw)


def _surface(rgb_rows):
    """An (h, w, 3) float image -> a Cairo surface (row 0 at the top of the image)."""
    h, w, _ = rgb_rows.shape
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    arr[..., 0] = np.round(rgb_rows[..., 0] * 255)  # Manim's frame is BGRA to Cairo,
    arr[..., 1] = np.round(rgb_rows[..., 1] * 255)  # and so is this surface: red goes
    arr[..., 2] = np.round(rgb_rows[..., 2] * 255)  # first, as in _bgra
    arr[..., 3] = 255
    surf = cairo.ImageSurface.create_for_data(memoryview(arr), cairo.FORMAT_ARGB32, w, h)
    _PIXELS.append(arr)  # the surface does not own its pixels: keep them alive
    return surf


def _blit(ctx, surf, x0, y_top, w, h, alpha=1.0):
    """Draw ``surf`` stretched over the frame rectangle (x0, y_top, w, h), unsmoothed."""
    sw, sh = surf.get_width(), surf.get_height()
    ctx.save()
    ctx.rectangle(x0, y_top - h, w, h)
    ctx.clip()
    ctx.translate(x0, y_top)
    ctx.scale(w / sw, -h / sh)  # frame y points up, image rows go down
    ctx.set_source_surface(surf, 0, 0)
    ctx.get_source().set_filter(cairo.FILTER_NEAREST)
    ctx.paint_with_alpha(alpha)
    ctx.restore()


class Alignment(Layer):
    """The alignment as a picture: one row per sequence, one column per position,
    each cell the colour of its amino acid's kind (dark: a gap). Tween ``reveal``
    (rows shown, from the top), ``slot`` (where each row sits: rows can be re-sorted),
    ``dim`` (darkens every column but ``focus``), ``hcol`` (in the focus columns:
    histidine gold, anything else grey)."""

    def __init__(self, X, x0, y_top, w, h, z=2):
        super().__init__()
        self.X = np.asarray(X)
        self.rows, self.cols = self.X.shape
        self.x0, self.y_top, self.w, self.h = x0, y_top, w, h
        pal = np.array([rgbt(CLASS_C[aa_class(a)]) * 0.82 for a in AA[:20]] + [GAP_RGB])
        rgb_ = pal[self.X]
        self.pics = Pics(rgb=rgb_, surfs=[_surface(rgb_[i:i + 1]) for i in range(self.rows)])
        self.reveal = float(self.rows)
        self.slot = np.arange(self.rows, dtype=float)
        self.focus = []
        self.dim = 0.0
        self.hcol = 0.0
        self.sweep = -10.0  # a bright column that reads across the alignment (column index)
        self.glow = 0.0  # brightens the gold of the focus columns
        self.scan = -10.0  # a band that reads down the rows (row slot)
        self.set_z_index(z)

    def col_x(self, c):
        """Centre of column ``c`` (0-based), in frame units."""
        return self.x0 + (c + 0.5) * self.w / self.cols

    def row_y(self, slot):
        return self.y_top - (slot + 0.5) * self.h / self.rows

    def paint(self, camera, pixels):
        if self.alpha <= 0.003:
            return
        ctx = camera.get_cairo_context(pixels)
        rh = self.h / self.rows
        cw = self.w / self.cols
        n = int(math.ceil(self.reveal))
        for i in range(min(n, self.rows)):
            a = self.alpha * float(np.clip(self.reveal - i, 0, 1))
            y = self.y_top - self.slot[i] * rh
            _blit(ctx, self.pics.surfs[i], self.x0, y, self.w, rh * 1.02, a)
        if self.dim > 0.01 and self.focus:
            edges = [-1] + sorted(self.focus) + [self.cols]
            ctx.set_source_rgba(*_bgra(BG_RGB, 0.78 * self.dim * self.alpha))
            for a_, b_ in zip(edges, edges[1:]):
                if b_ - a_ > 1:
                    ctx.rectangle(self.x0 + (a_ + 1) * cw, self.y_top - self.h, (b_ - a_ - 1) * cw, self.h)
            ctx.fill()
        if -8 < self.scan < self.rows + 8:
            band = 7
            for k in range(-band, band + 1):
                sl = self.scan + k
                if 0 <= sl < self.rows:
                    a_ = 0.22 * (1 - abs(k) / (band + 1)) * self.alpha
                    ctx.rectangle(self.x0, self.y_top - (sl + 1) * rh, self.w, rh)
                    ctx.set_source_rgba(*_bgra(rgbt(INK), a_))
                    ctx.fill()
        if -3 < self.sweep < self.cols + 3:
            for dc, aa_ in ((0, 0.34), (-1, 0.16), (1, 0.16), (-2, 0.06), (2, 0.06)):
                c = int(round(self.sweep)) + dc
                if 0 <= c < self.cols:
                    ctx.rectangle(self.x0 + c * cw, self.y_top - self.h, cw, self.h * min(1.0, self.reveal / self.rows))
                    ctx.set_source_rgba(*_bgra(rgbt(INK), aa_ * self.alpha))
                    ctx.fill()
        if self.hcol > 0.01 and self.focus:
            H = AA.index("H")
            for c in self.focus:
                for i in range(min(n, self.rows)):
                    v = self.X[i, c]
                    base = self.pics.rgb[i, c]
                    gold = rgbt(GOLD) + (1 - rgbt(GOLD)) * 0.45 * self.glow
                    want = gold if v == H else (GAP_RGB if v == 20 else rgbt("#59627A"))
                    col = base + (want - base) * self.hcol
                    y = self.y_top - self.slot[i] * rh
                    ctx.rectangle(self.x0 + c * cw, y - rh * 1.02, cw, rh * 1.02)
                    ctx.set_source_rgba(*_bgra(col, self.alpha))
                    ctx.fill()


def dist_colors(D, far=32.0):
    """A distance map as colours: close pairs bright gold, far pairs dark."""
    stops = [(0.0, "#FFF3C4"), (0.16, GOLD), (0.33, AMBER), (0.55, "#B0457A"), (0.78, "#3B2F63"), (1.0, "#161B2A")]
    x = np.clip(D / far, 0, 1)
    out = np.zeros(D.shape + (3,))
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        sel = (x >= a) & (x <= b)
        f = ((x - a) / (b - a))[..., None]
        out[sel] = (rgbt(ca) + (rgbt(cb) - rgbt(ca)) * f)[sel]
    return out


def clue_colors(C):
    """The coevolution signal as colours: strong pairs bright, the rest dark."""
    v = np.clip(C / np.percentile(C[C > 0], 99.0), 0, 1) ** 0.8
    lo, hi = rgbt("#161B2A"), rgbt(MINT)
    return lo + (hi - lo) * v[..., None]


class PairMap(Layer):
    """A square picture of every pair of residues (row i, column j), drawn from two
    images: ``mix`` goes from the first to the second."""

    def __init__(self, img_a, img_b, x0, y_top, side, z=2):
        super().__init__()
        self.pics = Pics(a=_surface(img_a), b=_surface(img_b))
        self.x0, self.y_top, self.side = x0, y_top, side
        self.n = img_a.shape[0]
        self.mix = 0.0
        self.set_z_index(z)

    def cell(self, i, j):
        """Centre of cell (row i, column j), 0-based, in frame units."""
        c = self.side / self.n
        return np.array([self.x0 + (j + 0.5) * c, self.y_top - (i + 0.5) * c, 0.0])

    def paint(self, camera, pixels):
        if self.alpha <= 0.003:
            return
        ctx = camera.get_cairo_context(pixels)
        if self.mix < 0.999:
            _blit(ctx, self.pics.a, self.x0, self.y_top, self.side, self.side, self.alpha)
        if self.mix > 0.001:
            _blit(ctx, self.pics.b, self.x0, self.y_top, self.side, self.side, self.alpha * self.mix)


class Grid(Layer):
    """Squares in a grid, one for every ``unit`` proteins: ``shown`` squares are
    drawn (filling in row by row), the first one gold (measured), ``lit`` of the
    rest turned blue (predicted), as a wave from the first."""

    def __init__(self, cols, rows, x0, y_top, cell, gap=0.035, z=2):
        super().__init__()
        self.cols, self.rows, self.x0, self.y_top, self.cell, self.gap = cols, rows, x0, y_top, cell, gap
        self.n = cols * rows
        self.shown = float(self.n)
        self.lit = 0.0
        self.gold = 1.0
        self.shim = 0.0  # 0..1: a soft wave of light runs across the squares
        self.phase = 0.0
        self.set_z_index(z)
        r, c = np.divmod(np.arange(self.n), cols)
        self.pos = np.column_stack([x0 + c * cell, y_top - r * cell])
        d = np.hypot(r, c)
        self.order = d / d.max()  # the wave runs out from the gold square

    def corner(self, k):
        """Top-left corner of square ``k`` (frame units)."""
        return np.array([self.pos[k, 0], self.pos[k, 1], 0.0])

    def paint(self, camera, pixels):
        if self.alpha <= 0.003:
            return
        ctx = camera.get_cairo_context(pixels)
        s = self.cell - self.gap
        dimc, blue, gold = rgbt("#2A3142"), rgbt(AF_C), rgbt(GOLD)
        for k in range(min(self.n, int(math.ceil(self.shown)))):
            a = self.alpha * float(np.clip(self.shown - k, 0, 1))
            if k == 0:
                col = dimc + (gold - dimc) * self.gold
            else:
                f = float(np.clip((self.lit * 1.25 - self.order[k]) / 0.25, 0, 1))
                col = dimc + (blue - dimc) * f
                if self.shim > 0.01:
                    w_ = max(0.0, math.sin(self.phase - 7.0 * self.order[k])) ** 6
                    col = col + (1 - col) * 0.22 * self.shim * w_
            x, y = self.pos[k]
            ctx.rectangle(x, y - s, s, s)
            ctx.set_source_rgba(*_bgra(col, a))
            ctx.fill()


# ---- motion ------------------------------------------------------------------------ #
class Spin(Mobject):
    """Turns a ``View`` slowly and steadily (``rate`` degrees a second, tweenable),
    so the molecule is never a still picture while the narrator talks."""

    def __init__(self, view, rate=6.0):
        super().__init__()
        self.view, self.rate = view, float(rate)
        self.add_updater(lambda m, dt: m.tick(dt))

    def tick(self, dt):
        self.view.spin += self.rate * dt


class Live(Mobject):
    """Calls ``fn()`` on every frame (a chain that thrashes, a label that follows)."""

    def __init__(self, fn):
        super().__init__()
        self.fn = fn
        self.add_updater(lambda m, dt: m.fn())


class Drive(Animation):
    """``fn(t)`` with t from 0 to 1 over the play (a chain that folds)."""

    def __init__(self, fn, run_time=1.0, rate_func=linear):
        self.fn = fn
        super().__init__(Mobject(), run_time=run_time, rate_func=rate_func, remover=True, suspend_mobject_updating=False)

    def begin(self):
        self.starting_mobject = Mobject()
        self.interpolate(0)

    def interpolate_mobject(self, alpha):
        self.fn(self.rate_func(alpha))


def follow(mob, fn, offset=(0, 0, 0)):
    """Keep ``mob`` at ``fn()`` (a projected 3D point) plus ``offset``."""
    off = np.array(offset, dtype=float)
    mob.move_to(fn() + off)
    mob.add_updater(lambda m: m.move_to(fn() + off))
    return mob
