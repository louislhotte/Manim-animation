"""Pictures of the Navier-Stokes film: the 3D vortex painter, charts, the agent grid.

The vortex is drawn by a ``Layer`` that projects its own 3D points (``View``): the
3D picture lives in a flat scene, so the HUD, charts and captions are ordinary
mobjects and the camera never moves (the house rule). Strands are cut into short
chunks, sorted far to near and stroked as tubes (dark rim, body, highlight), so they
pass in front of and behind each other and the axis correctly.
"""

from __future__ import annotations

import math

import cairo
import numpy as np
from manimx import *

import flow as F

# ---- colour language --------------------------------------------------------- #
SPIN_C = "#2EC4B6"  # inward spiral (the paper's teal)
JET_C = "#FF9F43"  # axial outflow (the paper's amber)
AXIS_C = "#9AA4B8"  # the axis
LEFT_C = BAD  # the leftover: unbounded
FORCE_C = GOLD  # the force: smooth
PULSE_A = LILAC  # the two pulse families
PULSE_B = SKY
AI_C = SKY
LEAN_C = GOOD
SMOOTH_C = MINT  # "always smooth" answers
BREAK_C = AMBER  # "it can break" answers


def lerp(a, b, t):
    return a + (b - a) * t


def smooth01(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def rgb_mix(a, b, t):
    """Mix two rgb tuples (arrays allowed for ``t``)."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    t = np.asarray(t, dtype=float)[..., None]
    return a + (b - a) * t


class Holder(Shared):
    """Plain numbers that ``Tween`` animates and painters / redraws read."""

    def __init__(self, **kw):
        for k, v in kw.items():
            setattr(self, k, float(v))


# ---- our own camera ---------------------------------------------------------- #
class View(Shared):
    """Projects world points (z up) to frame points. ``az``: turn of the world about
    z (degrees); ``el``: how far we look down on it; ``dist``: perspective."""

    def __init__(self, cx=0.0, cy=0.0, scale=1.0, el=16.0, az=0.0, dist=16.0):
        self.cx, self.cy, self.scale = float(cx), float(cy), float(scale)
        self.el, self.az, self.dist = float(el), float(az), float(dist)

    def project(self, p):
        p = np.asarray(p, dtype=float)
        a, e = math.radians(self.az), math.radians(self.el)
        x1 = p[:, 0] * math.cos(a) - p[:, 1] * math.sin(a)
        y1 = p[:, 0] * math.sin(a) + p[:, 1] * math.cos(a)
        z1 = p[:, 2]
        sx = x1
        sy = y1 * math.sin(e) + z1 * math.cos(e)
        depth = y1 * math.cos(e) - z1 * math.sin(e)
        k = self.dist / (self.dist + depth)
        out = np.column_stack([self.cx + self.scale * k * sx, self.cy + self.scale * k * sy])
        return out, depth, k

    def point(self, p):
        """One world point -> a frame point (x, y, 0)."""
        q, _, _ = self.project(np.asarray(p, dtype=float)[None, :])
        return np.array([q[0, 0], q[0, 1], 0.0])


# ---- the vortex ------------------------------------------------------------- #
def _bgr(c, a):
    return (c[2], c[1], c[0], a)


class _Strand:
    def __init__(self, pts, ts, family, step=2):
        self.p = pts[::step].copy()
        self.t = ts[::step].copy()  # the time a fluid particle takes to get there
        n = len(self.p)
        seg = np.linalg.norm(np.diff(self.p, axis=0), axis=1)
        s = np.concatenate([[0.0], np.cumsum(seg)])
        self.frac = s / max(s[-1], 1e-9)
        self.length = s[-1]
        r = np.hypot(self.p[:, 0], self.p[:, 1])
        if family == "in":  # teal while it spirals in, amber once it rides the axis
            self.jet = smooth01((np.abs(self.p[:, 2]) - 0.45) / 1.0) * smooth01((1.5 - r) / 0.6)
        else:
            self.jet = np.ones(n)
        self.family = family


class Ring(Shared):
    """A pulse: a ring of waves at similarity radius ``rho`` and height ``zeta``.
    Its velocity ``a cos(m theta + phase) (e_r + k e_theta)`` averages to zero around
    the ring, but ``<w_r w_theta> = k a^2 / 2`` does not: outward arrows lean
    forward (extra spin), inward arrows lean back (a deficit)."""

    def __init__(self, rho, zeta, color, m=7, k=0.75, n=28, phase=0.0):
        self.rho, self.zeta, self.color = float(rho), float(zeta), color
        self.m, self.k, self.n, self.phase = m, float(k), n, float(phase)
        self.amp = 0.0  # 0..1, the pulse envelope (grows, then dies)


class Vortex(Layer):
    """The leading flow of the construction, drawn as tubes.

    Animated attributes (``Tween`` them): ``tau`` (time left: the core contracts),
    ``grow`` (strands drawn so far), ``spin`` (turn of the whole picture, radians),
    ``flowt`` (moves the bright comets along the strands), ``comets`` (their
    opacity), ``spiral`` / ``jet`` (emphasis of the two parts), ``heat`` (glow),
    ``tracer`` (time of the tracer particle, < 0 hidden), ``axis``, ``disk``,
    ``band`` (the annulus), ``band_hot`` (its leftover, red), ``flash``.
    """

    def __init__(self, view, step=2, axial=True, width=0.042):
        super().__init__()
        self.view = view
        self.lw = width
        self.strands = [_Strand(p, t, "in", step) for p, t in F.INFLOW]
        if axial:
            self.strands += [_Strand(p, t, "ax", 1) for p, t in F.AXIAL]
        rng = np.random.default_rng(5)
        self.delay = rng.uniform(0, 0.35, len(self.strands))
        self.cphase = rng.uniform(0, 1, len(self.strands))
        tp, tt = F.TRACER
        self.tp, self.tt = tp, tt
        self.tau, self.hvis, self.zs = 1.0, F.H_VIS, 1.3
        self.grow, self.spin, self.flowt, self.comets = 0.0, 0.0, 0.0, 0.0
        self.streak = 0.32  # comet length, in model time
        self.spin_rate, self.flow_rate = 0.04, 1.0  # advanced every frame (``tick``)
        self.add_updater(lambda m, dt: m.tick(dt))
        self.spiral, self.jet, self.heat = 1.0, 1.0, 0.0
        self.tracer, self.tracer_a = -1.0, 1.0
        self.axis, self.disk, self.flash = 1.0, 0.0, 0.0
        self.band, self.band_hot = 0.0, 0.0
        self.band_r = (1.55, 2.35)
        self.rings: list[Ring] = []
        self.c_in = np.array(rgb(SPIN_C))
        self.c_jet = np.array(rgb(JET_C))
        self.c_bg = np.array(rgb(BG))
        self.c_axis = np.array(rgb(AXIS_C))

    def tick(self, dt):
        """The picture's own clock: every wait moves (comets flow, the set turns)."""
        self.spin += self.spin_rate * dt
        self.flowt += self.flow_rate * dt

    # -- geometry -------------------------------------------------------------- #
    def scales(self):
        t = max(self.tau, 1e-9)
        return t**0.5, t ** (0.5 - self.hvis)

    def world(self, p):
        """Similarity points -> world points at the current ``tau`` and ``spin``."""
        lr, lz = self.scales()
        c, s = math.cos(self.spin), math.sin(self.spin)
        x = (p[:, 0] * c - p[:, 1] * s) * lr
        y = (p[:, 0] * s + p[:, 1] * c) * lr
        return np.column_stack([x, y, p[:, 2] * lz * self.zs])

    def at(self, p):
        """Frame point of a similarity point (for labels and leader lines)."""
        return self.view.point(self.world(np.asarray(p, dtype=float)[None, :])[0])

    def tracer_point(self):
        t = float(np.clip(self.tracer, 0, self.tt[-1]))
        i = int(np.searchsorted(self.tt, t))
        i = min(max(i, 1), len(self.tt) - 1)
        a = (t - self.tt[i - 1]) / max(self.tt[i] - self.tt[i - 1], 1e-12)
        return self.tp[i - 1] + (self.tp[i] - self.tp[i - 1]) * a, i

    # -- painting -------------------------------------------------------------- #
    def paint(self, camera, pixels):
        if self.alpha <= 0.003:
            return
        ctx = camera.get_cairo_context(pixels)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        items = []  # (depth, draw function)
        V = self.view
        dmin, dmax = -4.0, 4.0
        lw = self.lw * V.scale
        heat = self.heat

        def shade(col, depth):
            near = np.clip((dmax - depth) / (dmax - dmin), 0, 1)
            return rgb_mix(self.c_bg, col, 0.32 + 0.68 * near)

        # strands
        K = 6
        for i, st in enumerate(self.strands):
            reveal = float(np.clip((self.grow * 1.35 - self.delay[i]) / 1.0, 0, 1))
            if reveal <= 0:
                continue
            nvis = max(2, int(len(st.p) * reveal))
            q, depth, k = V.project(self.world(st.p[:nvis]))
            jet = st.jet[:nvis]
            emph = self.spiral * (1 - jet) + self.jet * jet
            col = rgb_mix(self.c_in, self.c_jet, jet)
            col = rgb_mix(col, (1, 1, 1), 0.35 * heat)
            fr = st.frac[:nvis]
            taper = np.minimum(1, np.minimum(fr / 0.06, (1 - fr) / 0.1 + 0.25)).clip(0.25, 1)
            for a in range(0, nvis - 1, K):
                b = min(a + K + 1, nvis)
                if b - a < 2:
                    continue
                m = (a + b) // 2
                d = float(depth[a:b].mean())
                items.append((d, ("strand", q[a:b], shade(col[m], d), lw * k[m] * taper[m],
                                  self.alpha * float(emph[m]))))
            # comets: short bright stretches carried along the strand
            if self.comets > 0.01:  # moved at the model's own speed: they crawl far
                T = st.t[-1]  # out and race near the axis
                tv = st.t[:nvis]
                for c in range(3):
                    t0 = (self.cphase[i] * T + c * T / 3 + self.flowt) % T
                    sel = np.nonzero((tv >= t0 - self.streak) & (tv <= t0))[0]
                    if len(sel) < 2:
                        continue
                    d = float(depth[sel].mean())
                    cc = rgb_mix(col[sel[len(sel) // 2]], (1, 1, 1), 0.55)
                    items.append((d - 0.01, ("comet", q[sel], shade(cc, d), lw * 1.5 * k[sel[0]],
                                             self.alpha * self.comets * float(emph[sel[0]]))))

        # the axis, in pieces so strands pass in front of and behind it
        if self.axis > 0.01 and self.grow > 0.01:
            lr, lz = self.scales()
            zt = (F.ZETA_MAX + 0.35) * lz * self.zs
            zs = np.linspace(-zt, zt, 24)
            pts = np.column_stack([np.zeros(24), np.zeros(24), zs])
            q, depth, k = V.project(pts)
            for a in range(23):
                items.append((float(depth[a:a + 2].mean()) + 0.02,
                              ("axis", q[a:a + 2], self.c_axis, 0.012 * V.scale,
                               self.alpha * self.axis * 0.8 * min(1.0, self.grow * 2))))
            for end, sgn in ((q[-1], 1), (q[0], -1)):
                items.append((0.0, ("tip", end, sgn, self.c_axis, self.alpha * self.axis * 0.85, 0.16 * V.scale)))

        # the middle plane, faint (the paper's Figure 1 draws it)
        if self.disk > 0.01:
            items += self._disc_items(V, 3.3, self.disk * 0.10, rgb(INK))
        if self.band > 0.01:
            hot = rgb_mix(rgb(AMBER), rgb(LEFT_C), self.band_hot)
            items += self._band_items(V, self.band_r, self.band * (0.16 + 0.22 * self.band_hot), tuple(hot))
        for ring in self.rings:
            if ring.amp > 0.01:
                items += self._ring_items(V, ring)

        # the tracer particle and its trail
        if self.tracer >= 0 and self.tracer_a > 0.01:
            p, i = self.tracer_point()
            j = max(0, i - 60)
            trail = np.vstack([self.tp[j:i], p[None, :]])
            q, depth, k = V.project(self.world(trail))
            items.append((float(depth[-1]) - 0.05, ("trail", q, lw * 1.2, self.alpha * self.tracer_a)))
            items.append((float(depth[-1]) - 0.06, ("dot", q[-1], 0.075 * V.scale * k[-1], rgb(INK),
                                                    self.alpha * self.tracer_a)))

        items.sort(key=lambda it: -it[0])
        for _, it in items:
            self._draw(ctx, it)

        if self.flash > 0.01:
            c = self.at([0, 0, 0])
            for rr, aa, col in ((0.9, 0.07, self.c_jet), (0.55, 0.14, self.c_jet), (0.3, 0.3, self.c_in),
                                (0.13, 0.9, (1.0, 1.0, 1.0))):
                ctx.new_path()
                ctx.arc(c[0], c[1], rr * V.scale * (0.4 + self.flash), 0, 2 * math.pi)
                ctx.set_source_rgba(*_bgr(col, aa * self.flash * self.alpha))
                ctx.fill()

    def _disc_items(self, V, R, a, col, n=48):
        lr, _ = self.scales()
        th = np.linspace(0, 2 * np.pi, n + 1)
        out = []
        for i in range(n):
            pts = np.array([[0, 0, 0], [R * lr * np.cos(th[i]), R * lr * np.sin(th[i]), 0],
                            [R * lr * np.cos(th[i + 1]), R * lr * np.sin(th[i + 1]), 0]])
            q, depth, _ = V.project(pts)
            out.append((float(depth[1:].mean()) + 0.5, ("poly", q, col, a * self.alpha)))
        return out

    def _band_items(self, V, radii, a, col, n=64):
        lr, _ = self.scales()
        r0, r1 = radii[0] * lr, radii[1] * lr
        th = np.linspace(0, 2 * np.pi, n + 1)
        out = []
        for i in range(n):
            c0, s0, c1, s1 = np.cos(th[i]), np.sin(th[i]), np.cos(th[i + 1]), np.sin(th[i + 1])
            pts = np.array([[r0 * c0, r0 * s0, 0], [r1 * c0, r1 * s0, 0], [r1 * c1, r1 * s1, 0], [r0 * c1, r0 * s1, 0]])
            q, depth, _ = V.project(pts)
            out.append((float(depth.mean()), ("poly", q, col, a * self.alpha)))
            for rr, idx in ((r0, (0, 3)), (r1, (1, 2))):
                out.append((float(depth.mean()) - 0.001, ("edge", q[list(idx)], col, 0.5 * a / 0.38 * self.alpha)))
        return out

    def _ring_items(self, V, ring):
        lr, lz = self.scales()
        out = []
        n = ring.n
        th = np.linspace(0, 2 * np.pi, n, endpoint=False) + self.spin
        col = rgb(ring.color)
        R, Z = ring.rho * lr, ring.zeta * lz * self.zs
        # the ring itself, faint
        tt = np.linspace(0, 2 * np.pi, 73) + self.spin
        circ = np.column_stack([R * np.cos(tt), R * np.sin(tt), np.full(73, Z)])
        q, depth, k = V.project(circ)
        for a in range(0, 72, 3):
            out.append((float(depth[a:a + 4].mean()), ("edge", q[a:a + 4], col, 0.35 * ring.amp * self.alpha)))
        # the waves: arrows a cos(m theta + phase) (e_r + k e_theta)
        L = 0.8 * lr * ring.amp
        for t in th:
            w = math.cos(ring.m * (t - self.spin) + ring.phase)
            er = np.array([math.cos(t), math.sin(t), 0.0])
            et = np.array([-math.sin(t), math.cos(t), 0.0])
            base = np.array([R * math.cos(t), R * math.sin(t), Z])
            tip = base + L * w * (er + ring.k * et) / math.hypot(1, ring.k)
            q, depth, k = V.project(np.vstack([base, tip]))
            if abs(w) < 0.12:
                continue
            out.append((float(depth.mean()) - 0.002, ("arrow", q, col, self.alpha * min(1, 1.4 * ring.amp),
                                                     0.036 * V.scale * k[0])))
        return out

    def _draw(self, ctx, it):
        kind = it[0]
        if kind in ("strand", "comet"):
            _, q, col, w, a = it
            if a <= 0.01:
                return
            ctx.new_path()
            ctx.move_to(q[0, 0], q[0, 1])
            for x, y in q[1:]:
                ctx.line_to(x, y)
            path = ctx.copy_path()
            if kind == "strand":  # the dark rim: butt caps, so it never bites the
                ctx.set_line_cap(cairo.LINE_CAP_BUTT)  # previous chunk's body
                ctx.set_source_rgba(*_bgr(self.c_bg, 0.85 * a))
                ctx.set_line_width(w * 1.75)
                ctx.stroke()
                ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                ctx.append_path(path)
            ctx.set_source_rgba(*_bgr(col, a))
            ctx.set_line_width(w)
            ctx.stroke()
            ctx.append_path(path)
            hi = rgb_mix(col, (1, 1, 1), 0.45)
            ctx.set_source_rgba(*_bgr(hi, 0.55 * a))
            ctx.set_line_width(w * 0.35)
            ctx.stroke()
        elif kind in ("axis", "edge"):
            _, q, col, *rest = it
            if kind == "axis":
                w, a = rest
            else:
                (a,) = rest
                w = 0.012 * self.view.scale
            ctx.new_path()
            ctx.move_to(q[0, 0], q[0, 1])
            for x, y in q[1:]:
                ctx.line_to(x, y)
            ctx.set_source_rgba(*_bgr(col, a))
            ctx.set_line_width(w)
            ctx.stroke()
        elif kind == "tip":
            _, p, sgn, col, a, s = it
            ctx.new_path()
            ctx.move_to(p[0], p[1] + sgn * s * 0.2)
            ctx.line_to(p[0] - s * 0.32, p[1] - sgn * s * 0.6)
            ctx.line_to(p[0] + s * 0.32, p[1] - sgn * s * 0.6)
            ctx.close_path()
            ctx.set_source_rgba(*_bgr(col, a))
            ctx.fill()
        elif kind == "poly":
            _, q, col, a = it
            ctx.new_path()
            ctx.move_to(q[0, 0], q[0, 1])
            for x, y in q[1:]:
                ctx.line_to(x, y)
            ctx.close_path()
            ctx.set_source_rgba(*_bgr(col, a))
            ctx.fill()
        elif kind == "arrow":
            _, q, col, a, w = it
            p0, p1 = q[0], q[1]
            d = p1 - p0
            n = np.hypot(*d)
            if n < 1e-4:
                return
            u = d / n
            hl = min(0.4 * n, 4.2 * w)
            ctx.new_path()
            ctx.move_to(*p0)
            ctx.line_to(*(p1 - u * hl * 0.6))
            ctx.set_source_rgba(*_bgr(col, a))
            ctx.set_line_width(w)
            ctx.stroke()
            nv = np.array([-u[1], u[0]])
            ctx.new_path()
            ctx.move_to(*p1)
            ctx.line_to(*(p1 - u * hl + nv * hl * 0.5))
            ctx.line_to(*(p1 - u * hl - nv * hl * 0.5))
            ctx.close_path()
            ctx.fill()
        elif kind == "trail":
            _, q, w, a = it
            n = len(q)
            for j in range(1, n):
                f = j / n
                ctx.new_path()
                ctx.move_to(*q[j - 1])
                ctx.line_to(*q[j])
                ctx.set_source_rgba(*_bgr(rgb(INK), a * f**1.5 * 0.9))
                ctx.set_line_width(w * (0.3 + 0.9 * f))
                ctx.stroke()
        elif kind == "dot":
            _, p, r, col, a = it
            for rr, aa in ((2.6, 0.10), (1.7, 0.22), (1.0, 1.0)):
                ctx.new_path()
                ctx.arc(p[0], p[1], r * rr, 0, 2 * math.pi)
                ctx.set_source_rgba(*_bgr(col, aa * a))
                ctx.fill()


# ---- labels with leader lines (the user's reference image) -------------------- #
def callout(text, at, to, color=INK, fs=26, side=LEFT):
    """A label at ``at`` with a thin leader line to the frame point ``to``."""
    lab = txt(text, fs=fs, color=color, weight="MEDIUM")
    lab.move_to(at)
    start = lab.get_corner(DR if side is LEFT else DL) + (RIGHT if side is LEFT else LEFT) * 0.06
    start = np.array([lab.get_center()[0] + (lab.width / 2 + 0.08) * (1 if side is LEFT else -1),
                      lab.get_center()[1], 0])
    line = Line(start, to).set_stroke(color, 2, opacity=0.7)
    dot = Dot(to, radius=0.035, color=color)
    return VGroup(lab, line, dot)


# ---- charts --------------------------------------------------------------------- #
class Chart(VGroup):
    """Axes in a box: ``x`` in [0, x1] maps to [left, left + w], ``y`` in [0, y1] to
    [bottom, bottom + h]. ``curve(fn)`` returns a polyline redrawn from ``fn()``."""

    def __init__(self, left, bottom, w, h, x1=1.0, y1=1.0, xlabel="", ylabel="", fs=19,
                 color=MUTED):
        super().__init__()
        self.L, self.B, self.W, self.H, self.x1, self.y1 = left, bottom, w, h, x1, y1
        ax = VGroup(
            Line([left, bottom, 0], [left + w + 0.12, bottom, 0]),
            Line([left, bottom, 0], [left, bottom + h + 0.08, 0]),
        ).set_stroke(color, 2)
        self.add(ax)
        self.axes = ax
        if xlabel:
            xl = line_txt(xlabel, fs=fs, color=color)
            xl.next_to(ax[0], DOWN, buff=0.12).align_to(ax[0], RIGHT)
            self.add(xl)
            self.xl = xl
        if ylabel:
            yl = line_txt(ylabel, fs=fs, color=color)
            yl.move_to([left + yl.width / 2, bottom + h + 0.3, 0])
            self.add(yl)
            self.yl = yl

    def X(self, x):
        return self.L + np.asarray(x, dtype=float) / self.x1 * self.W

    def Y(self, y):
        return self.B + np.asarray(y, dtype=float) / self.y1 * self.H

    def pts(self, xs, ys, clip=True):
        ys = np.asarray(ys, dtype=float)
        if clip:
            ys = np.minimum(ys, self.y1 * 1.04)
        return np.column_stack([self.X(xs), self.Y(ys), np.zeros(len(ys))])

    def poly(self, xs, ys, color, width=4.0, opacity=1.0):
        """A curve that stops where it leaves the top of the chart (no plateau)."""
        xs, ys = np.asarray(xs, dtype=float), np.asarray(ys, dtype=float)
        top = self.y1 * 1.04
        out = np.nonzero(ys > top)[0]
        if len(out):
            k = int(out[0])
            if k >= 1:  # end exactly on the edge
                f = (top - ys[k - 1]) / max(ys[k] - ys[k - 1], 1e-12)
                xs = np.append(xs[:k], xs[k - 1] + f * (xs[k] - xs[k - 1]))
                ys = np.append(ys[:k], top)
            else:
                xs, ys = xs[:0], ys[:0]
        v = VMobject()
        if len(xs) >= 2:
            v.set_points_as_corners(self.pts(xs, ys, clip=False))
        return v.set_stroke(color, width, opacity=opacity).set_fill(opacity=0)

    def vline(self, x, color=MUTED, label=None, fs=18):
        px = float(self.X(x))
        d = DashedLine([px, self.B, 0], [px, self.B + self.H + 0.05, 0], dash_length=0.08)
        d.set_stroke(color, 2, opacity=0.8)
        g = VGroup(d)
        if label:
            t = line_txt(label, fs=fs, color=color)
            t.next_to(d, DOWN, buff=0.1)
            g.add(t)
        return g


# ---- 10,000 agents ------------------------------------------------------------- #
class AgentGrid(Layer):
    """A 100 x 100 grid of dots: one per agent. ``on`` (0..1) switches them on in a
    seeded order; ``clock`` makes them twinkle (work in progress)."""

    def __init__(self, center, side, n=100, color=AI_C):
        super().__init__()
        self.n, self.side = n, side
        g = np.linspace(-side / 2, side / 2, n)
        X, Y = np.meshgrid(g, g)
        self.xy = np.column_stack([X.ravel() + center[0], Y.ravel() + center[1]])
        rng = np.random.default_rng(3)
        self.order = rng.permutation(n * n) / (n * n)
        self.ph = rng.uniform(0, 2 * np.pi, n * n)
        self.fr = rng.uniform(0.6, 1.6, n * n)
        self.on, self.clock, self.done = 0.0, 0.0, 0.0
        self.color = np.array(rgb(color))
        self.done_c = np.array(rgb(GOLD))
        self.r = side / n * 0.32

    def paint(self, camera, pixels):
        if self.alpha <= 0.003:
            return
        ctx = camera.get_cairo_context(pixels)
        lit = self.order < self.on
        tw = 0.55 + 0.45 * np.sin(self.ph + self.clock * self.fr * 2.2)
        dim = rgb(FAINT)
        for idx in range(len(self.xy)):
            x, y = self.xy[idx]
            if lit[idx]:
                c = rgb_mix(self.color, self.done_c, self.done)
                a = (0.45 + 0.55 * tw[idx]) * self.alpha
            else:
                c, a = dim, 0.5 * self.alpha
            ctx.rectangle(x - self.r, y - self.r, 2 * self.r, 2 * self.r)
            ctx.set_source_rgba(c[2], c[1], c[0], a)
            ctx.fill()
